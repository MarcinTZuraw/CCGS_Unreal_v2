#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "__N__FxBurst.generated.h"

class UInstancedStaticMeshComponent;
struct F__N__FxSlot;

/** Own procedural VFX (wlasny_PP): a burst of shrinking, falling instanced spheres in the row's colour.
 *  Used when a slot has no Niagara system, so every slot has a visual without third-party content. */
UCLASS(NotBlueprintable)
class __NU___API A__N__FxBurst : public AActor
{
	GENERATED_BODY()

public:
	A__N__FxBurst();
	virtual void Tick(float DeltaSeconds) override;

	static A__N__FxBurst* Spawn(UWorld* World, const FVector& Location, const F__N__FxSlot& Slot, bool bLoop = false);
	/** loop_bound: fade out within <= 250 ms, then destroy. */
	void StopLoop(float FadeSeconds);
	bool IsLooping() const { return bLoop; }

private:
	void Init(const F__N__FxSlot& Slot);
	FVector NewVelocity() const;

	UPROPERTY(VisibleAnywhere, Category = "FX")
	TObjectPtr<UInstancedStaticMeshComponent> Particles;

	TArray<FVector> Positions;
	TArray<FVector> Velocities;
	float Age = 0.f;
	float Lifetime = 0.6f;
	float Size = 1.f;
	float Speed = 300.f;
	float StopIn = -1.f;
	float StopFade = 0.25f;
	bool bLoop = false;
};
