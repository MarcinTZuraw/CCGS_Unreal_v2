#pragma once

#include "CoreMinimal.h"
#include "__N__GenreFeatureComponent.h"
#include "Engine/DeveloperSettings.h"
#include "GenrePlatformerFeature.generated.h"

/** Project Settings > Game > Genre Platformer: 2.5D side mode (config). */
UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "Genre Platformer"))
class GENREPLATFORMER_API UGenrePlatformerSettings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	/** true: 2.5D side view, movement constrained to the X-Z plane. false: 3D follow camera. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Camera") bool bSideView = true;
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Camera") FVector2D DeadZone = FVector2D(150.f, 100.f);
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Rules") int32 StartLives = 3;
};

UCLASS()
class GENREPLATFORMER_API UGenrePlatformerFeature : public U__N__GenreFeatureComponent
{
	GENERATED_BODY()

public:
	virtual FName GetGenreId() const override { return TEXT("platformer"); }
	virtual TArray<FName> HudKeys() const override { return {TEXT("collectibles"), TEXT("lives")}; }
	virtual TMap<FName, FText> HudLabels() const override;

protected:
	virtual void BuildInput() override;
};
