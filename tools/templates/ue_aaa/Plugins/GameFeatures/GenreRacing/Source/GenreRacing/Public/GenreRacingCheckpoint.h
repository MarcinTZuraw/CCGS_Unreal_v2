#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GenreRacingCheckpoint.generated.h"

class UBoxComponent;

/** Gate: a vehicle overlapping it passes checkpoint Index (only counts in order). */
UCLASS()
class GENRERACING_API AGenreRacingCheckpoint : public AActor
{
	GENERATED_BODY()

public:
	AGenreRacingCheckpoint();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Race") int32 Index = 0;

private:
	UFUNCTION() void OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit);
	UPROPERTY(VisibleAnywhere, Category = "Race") TObjectPtr<UBoxComponent> Gate;
};
