#include "GenreFpsWeaponComponent.h"
#include "__N__FxSubsystem.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "TimerManager.h"
#include "GameFramework/Pawn.h"

UGenreFpsWeaponComponent::UGenreFpsWeaponComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UGenreFpsWeaponComponent::Fx(FName Event, const FVector& Where, FName Surface) const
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

void UGenreFpsWeaponComponent::SetTrigger(bool bHeld)
{
	if (bHeld && !bTrigger)
	{
		ClockUs = int64(1000000.0 / RoundsPerSecond);  // first shot on the press
	}
	bTrigger = bHeld;
}

int32 UGenreFpsWeaponComponent::AdvanceClock(float Dt)
{
	if (!bTrigger)
	{
		return 0;
	}
	const int64 Interval = int64(1000000.0 / RoundsPerSecond);
	ClockUs += int64(FMath::RoundToDouble(double(Dt) * 1000000.0));
	int32 Shots = 0;
	// tolerance of 1% of the interval: per-frame microsecond rounding (1/120 s = 8333 us, 360 frames = -120 us over 3 s)
	// must not drop a shot at high frame rates
	const int64 Tolerance = Interval / 100;
	while (ClockUs + Tolerance >= Interval)
	{
		ClockUs -= Interval;
		++Shots;
	}
	return Shots;
}

bool UGenreFpsWeaponComponent::FireOnce(const FVector& Start, const FVector& Dir, AActor* Instigator, FHitResult& OutHit)
{
	if (bReloading || Ammo <= 0)
	{
		Fx(TEXT("dry_fire"), Start);
		return false;
	}
	--Ammo;
	Fx(TEXT("shot"), Start + Dir * 60.f);
	Fx(TEXT("shell_casing"), Start + Dir * 30.f - FVector(0.f, 0.f, 40.f), TEXT("concrete"));
	UWorld* World = GetWorld();
	if (!World)
	{
		return true;
	}
	FCollisionQueryParams Params(SCENE_QUERY_STAT(GenreFpsHitscan), false, Instigator);
	Params.bReturnPhysicalMaterial = true;
	if (World->LineTraceSingleByChannel(OutHit, Start, Start + Dir * Range, ECC_Visibility, Params))
	{
		Fx(TEXT("hit"), OutHit.ImpactPoint, U__N__FxSubsystem::SurfaceName(OutHit.PhysMaterial.Get()));
		if (AActor* Target = OutHit.GetActor())
		{
			AController* C = Instigator && Cast<APawn>(Instigator) ? Cast<APawn>(Instigator)->GetController() : nullptr;
			UGameplayStatics::ApplyPointDamage(Target, Damage, Dir, OutHit, C, Instigator, nullptr);
			HitMarker = 0.2f;
		}
	}
	return true;
}

void UGenreFpsWeaponComponent::StartReload()
{
	if (bReloading || Ammo == MagazineSize || Reserve <= 0)
	{
		return;
	}
	bReloading = true;
	Fx(TEXT("reload"), GetOwner() ? GetOwner()->GetActorLocation() : FVector::ZeroVector);
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().SetTimer(ReloadTimer, FTimerDelegate::CreateUObject(this, &ThisClass::FinishReload), ReloadSeconds, false);
	}
}

void UGenreFpsWeaponComponent::FinishReload()
{
	const int32 Take = FMath::Min(MagazineSize - Ammo, Reserve);
	Ammo += Take;
	Reserve -= Take;
	bReloading = false;
}

void UGenreFpsWeaponComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	HitMarker = FMath::Max(0.f, HitMarker - DeltaTime);
}

void UGenreFpsWeaponComponent::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("crosshair"), FText::FromString(HitMarkerActive() ? TEXT("x") : TEXT("+")));
	Out.Add(TEXT("ammo"), FText::FromString(FString::Printf(TEXT("%d / %d%s"), Ammo, Reserve, bReloading ? TEXT(" (R)") : TEXT(""))));
	Out.Add(TEXT("hit_marker"), FText::FromString(HitMarkerActive() ? TEXT("1") : TEXT("0")));
}
