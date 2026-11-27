#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GenreStrategyResourceComponent.generated.h"

/** Resource node / gatherer: every GatherSeconds adds AmountPerTick to the player's resources (resource_gather). */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRESTRATEGY_API UGenreStrategyResourceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UGenreStrategyResourceComponent();
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Advances the gather clock; returns the amount gathered in this step. */
	int32 Gather(float Dt);

	UPROPERTY(EditAnywhere, Category = "Resource") int32 AmountPerTick = 5;
	UPROPERTY(EditAnywhere, Category = "Resource") float GatherSeconds = 1.f;
	UPROPERTY(EditAnywhere, Category = "Resource") int32 Remaining = 1000;

private:
	float Clock = 0.f;
};
