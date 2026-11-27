#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "NativeGameplayTags.h"
#include "GenreActionAdventureFeature.generated.h"

/** Native ability tags: a granted ability opens gates that require it. */
GENREACTIONADVENTURE_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(TAG_GenreActionAdventure_Ability_Gate);

UCLASS()
class GENREACTIONADVENTURE_API UGenreActionAdventureFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("action_adventure"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("health"), TEXT("prompt")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
