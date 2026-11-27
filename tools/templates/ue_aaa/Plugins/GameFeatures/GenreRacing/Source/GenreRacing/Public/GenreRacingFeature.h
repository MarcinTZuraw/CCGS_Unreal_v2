#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "GenreRacingFeature.generated.h"

UCLASS()
class GENRERACING_API UGenreRacingFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("racing"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("speed"), TEXT("lap"), TEXT("lap_time"), TEXT("race")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
