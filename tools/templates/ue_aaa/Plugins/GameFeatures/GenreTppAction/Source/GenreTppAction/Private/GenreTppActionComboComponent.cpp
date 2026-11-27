#include "GenreTppActionComboComponent.h"
#include "__N__FxSubsystem.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "Engine/OverlapResult.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/Pawn.h"

UGenreTppActionComboComponent::UGenreTppActionComboComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UGenreTppActionComboComponent::Fx(FName Event, const FVector& Where, FName Surface) const
{
	const UWorld* W = GetWorld();
	if (UGameInstance* GI = W ? W->GetGameInstance() : nullptr)
	{
		if (U__N__FxSubsystem* Fx = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			Fx->PlayFx(this, Event, Surface, Where, FRotator::ZeroRotator);
		}
	}
}

int32 UGenreTppActionComboComponent::TryAttack(bool bHeavy, double Now)
{
	const float Cost = bHeavy ? HeavyCost : LightCost;
	if (Stamina < Cost)
	{
		return -1;
	}
	Stamina -= Cost;
	Step = (Now - LastAttack <= ComboWindow) ? (Step + 1) % StepDamage.Num() : 0;
	LastAttack = Now;
	return Step;
}

float UGenreTppActionComboComponent::DamageFor(int32 InStep, bool bHeavy) const
{
	return StepDamage.IsValidIndex(InStep) ? StepDamage[InStep] * (bHeavy ? 1.6f : 1.f) : 0.f;
}

int32 UGenreTppActionComboComponent::StrikeTargets(int32 InStep, bool bHeavy)
{
	AActor* Owner = GetOwner();
	UWorld* World = GetWorld();
	if (!Owner || !World || InStep < 0)
	{
		return 0;
	}
	const FVector Center = Owner->GetActorLocation() + Owner->GetActorForwardVector() * Reach;
	Fx(TEXT("melee_swing"), Center);
	TArray<FOverlapResult> Overlaps;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(GenreTppStrike), false, Owner);
	World->OverlapMultiByObjectType(Overlaps, Center, FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects),
		FCollisionShape::MakeSphere(Radius), Params);
	TSet<AActor*> Done;
	for (const FOverlapResult& O : Overlaps)
	{
		AActor* A = O.GetActor();
		if (!A || A == Owner || Done.Contains(A) || !A->CanBeDamaged())
		{
			continue;
		}
		Done.Add(A);
		AController* C = Cast<APawn>(Owner) ? Cast<APawn>(Owner)->GetController() : nullptr;
		UGameplayStatics::ApplyDamage(A, DamageFor(InStep, bHeavy), C, Owner, nullptr);
		Fx(TEXT("hit"), A->GetActorLocation(), TEXT("flesh"));
	}
	return Done.Num();
}

bool UGenreTppActionComboComponent::TryDodge(double Now)
{
	if (Stamina < DodgeCost)
	{
		return false;
	}
	Stamina -= DodgeCost;
	InvulnerableUntil = Now + InvulnerableSeconds;
	if (GetOwner())
	{
		Fx(TEXT("dodge"), GetOwner()->GetActorLocation(), TEXT("default"));
	}
	return true;
}

void UGenreTppActionComboComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Stamina = FMath::Min(MaxStamina, Stamina + StaminaRegen * DeltaTime);
}

void UGenreTppActionComboComponent::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("stamina"), FText::FromString(FString::Printf(TEXT("%d / %d"), FMath::RoundToInt(Stamina), FMath::RoundToInt(MaxStamina))));
}
