#include "GenreFpsCharacter.h"
#include "GenreFpsFeature.h"
#include "GenreFpsWeaponComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

AGenreFpsCharacter::AGenreFpsCharacter()
{
	GenreId = TEXT("fps");
	FeatureClass = UGenreFpsFeature::StaticClass();
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetRelativeLocation(FVector(0.f, 0.f, 64.f));  // eye height
	Camera->bUsePawnControlRotation = true;
	Weapon = CreateDefaultSubobject<UGenreFpsWeaponComponent>(TEXT("Weapon"));
	bUseControllerRotationYaw = true;
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
	GetCharacterMovement()->GetNavAgentPropertiesRef().bCanCrouch = true;
	GetCharacterMovement()->MaxWalkSpeedCrouched = 250.f;
	FRichCurve* C = AdsFovCurve.GetRichCurve();
	C->AddKey(0.f, 90.f);
	C->AddKey(1.f, 60.f);
}

float AGenreFpsCharacter::FovForAlpha(float Alpha) const
{
	return AdsFovCurve.GetRichCurveConst()->Eval(FMath::Clamp(Alpha, 0.f, 1.f), 90.f);
}

void AGenreFpsCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* F)
{
	BindMoveLookJump(Input, F);
	Input->BindAction(F->Action(TEXT("IA_Fire")), ETriggerEvent::Started, this, &ThisClass::FirePressed);
	Input->BindAction(F->Action(TEXT("IA_Fire")), ETriggerEvent::Completed, this, &ThisClass::FireReleased);
	Input->BindAction(F->Action(TEXT("IA_Aim")), ETriggerEvent::Started, this, &ThisClass::AimPressed);
	Input->BindAction(F->Action(TEXT("IA_Aim")), ETriggerEvent::Completed, this, &ThisClass::AimReleased);
	Input->BindAction(F->Action(TEXT("IA_Reload")), ETriggerEvent::Started, this, &ThisClass::Reload);
	Input->BindAction(F->Action(TEXT("IA_Sprint")), ETriggerEvent::Started, this, &ThisClass::SprintOn);
	Input->BindAction(F->Action(TEXT("IA_Sprint")), ETriggerEvent::Completed, this, &ThisClass::SprintOff);
	Input->BindAction(F->Action(TEXT("IA_Crouch")), ETriggerEvent::Started, this, &ThisClass::CrouchToggle);
	Input->BindAction(F->Action(TEXT("IA_Interact")), ETriggerEvent::Started, this, &ThisClass::Interact);
}

void AGenreFpsCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AdsAlpha = FMath::FInterpConstantTo(AdsAlpha, bAiming ? 1.f : 0.f, DeltaSeconds, 1.f / FMath::Max(AdsSeconds, 0.01f));
	Camera->SetFieldOfView(FovForAlpha(AdsAlpha));
	const int32 Shots = IsDead() ? 0 : Weapon->AdvanceClock(DeltaSeconds);
	for (int32 i = 0; i < Shots; ++i)
	{
		FVector Eye;
		FRotator Aim;
		GetActorEyesViewPoint(Eye, Aim);
		FHitResult Hit;
		if (!Weapon->FireOnce(Eye, Aim.Vector(), this, Hit))
		{
			Weapon->SetTrigger(false);
			Weapon->StartReload();
			break;
		}
	}
}

void AGenreFpsCharacter::FirePressed(const FInputActionValue& V) { Weapon->SetTrigger(true); }
void AGenreFpsCharacter::FireReleased(const FInputActionValue& V) { Weapon->SetTrigger(false); }
void AGenreFpsCharacter::Reload(const FInputActionValue& V) { Weapon->StartReload(); }
void AGenreFpsCharacter::SprintOn(const FInputActionValue& V) { GetCharacterMovement()->MaxWalkSpeed = SprintSpeed; }
void AGenreFpsCharacter::SprintOff(const FInputActionValue& V) { GetCharacterMovement()->MaxWalkSpeed = WalkSpeed; }

void AGenreFpsCharacter::CrouchToggle(const FInputActionValue& V)
{
	if (bIsCrouched) { UnCrouch(); } else { Crouch(); }
}

void AGenreFpsCharacter::Interact(const FInputActionValue& V)
{
	TakeNearbyPickup(200.f);
}

void AGenreFpsCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Super::GetHudValues(Out);
}
