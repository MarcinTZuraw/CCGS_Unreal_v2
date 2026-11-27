#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "GenreStrategyFeature.generated.h"

UCLASS()
class GENRESTRATEGY_API UGenreStrategyFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("strategy"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("resources"), TEXT("selected"), TEXT("minimap")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
