#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "GenreStrategySelection.generated.h"

class AGenreStrategyUnit;

/** Selection (click and box) and the resource total of the player. */
UCLASS()
class GENRESTRATEGY_API UGenreStrategySelection : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Indices of Points inside the screen rectangle spanned by A and B. */
	static TArray<int32> InRect(const TArray<FVector2D>& Points, const FVector2D& A, const FVector2D& B);
	/** Formation offsets: a square grid centred on the target, Spacing apart. */
	static TArray<FVector> Formation(int32 Count, float Spacing);
	/** Grid placement: Size cells at Cell are inside Bounds and free. */
	static bool IsPlacementValid(const FIntPoint& Cell, const FIntPoint& Size, const TSet<FIntPoint>& Occupied, const FIntRect& Bounds);

	void SelectOnly(AGenreStrategyUnit* Unit);
	void SelectMany(const TArray<AGenreStrategyUnit*>& Units);
	void Clear();
	/** Move order for the selection: formation around Target. Returns the units ordered. */
	int32 CommandMove(const FVector& Target);
	const TArray<TWeakObjectPtr<AGenreStrategyUnit>>& GetSelected() const { return Selected; }
	int32 NumSelected() const;

	void AddResources(int32 Amount) { Resources += Amount; }
	int32 GetResources() const { return Resources; }

private:
	TArray<TWeakObjectPtr<AGenreStrategyUnit>> Selected;
	int32 Resources = 0;
};
