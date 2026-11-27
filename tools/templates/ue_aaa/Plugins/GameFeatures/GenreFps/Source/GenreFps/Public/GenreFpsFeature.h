#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "GenreFpsFeature.generated.h"

/** fps feature component (added to the player controller by /GenreFps/GenreFps): IMC + HUD. */
UCLASS()
class GENREFPS_API UGenreFpsFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("fps"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("crosshair"), TEXT("ammo"), TEXT("hit_marker"), TEXT("health")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
