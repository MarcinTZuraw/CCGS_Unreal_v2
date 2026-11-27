#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "Engine/DeveloperSettings.h"
#include "GenreSurvivalHorrorFeature.generated.h"

/** Project Settings > Game > Genre Survival Horror. */
UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "Genre Survival Horror"))
class GENRESURVIVALHORROR_API UGenreSurvivalHorrorSettings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	/** true: first person; false: over the shoulder. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Camera") bool bFirstPerson = true;
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Camera") float SwayDegrees = 0.6f;
};

UCLASS()
class GENRESURVIVALHORROR_API UGenreSurvivalHorrorFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("survival_horror"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("health_state"), TEXT("battery"), TEXT("inventory")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
