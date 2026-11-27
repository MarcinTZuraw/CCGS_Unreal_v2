#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "GenreTppActionFeature.generated.h"

UCLASS()
class GENRETPPACTION_API UGenreTppActionFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("tpp_action"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("health"), TEXT("stamina"), TEXT("lock_on")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
