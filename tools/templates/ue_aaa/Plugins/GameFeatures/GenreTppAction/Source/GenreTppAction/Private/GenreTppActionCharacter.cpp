#include "GenreTppActionCharacter.h"
#include "GenreTppActionFeature.h"
#include "GenreTppActionComboComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EnhancedInputComponent.h"
#include "EngineUtils.h"
#include "Kismet/KismetMathLibrary.h"

#define LOCTEXT_NAMESPACE "GenreTppAction"

AGenreTppActionCharacter::AGenreTppActionCharacter()
{
	GenreId = TEXT("tpp_action");
	FeatureClass = UGenreTppActionFeature::StaticClass();
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(RootComponent);
	Boom->TargetArmLength = 380.f;
	Boom->bUsePawnControlRotation = true;
	Boom->bDoCollisionTest = true;  // collision probe
	Boom->ProbeSize = 12.f;
	Boom->SocketOffset = FVector(0.f, 50.f, 60.f);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom);
	Combo = CreateDefaultSubobject<UGenreTppActionComboComponent>(TEXT("Combo"));
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.f, 600.f, 0.f);
}

void AGenreTppActionCharacter::BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* F)
{
	BindMoveLookJump(Input, F);
	Input->BindAction(F->Action(TEXT("IA_LightAttack")), ETriggerEvent::Started, this, &ThisClass::Light);
	Input->BindAction(F->Action(TEXT("IA_HeavyAttack")), ETriggerEvent::Started, this, &ThisClass::Heavy);
	Input->BindAction(F->Action(TEXT("IA_Dodge")), ETriggerEvent::Started, this, &ThisClass::Dodge);
	Input->BindAction(F->Action(TEXT("IA_Block")), ETriggerEvent::Started, this, &ThisClass::BlockOn);
	Input->BindAction(F->Action(TEXT("IA_Block")), ETriggerEvent::Completed, this, &ThisClass::BlockOff);
	Input->BindAction(F->Action(TEXT("IA_LockOn")), ETriggerEvent::Started, this, &ThisClass::ToggleLockOn);
}

void AGenreTppActionCharacter::Attack(bool bHeavy)
{
	if (IsDead() || bBlocking)
	{
		return;
	}
	const int32 Step = Combo->TryAttack(bHeavy, GetWorld()->GetTimeSeconds());
	Combo->StrikeTargets(Step, bHeavy);
}

void AGenreTppActionCharacter::Dodge(const FInputActionValue& V)
{
	if (IsDead() || !Combo->TryDodge(GetWorld()->GetTimeSeconds()))
	{
		return;
	}
	const FVector Dir = GetLastMovementInputVector().IsNearlyZero() ? -GetActorForwardVector() : GetLastMovementInputVector().GetSafeNormal();
	LaunchCharacter(Dir * 900.f + FVector(0.f, 0.f, 150.f), true, true);
}

void AGenreTppActionCharacter::ToggleLockOn(const FInputActionValue& V)
{
	if (LockTarget.IsValid())
	{
		LockTarget.Reset();
		return;
	}
	float Best = LockOnRange;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (*It != this && It->ActorHasTag(TEXT("LockOnTarget")))
		{
			const float D = FVector::Dist(It->GetActorLocation(), GetActorLocation());
			if (D < Best) { Best = D; LockTarget = *It; }
		}
	}
	if (LockTarget.IsValid())
	{
		FireFx(TEXT("lock_on"), LockTarget->GetActorLocation());
	}
}

void AGenreTppActionCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (LockTarget.IsValid() && Controller)
	{
		// keep the target framed: steer the control rotation toward it
		const FRotator Want = UKismetMathLibrary::FindLookAtRotation(Camera->GetComponentLocation(), LockTarget->GetActorLocation());
		Controller->SetControlRotation(FMath::RInterpTo(Controller->GetControlRotation(), FRotator(FMath::Clamp(Want.Pitch, -30.f, 10.f), Want.Yaw, 0.f), DeltaSeconds, 8.f));
		if (FVector::Dist(LockTarget->GetActorLocation(), GetActorLocation()) > LockOnRange * 1.3f)
		{
			LockTarget.Reset();
		}
	}
}

float AGenreTppActionCharacter::TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (Combo->IsInvulnerable(GetWorld()->GetTimeSeconds()))
	{
		return 0.f;  // dodge i-frames
	}
	if (bBlocking)
	{
		FireFx(TEXT("block_parry"), GetActorLocation() + GetActorForwardVector() * 50.f);
		Damage *= 0.25f;
	}
	return Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
}

void AGenreTppActionCharacter::GetHudValues(TMap<FName, FText>& Out) const
{
	Super::GetHudValues(Out);
	Out.Add(TEXT("lock_on"), LockTarget.IsValid() ? FText::FromString(LockTarget->GetName()) : LOCTEXT("NoTarget", "-"));
}

#undef LOCTEXT_NAMESPACE
