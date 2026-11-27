#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GenreStrategyUnit.generated.h"

class UDecalComponent;

/** RTS unit: AIController move-to on the NavMesh; without a path it steers directly (StepDirect). */
UCLASS()
class GENRESTRATEGY_API AGenreStrategyUnit : public ACharacter
{
	GENERATED_BODY()

public:
	AGenreStrategyUnit();
	virtual void Tick(float DeltaSeconds) override;

	void CommandMove(const FVector& Target);
	/** Direct steering step (no NavMesh): returns true when arrived. */
	bool StepDirect(float Dt);
	bool HasArrived() const;
	void SetSelected(bool bOn);
	bool IsSelected() const { return bSelected; }
	FVector GetMoveTarget() const { return MoveTarget; }

	UPROPERTY(EditAnywhere, Category = "Unit") float AcceptRadius = 60.f;
	UPROPERTY(EditAnywhere, Category = "Unit") float DirectSpeed = 400.f;

private:
	UPROPERTY(VisibleAnywhere, Category = "Unit") TObjectPtr<UDecalComponent> SelectionRing;
	FVector MoveTarget = FVector::ZeroVector;
	bool bHasTarget = false;
	bool bDirect = false;
	bool bSelected = false;
};
