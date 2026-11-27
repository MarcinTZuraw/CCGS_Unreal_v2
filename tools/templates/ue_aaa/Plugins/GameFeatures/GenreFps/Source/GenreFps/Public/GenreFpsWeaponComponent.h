#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "__N__HudInfo.h"
#include "GenreFpsWeaponComponent.generated.h"

/** Hitscan weapon: fixed-clock fire rate (integer microsecond accumulator, independent of frame time),
 *  magazine + reserve, reload. Effects: shot, shell_casing, hit, dry_fire, reload. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENREFPS_API UGenreFpsWeaponComponent : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	UGenreFpsWeaponComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	UPROPERTY(EditAnywhere, Category = "Weapon") int32 MagazineSize = 30;
	UPROPERTY(EditAnywhere, Category = "Weapon") int32 ReserveStart = 90;
	UPROPERTY(EditAnywhere, Category = "Weapon") float RoundsPerSecond = 10.f;
	UPROPERTY(EditAnywhere, Category = "Weapon") float Damage = 25.f;
	UPROPERTY(EditAnywhere, Category = "Weapon") float Range = 10000.f;
	UPROPERTY(EditAnywhere, Category = "Weapon") float ReloadSeconds = 1.2f;

	void SetTrigger(bool bHeld);
	/** Advances the fire clock by Dt; returns how many shots are due (ammo permitting). */
	int32 AdvanceClock(float Dt);
	/** One shot from Start along Dir: consumes a round, traces, damages. False when empty or reloading (dry fire). */
	bool FireOnce(const FVector& Start, const FVector& Dir, AActor* Instigator, FHitResult& OutHit);
	void StartReload();
	void FinishReload();

	int32 GetAmmo() const { return Ammo; }
	int32 GetReserve() const { return Reserve; }
	bool IsReloading() const { return bReloading; }
	bool HitMarkerActive() const { return HitMarker > 0.f; }

private:
	void Fx(FName Event, const FVector& Where, FName Surface = NAME_None) const;

	int32 Ammo = 30;
	int32 Reserve = 90;
	bool bReloading = false;
	bool bTrigger = false;
	int64 ClockUs = 0;
	float HitMarker = 0.f;
	FTimerHandle ReloadTimer;
};
