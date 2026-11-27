#include "__N__Character.h"
#include "__N__PlayerState.h"
#include "__N__AttributeSet.h"
#include "__N__FxSubsystem.h"
#include "__N__Input.h"
#include "__N__GenreFeatureComponent.h"
#include "Components/GameFrameworkComponentManager.h"
#include "__N__Log.h"
#include "AbilitySystemComponent.h"
#include "EnhancedInputComponent.h"
#include "InputMappingContext.h"
#include "InputAction.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/OverlapResult.h"
#include "Engine/DamageEvents.h"
#include "CollisionQueryParams.h"

#define LOCTEXT_NAMESPACE "CcgsCharacter"

A__N__Character::A__N__Character()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(42.f, 96.f);
	GetCharacterMovement()->JumpZVelocity = 600.f;
	GetCharacterMovement()->AirControl = 0.35f;
	GetCharacterMovement()->MaxWalkSpeed = 500.f;
}

UAbilitySystemComponent* A__N__Character::GetAbilitySystemComponent() const
{
	const A__N__PlayerState* PS = GetPlayerState<A__N__PlayerState>();
	return PS ? PS->GetAbilitySystemComponent() : nullptr;
}

void A__N__Character::InitAbilityActorInfo()
{
	if (A__N__PlayerState* PS = GetPlayerState<A__N__PlayerState>())
	{
		PS->GetAbilitySystemComponent()->InitAbilityActorInfo(PS, this);
	}
}

void A__N__Character::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	InitAbilityActorInfo();
}

void A__N__Character::OnRep_PlayerState()
{
	Super::OnRep_PlayerState();
	InitAbilityActorInfo();
}

float A__N__Character::GetHealth() const
{
	const A__N__PlayerState* PS = GetPlayerState<A__N__PlayerState>();
	return PS && PS->GetAttributes() ? PS->GetAttributes()->GetHealth() : 0.f;
}

void A__N__Character::PreInitializeComponents()
{
	Super::PreInitializeComponents();
	UGameFrameworkComponentManager::AddGameFrameworkComponentReceiver(this);
}

void A__N__Character::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameFrameworkComponentManager::RemoveGameFrameworkComponentReceiver(this);
	Super::EndPlay(Reason);
}

void A__N__Character::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!EIC)
	{
		UE_LOG(LogCcgsGame, Warning, TEXT("%s: no EnhancedInputComponent (DefaultInput.ini DefaultInputComponentClass)"), *GetName());
		return;
	}
	Feature = U__N__GenreFeatureComponent::FindOrCreateFor(this, FeatureClass);
	if (Feature)
	{
		BuildInput(EIC, Feature);
	}
}

void A__N__Character::BindMoveLookJump(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature)
{
	if (UInputAction* A = InFeature->Action(TEXT("IA_Move")))
	{
		Input->BindAction(A, ETriggerEvent::Triggered, this, &ThisClass::Move);
	}
	if (UInputAction* A = InFeature->Action(TEXT("IA_Look")))
	{
		Input->BindAction(A, ETriggerEvent::Triggered, this, &ThisClass::Look);
	}
	if (UInputAction* A = InFeature->Action(TEXT("IA_Jump")))
	{
		Input->BindAction(A, ETriggerEvent::Started, this, &ACharacter::Jump);
		Input->BindAction(A, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
	}
}

void A__N__Character::Move(const FInputActionValue& Value)
{
	const FVector2D V = Value.Get<FVector2D>();
	if (!Controller || bDead)
	{
		return;
	}
	const FRotator Yaw(0.f, Controller->GetControlRotation().Yaw, 0.f);
	AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::X), V.Y);
	AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), V.X);
}

void A__N__Character::Look(const FInputActionValue& Value)
{
	const FVector2D V = Value.Get<FVector2D>();
	AddControllerYawInput(V.X);
	AddControllerPitchInput(-V.Y);
}

FName A__N__Character::FloorSurface() const
{
	const FFindFloorResult& Floor = GetCharacterMovement()->CurrentFloor;
	return U__N__FxSubsystem::SurfaceName(Floor.HitResult.PhysMaterial.Get());
}

void A__N__Character::FireFx(FName Event, FVector Location, FName Surface)
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (U__N__FxSubsystem* Fx = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			Fx->PlayFx(this, Event, Surface.IsNone() ? FName(TEXT("default")) : Surface, Location, GetActorRotation());
		}
	}
}

void A__N__Character::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const UCharacterMovementComponent* CMC = GetCharacterMovement();
	if (CMC->IsMovingOnGround() && GetVelocity().Size2D() > 50.f)
	{
		StrideAccumulator += GetVelocity().Size2D() * DeltaSeconds;
		if (StrideAccumulator >= StrideLength)
		{
			StrideAccumulator = 0.f;
			FireFx(TEXT("footstep"), GetActorLocation() - FVector(0.f, 0.f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight()), FloorSurface());
		}
	}
}

void A__N__Character::OnJumped_Implementation()
{
	Super::OnJumped_Implementation();
	FireFx(TEXT("jump"), GetActorLocation(), FloorSurface());
}

void A__N__Character::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	FireFx(TEXT("land"), Hit.ImpactPoint, U__N__FxSubsystem::SurfaceName(Hit.PhysMaterial.Get()));
}

float A__N__Character::TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	const float Applied = Super::TakeDamage(Damage, DamageEvent, EventInstigator, DamageCauser);
	if (bDead || Applied <= 0.f)
	{
		return Applied;
	}
	if (UAbilitySystemComponent* ASC = GetAbilitySystemComponent())
	{
		ASC->ApplyModToAttribute(U__N__AttributeSet::GetHealthAttribute(), EGameplayModOp::Additive, -Applied);
	}
	FireFx(TEXT("damage_taken"), GetActorLocation());
	if (GetHealth() <= 0.f)
	{
		Die();
	}
	return Applied;
}

void A__N__Character::Die()
{
	bDead = true;
	FireFx(TEXT("death"), GetActorLocation(), FloorSurface());
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_DEATH %s genre=%s"), *GetName(), *GenreId.ToString());
	GetCharacterMovement()->DisableMovement();
	TWeakObjectPtr<A__N__Character> Self(this);
	GetWorldTimerManager().SetTimer(RespawnTimer, FTimerDelegate::CreateLambda([Self]()
	{
		if (!Self.IsValid())
		{
			return;
		}
		AController* C = Self->GetController();
		AGameModeBase* GM = Self->GetWorld()->GetAuthGameMode();
		if (UAbilitySystemComponent* ASC = Self->GetAbilitySystemComponent())
		{
			ASC->SetNumericAttributeBase(U__N__AttributeSet::GetHealthAttribute(), 100.f);
		}
		Self->Destroy();
		if (C && GM)
		{
			GM->RestartPlayer(C);
		}
	}), 3.0f, false);
}

bool A__N__Character::FireHitscan(float Range, float Damage, FHitResult& OutHit)
{
	FVector Eye;
	FRotator Aim;
	GetActorEyesViewPoint(Eye, Aim);
	const FVector End = Eye + Aim.Vector() * Range;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(CcgsHitscan), false, this);
	Params.bReturnPhysicalMaterial = true;
	FireFx(TEXT("shot"), Eye + Aim.Vector() * 60.f);
	if (!GetWorld()->LineTraceSingleByChannel(OutHit, Eye, End, ECC_Visibility, Params))
	{
		return false;
	}
	FireFx(TEXT("hit"), OutHit.ImpactPoint, U__N__FxSubsystem::SurfaceName(OutHit.PhysMaterial.Get()));
	if (AActor* Target = OutHit.GetActor())
	{
		UGameplayStatics::ApplyPointDamage(Target, Damage, Aim.Vector(), OutHit, GetController(), this, nullptr);
	}
	return true;
}

int32 A__N__Character::MeleeStrike(float Reach, float Radius, float Damage)
{
	const FVector Start = GetActorLocation() + GetActorForwardVector() * 40.f;
	const FVector End = Start + GetActorForwardVector() * Reach;
	TArray<FHitResult> Hits;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(CcgsMelee), false, this);
	Params.bReturnPhysicalMaterial = true;
	GetWorld()->SweepMultiByChannel(Hits, Start, End, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(Radius), Params);
	FireFx(TEXT("melee_swing"), Start);
	TSet<AActor*> Done;
	int32 Count = 0;
	for (const FHitResult& Hit : Hits)
	{
		AActor* A = Hit.GetActor();
		if (!A || Done.Contains(A))
		{
			continue;
		}
		Done.Add(A);
		++Count;
		FireFx(TEXT("hit"), Hit.ImpactPoint, U__N__FxSubsystem::SurfaceName(Hit.PhysMaterial.Get()));
		if (Cast<APawn>(A))
		{
			UGameplayStatics::ApplyDamage(A, Damage, GetController(), this, nullptr);
		}
	}
	return Count;
}

bool A__N__Character::TakeNearbyPickup(float Radius)
{
	TArray<FOverlapResult> Overlaps;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(CcgsPickup), false, this);
	GetWorld()->OverlapMultiByObjectType(Overlaps, GetActorLocation(), FQuat::Identity,
		FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), FCollisionShape::MakeSphere(Radius), Params);
	AActor* Best = nullptr;
	float BestDist = TNumericLimits<float>::Max();
	for (const FOverlapResult& O : Overlaps)
	{
		AActor* A = O.GetActor();
		if (A && A->ActorHasTag(TEXT("Pickup")))
		{
			const float D = FVector::DistSquared(A->GetActorLocation(), GetActorLocation());
			if (D < BestDist)
			{
				BestDist = D;
				Best = A;
			}
		}
	}
	if (!Best)
	{
		return false;
	}
	FireFx(TEXT("pickup"), Best->GetActorLocation());
	Best->Destroy();
	return true;
}

void A__N__Character::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("health"), FText::AsNumber(FMath::RoundToInt(GetHealth())));
}

#undef LOCTEXT_NAMESPACE
