#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "GenreRpgFeature.generated.h"

UCLASS()
class GENRERPG_API UGenreRpgFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("rpg"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("health"), TEXT("xp"), TEXT("quest"), TEXT("dialogue")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
