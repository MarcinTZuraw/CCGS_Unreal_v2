#include "GenreSurvivalHorrorCharacter.h"
#include "GenreSurvivalHorrorFeature.h"
#include "GenreSurvivalHorrorComponents.h"
#include "__N__AttributeSet.h"
#include "__N__SaveSubsystem.h"
#include "__N__FxSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/OverlapResult.h"
#include "AbilitySystemComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Perception/AISense_Hearing.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "GenreSurvivalHorror"

AGenreSurvivalHorrorCharacter::AGenreSurvivalHorrorCharacter()
{
	GenreId = TEXT("survival_horror");
	FeatureClass = UGenreSurvivalHorrorFeature::StaticClass();
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(GetCapsuleComponent());
	Boom->SetRelativeLocation(FVector(0.f, 0.f, 64.f));
	Boom->bUsePawnControlRotation = true;
	Boom->TargetArmLength = 0.f;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom);
	Light = CreateDefaultSubobject<USpotLightComponent>(TEXT("Flashlight"));
	Light->SetupAttachment(Camera);
	Light->SetIntensity(5000.f);
	Light->SetOuterConeAngle(24.f);
	Light->SetAttenuationRadius(2000.f);
	Light->SetVisibility(false);
	Inventory = CreateDefaultSubobject<UGenreSurvivalHorrorInventory>(TEXT("Inventory"));
	Flashlight = CreateDefaultSubobject<UGenreSurvivalHorrorFlashlight>(TEXT("FlashlightBattery"));
	bUseControllerRotationYaw = true;
	GetCharacterMovement()->MaxWalkSpeed = 300.f;
	GetCharacterMovement()->GetNavAgentPropertiesRef().bCanCrouch = true;
}

void AGenreSurvivalHorrorCharacter::BeginPlay()
{
	Super::BeginPlay();
	if (!GetDefault<UGenreSurvivalHorrorSettings>()->bFirstPerson)
	{
		Boom->TargetArmLength = 220.f;
		Boom->SocketOffset = FVector(0.f, 60.f, 10.f);
	}
	TWeakObjectPtr<USpotLightComponent> L = Light;
	Flashlight->OnSwitched = [L](bool bOn) { if (L.IsValid()) { L->SetVisibility(bOn); } };
}

FText AGenreSurvivalHorrorCharacter::HealthState(float Health, float MaxHealth)
{
	const float R = MaxHealth > 0.f ? Health / MaxHealth : 0.f;
	return R > 0.66f ? LOCTEXT("Fine", "Fine") : R > 0.33f ? LOCTEXT("Caution", "Caution") : LOCTEXT("Danger", "Danger");
}

float AGenreSurvivalHorrorCharacter::NoiseLoudness(bool bCrouched, bool bRun)
{
	return bCrouched ? 0.1f : bRun ? 1.f : 0.4f;
}

void AGenreSurvivalHorrorCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* F)
{
	BindMoveLookJump(Input, F);
	Input->BindAction(F->Action(TEXT("IA_Interact")), ETriggerEvent::Started, this, &ThisClass::Interact);
	Input->BindAction(F->Action(TEXT("IA_Flashlight")), ETriggerEvent::Started, this, &ThisClass::ToggleFlashlight);
	Input->BindAction(F->Action(TEXT("IA_Inventory")), ETriggerEvent::Started, this, &ThisClass::ToggleInventory);
	Input->BindAction(F->Action(TEXT("IA_Crouch")), ETriggerEvent::Started, this, &ThisClass::ToggleCrouch);
	Input->BindAction(F->Action(TEXT("IA_Run")), ETriggerEvent::Started, this, &ThisClass::RunStart);
	Input->BindAction(F->Action(TEXT("IA_Run")), ETriggerEvent::Completed, this, &ThisClass::RunStop);
}

void AGenreSurvivalHorrorCharacter::Interact(const FInputActionValue& V)
{
	TArray<AActor*> Near;
	GetOverlappingActors(Near);
	for (AActor* A : Near)
	{
		if (A->IsA<AGenreSurvivalHorrorSaveRoom>()) { SaveAtRoom(); return; }
	}
	TArray<FOverlapResult> Hits;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(HorrorInteract), false, this);
	GetWorld()->OverlapMultiByChannel(Hits, GetActorLocation() + GetActorForwardVector() * 100.f, FQuat::Identity, ECC_WorldDynamic, FCollisionShape::MakeSphere(120.f), Q);
	for (const FOverlapResult& H : Hits)
	{
		if (AGenreSurvivalHorrorDoor* D = Cast<AGenreSurvivalHorrorDoor>(H.GetActor())) { D->Open(); return; }
	}
	for (const FOverlapResult& H : Hits)
	{
		AActor* A = H.GetActor();
		if (A && A->Tags.Num() >= 2 && A->Tags[0] == TEXT("Pickup") && Inventory->Add(A->Tags[1]))
		{
			FireFx(TEXT("pickup"), A->GetActorLocation());
			A->Destroy();
			return;
		}
	}
}

void AGenreSurvivalHorrorCharacter::ToggleFlashlight(const FInputActionValue& V) { Flashlight->Toggle(); }

void AGenreSurvivalHorrorCharacter::ToggleInventory(const FInputActionValue& V)
{
	bInventoryOpen = !bInventoryOpen;
	if (bInventoryOpen && Inventory->Count(TEXT("herb_green")) >= 2)
	{
		Inventory->Craft(TEXT("mixed_herb"));
	}
}

void AGenreSurvivalHorrorCharacter::ToggleCrouch(const FInputActionValue& V)
{
	bIsCrouched ? UnCrouch() : Crouch();
}

void AGenreSurvivalHorrorCharacter::RunStart(const FInputActionValue& V) { bRunning = true; }
void AGenreSurvivalHorrorCharacter::RunStop(const FInputActionValue& V) { bRunning = false; }

float AGenreSurvivalHorrorCharacter::GetStamina() const
{
	const UAbilitySystemComponent* ASC = GetAbilitySystemComponent();
	return ASC ? ASC->GetNumericAttribute(U__N__AttributeSet::GetStaminaAttribute()) : 100.f;
}

void AGenreSurvivalHorrorCharacter::SetStamina(float Value)
{
	if (UAbilitySystemComponent* ASC = GetAbilitySystemComponent())
	{
		ASC->SetNumericAttributeBase(U__N__AttributeSet::GetStaminaAttribute(), FMath::Clamp(Value, 0.f, 100.f));
	}
}

void AGenreSurvivalHorrorCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Speed = GetVelocity().Size2D();
	const bool bRun = bRunning && GetStamina() > 1.f && !bIsCrouched;
	GetCharacterMovement()->MaxWalkSpeed = bRun ? 520.f : 300.f;
	SetStamina(GetStamina() + (bRun && Speed > 10.f ? -15.f : 8.f) * DeltaSeconds);
	// low camera sway
	SwayTime += DeltaSeconds * (Speed > 10.f ? 6.f : 1.2f);
	const float A = GetDefault<UGenreSurvivalHorrorSettings>()->SwayDegrees;
	Camera->SetRelativeRotation(FRotator(FMath::Sin(SwayTime) * A * 0.5f, 0.f, FMath::Sin(SwayTime * 0.5f) * A));
	// noise for AI hearing while moving
	NoiseAccumulator += Speed > 10.f ? DeltaSeconds : 0.f;
	if (NoiseAccumulator > 0.5f)
	{
		NoiseAccumulator = 0.f;
		UAISense_Hearing::ReportNoiseEvent(this, GetActorLocation(), NoiseLoudness(bIsCrouched, bRun), this, 0.f, TEXT("Footstep"));
	}
	// heartbeat loop while hurt (loop_bound)
	const bool bHurt = GetHealth() > 0.f && GetHealth() < 34.f;
	U__N__FxSubsystem* Fx = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__FxSubsystem>() : nullptr;
	if (Fx && bHurt && HeartbeatLoop == 0)
	{
		HeartbeatLoop = Fx->StartLoop(this, TEXT("heartbeat"), NAME_None, GetRootComponent());
	}
	else if (Fx && !bHurt && HeartbeatLoop != 0)
	{
		Fx->StopLoop(HeartbeatLoop);
		HeartbeatLoop = 0;
	}
}

bool AGenreSurvivalHorrorCharacter::SaveAtRoom()
{
	U__N__SaveSubsystem* S = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__SaveSubsystem>() : nullptr;
	return S && S->Save(TEXT("horror_inventory"), Inventory) && S->Save(TEXT("horror_flashlight"), Flashlight);
}

bool AGenreSurvivalHorrorCharacter::LoadFromRoom()
{
	U__N__SaveSubsystem* S = GetGameInstance() ? GetGameInstance()->GetSubsystem<U__N__SaveSubsystem>() : nullptr;
	return S && S->Load(TEXT("horror_inventory"), Inventory) && S->Load(TEXT("horror_flashlight"), Flashlight);
}

void AGenreSurvivalHorrorCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Super::GetHudValues(Out);
	Out.Add(TEXT("health_state"), HealthState(GetHealth(), 100.f));
}

AGenreSurvivalHorrorSaveRoom::AGenreSurvivalHorrorSaveRoom()
{
	Room = CreateDefaultSubobject<UBoxComponent>(TEXT("Room"));
	RootComponent = Room;
	Room->SetBoxExtent(FVector(300.f, 300.f, 200.f));
	Room->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Room->bHiddenInGame = false;
	Room->ShapeColor = FColor::Green;
}

AGenreSurvivalHorrorDoor::AGenreSurvivalHorrorDoor()
{
	Panel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Panel"));
	RootComponent = Panel;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> ShapeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (ShapeMesh.Succeeded()) { Panel->SetStaticMesh(ShapeMesh.Object); }
	Panel->SetRelativeScale3D(FVector(0.1f, 1.2f, 2.2f));
	Panel->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Panel->SetMobility(EComponentMobility::Movable);
}

void AGenreSurvivalHorrorDoor::Open()
{
	if (bOpen)
	{
		return;
	}
	bOpen = true;
	AddActorLocalRotation(FRotator(0.f, 90.f, 0.f));
	if (UGameInstance* GI = GetGameInstance())
	{
		if (U__N__FxSubsystem* F = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			F->PlayFx(this, TEXT("door_creak"), TEXT("wood"), GetActorLocation(), GetActorRotation());
		}
	}
}

#undef LOCTEXT_NAMESPACE
