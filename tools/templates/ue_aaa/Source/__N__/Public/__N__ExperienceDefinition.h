#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "UObject/SoftObjectPath.h"
#include "__N__ExperienceDefinition.generated.h"

/** An experience = one genre setup: which GameFeature plugins to activate and which pawn to spawn.
 *  A map picks its experience in World Settings (A__N__WorldSettings::DefaultExperience);
 *  the URL option ?Experience=/<GenrePlugin>/Experiences/DA_Exp_<id>.DA_Exp_<id> overrides it. */
UCLASS(BlueprintType)
class __NU___API U__N__ExperienceDefinition : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	FName GenreId;

	/** Other active genres of a hybrid (effects: union of event sets, precedence primary then genre order). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	TArray<FName> HybridGenres;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	TArray<FString> GameFeaturesToEnable;

	/** Native or Blueprint pawn class, e.g. /Script/<GenrePlugin>.<PawnClass>. Resolved after the features are active. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	FSoftClassPath PawnClass;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	bool bIsMenu = false;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	bool bShowMouseCursor = false;

	/** Start state of the music controller (music_state_<state>). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	FName MusicState = TEXT("explore");

	/** Ambient / weather beds (loop_bound events) running in this experience. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Experience")
	TArray<FName> AmbientBeds = {TEXT("ambient")};

	TArray<FName> ActiveGenres() const
	{
		TArray<FName> Out;
		if (!GenreId.IsNone()) { Out.Add(GenreId); }
		for (const FName G : HybridGenres) { Out.AddUnique(G); }
		return Out;
	}

	virtual FPrimaryAssetId GetPrimaryAssetId() const override { return FPrimaryAssetId(TEXT("CcgsExperience"), GetFName()); }
};
