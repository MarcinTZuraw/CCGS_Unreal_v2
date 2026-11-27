#include "GenreActionAdventureCharacter.h"
#include "GenreActionAdventureFeature.h"
#include "GenreActionAdventureActors.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "EngineUtils.h"

#define LOCTEXT_NAMESPACE "GenreActionAdventure"

AGenreActionAdventureCharacter::AGenreActionAdventureCharacter()
{
	GenreId = TEXT("action_adventure");
	FeatureClass = UGenreActionAdventureFeature::StaticClass();
	PrimaryActorTick.bCanEverTick = true;
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(GetCapsuleComponent());
	Boom->bUsePawnControlRotation = true;
	Boom->bEnableCameraLag = true;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom);
	Abilities = CreateDefaultSubobject<UGenreActionAdventureAbilities>(TEXT("Abilities"));
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	float Arm; FVector Off;
	CameraFor(EGenreActionAdventureCameraContext::Explore, Arm, Off);
	Boom->TargetArmLength = Arm;
	Boom->SocketOffset = Off;
}

void AGenreActionAdventureCharacter::CameraFor(EGenreActionAdventureCameraContext Context, float& OutArm, FVector& OutOffset)
{
	switch (Context)
	{
	case EGenreActionAdventureCameraContext::Traversal: OutArm = 260.f; OutOffset = FVector(0.f, 0.f, 90.f); break;
	case EGenreActionAdventureCameraContext::Combat: OutArm = 340.f; OutOffset = FVector(0.f, 70.f, 40.f); break;
	default: OutArm = 420.f; OutOffset = FVector(0.f, 40.f, 60.f); break;
	}
}

FGenreActionAdventureLedge AGenreActionAdventureCharacter::FindLedge(const UWorld* World, const FVector& Feet, const FVector& Forward, const AActor* Ignore,
	float Reach, float MantleHeight, float ClimbHeight)
{
	FGenreActionAdventureLedge L;
	if (!World)
	{
		return L;
	}
	FCollisionQueryParams Q(SCENE_QUERY_STAT(AdventureLedge), false, Ignore);
	const FVector Fwd = Forward.GetSafeNormal2D();
	FHitResult Wall;
	const FVector Chest = Feet + FVector(0.f, 0.f, 60.f);
	if (!World->LineTraceSingleByChannel(Wall, Chest, Chest + Fwd * Reach, ECC_Visibility, Q))
	{
		return L;
	}
	L.WallNormal = Wall.ImpactNormal;
	const FVector Over = Wall.ImpactPoint + Fwd * 25.f;
	FHitResult Top;
	const FVector From = FVector(Over.X, Over.Y, Feet.Z + ClimbHeight + 50.f);
	if (!World->LineTraceSingleByChannel(Top, From, FVector(Over.X, Over.Y, Chest.Z), ECC_Visibility, Q) || Top.ImpactNormal.Z < 0.7f || Top.bStartPenetrating)
	{
		// wall without a reachable top within ClimbHeight: climbable face only
		L.bFound = true;
		L.bMantle = false;
		L.Height = ClimbHeight;
		L.Top = FVector(Over.X, Over.Y, Feet.Z + ClimbHeight);
		return L;
	}
	L.bFound = true;
	L.Top = Top.ImpactPoint;
	L.Height = Top.ImpactPoint.Z - Feet.Z;
	L.bMantle = L.Height <= MantleHeight;
	return L;
}

void AGenreActionAdventureCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* F)
{
	BindMoveLookJump(Input, F);
	Input->BindAction(F->Action(TEXT("IA_Interact")), ETriggerEvent::Started, this, &ThisClass::Interact);
	Input->BindAction(F->Action(TEXT("IA_Attack")), ETriggerEvent::Started, this, &ThisClass::Attack);
	Input->BindAction(F->Action(TEXT("IA_Traverse")), ETriggerEvent::Started, this, &ThisClass::Traverse);
	Input->BindAction(F->Action(TEXT("IA_UseAbility")), ETriggerEvent::Started, this, &ThisClass::UseAbility);
}

AGenreActionAdventureInteractable* AGenreActionAdventureCharacter::FindInteractable() const
{
	AGenreActionAdventureInteractable* Best = nullptr;
	float BestD = 250.f;
	for (TActorIterator<AGenreActionAdventureInteractable> It(GetWorld()); It; ++It)
	{
		const float D = FVector::Dist(It->GetActorLocation(), GetActorLocation());
		if (D < BestD) { BestD = D; Best = *It; }
	}
	return Best;
}

void AGenreActionAdventureCharacter::Interact(const FInputActionValue& V)
{
	if (AGenreActionAdventureInteractable* I = FindInteractable())
	{
		I->Interact(this);
	}
}

void AGenreActionAdventureCharacter::Attack(const FInputActionValue& V)
{
	const double Now = GetWorld()->GetTimeSeconds();
	if (Now - LastAttack < 0.5 || bMantling || bClimbing)
	{
		return;
	}
	LastAttack = Now;
	MeleeStrike(150.f, 60.f, 20.f);  // fires melee_swing before the sweep, hit per impact
}

void AGenreActionAdventureCharacter::UseAbility(const FInputActionValue& V)
{
	if (Abilities->Has(TAG_GenreActionAdventure_Ability_Gate))
	{
		FireFx(TEXT("ability_cast"), GetActorLocation());
		if (AGenreActionAdventureGate* G = Cast<AGenreActionAdventureGate>(FindInteractable()))
		{
			G->Interact(this);
		}
	}
	else
	{
		FireFx(TEXT("ui_error"), GetActorLocation());
	}
}

void AGenreActionAdventureCharacter::StartMantle(const FVector& Top)
{
	bMantling = true;
	bClimbing = false;
	MantleFrom = GetActorLocation();
	MantleTo = Top + FVector(0.f, 0.f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2.f);
	MantleAlpha = 0.f;
	GetCharacterMovement()->SetMovementMode(MOVE_Flying);
	GetCharacterMovement()->StopMovementImmediately();
	FireFx(TEXT("mantle"), Top, FloorSurface());
}

void AGenreActionAdventureCharacter::Traverse(const FInputActionValue& V)
{
	if (bMantling)
	{
		return;
	}
	if (bClimbing)
	{
		bClimbing = false;  // let go
		GetCharacterMovement()->SetMovementMode(MOVE_Falling);
		return;
	}
	const FVector Feet = GetActorLocation() - FVector(0.f, 0.f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
	const FGenreActionAdventureLedge L = FindLedge(GetWorld(), Feet, GetActorForwardVector(), this);
	if (!L.bFound)
	{
		return;
	}
	if (L.bMantle)
	{
		StartMantle(L.Top);
	}
	else
	{
		bClimbing = true;
		GetCharacterMovement()->SetMovementMode(MOVE_Flying);
		GetCharacterMovement()->StopMovementImmediately();
		SetActorRotation((-L.WallNormal).Rotation());
		FireFx(TEXT("climb_grab"), GetActorLocation(), TEXT("stone"));
	}
}

void AGenreActionAdventureCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (bMantling)
	{
		MantleAlpha = FMath::Min(1.f, MantleAlpha + DeltaSeconds / 0.35f);
		const FVector Up = FMath::Lerp(MantleFrom, FVector(MantleFrom.X, MantleFrom.Y, MantleTo.Z), FMath::Min(1.f, MantleAlpha * 2.f));
		SetActorLocation(FMath::Lerp(Up, MantleTo, FMath::Max(0.f, MantleAlpha * 2.f - 1.f)));
		if (MantleAlpha >= 1.f)
		{
			bMantling = false;
			GetCharacterMovement()->SetMovementMode(MOVE_Walking);
		}
	}
	else if (bClimbing)
	{
		const FVector Input = ConsumeMovementInputVector();
		AddActorWorldOffset(FVector(0.f, 0.f, 200.f * DeltaSeconds * FMath::Clamp(Input.Size(), 0.f, 1.f)), true);
		const FVector Feet = GetActorLocation() - FVector(0.f, 0.f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
		const FGenreActionAdventureLedge L = FindLedge(GetWorld(), Feet, GetActorForwardVector(), this);
		if (!L.bFound)
		{
			bClimbing = false;
			GetCharacterMovement()->SetMovementMode(MOVE_Falling);
		}
		else if (L.bMantle)
		{
			StartMantle(L.Top);
		}
	}
	const bool bCombat = GetWorld()->GetTimeSeconds() - LastAttack < 3.0;
	const EGenreActionAdventureCameraContext Ctx = (bMantling || bClimbing) ? EGenreActionAdventureCameraContext::Traversal
		: bCombat ? EGenreActionAdventureCameraContext::Combat : EGenreActionAdventureCameraContext::Explore;
	float Arm; FVector Off;
	CameraFor(Ctx, Arm, Off);
	Boom->TargetArmLength = FMath::FInterpTo(Boom->TargetArmLength, Arm, DeltaSeconds, 5.f);
	Boom->SocketOffset = FMath::VInterpTo(Boom->SocketOffset, Off, DeltaSeconds, 5.f);
}

void AGenreActionAdventureCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Super::GetHudValues(Out);
	const AGenreActionAdventureInteractable* I = GetWorld() ? FindInteractable() : nullptr;
	Out.Add(TEXT("prompt"), I ? FText::Format(LOCTEXT("PromptFmt", "[E] {0}"), I->GetPrompt()) : LOCTEXT("NoPrompt", "-"));
}

#undef LOCTEXT_NAMESPACE
