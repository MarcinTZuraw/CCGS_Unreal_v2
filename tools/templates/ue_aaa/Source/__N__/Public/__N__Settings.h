#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "__N__FxTypes.h"
#include "__N__Settings.generated.h"

/** One playable genre. Id = catalogue id (.claude/docs/genres/genres.json of the CCGS kit); Plugin = its
 *  Game Feature plugin (Genre*); Map = the plugin's test map; Experience = the plugin's experience asset.
 *  The core module knows genres only through these config rows. */
USTRUCT(BlueprintType)
struct __NU___API F__N__GenreEntry
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Genre") FName Id;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Genre") FText DisplayName;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Genre") FString Plugin;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Genre") FSoftObjectPath Map;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Genre") FSoftObjectPath Experience;
};

/** Project Settings > Game > CCGS Game (Config/DefaultGame.ini). */
UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "CCGS Game"))
class __NU___API U__N__Settings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	virtual FName GetCategoryName() const override { return TEXT("Game"); }
	static const U__N__Settings* Get() { return GetDefault<U__N__Settings>(); }

	/** THE default genre (one config value). Its plugin is Active at start; ue_run build and 01_kompiluj_build.bat
	 *  align every Genre* .uplugin BuiltInInitialFeatureState with it (Scripts/ccgs_genre.py sync). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	FName DefaultGenre;

	/** Total genre order of the effects spec (genre_order): precedence after the primary genre. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	TArray<FName> GenreOrder;

	/** Modifier order of the effects spec (modifier_order): precedence after the genres; modifiers never define variants. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	TArray<FName> ModifierOrder;

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	TArray<F__N__GenreEntry> Genres;

	/** Modifier plugins of the catalogue (Mod<Id>: open world, online multiplayer, co-op, ...), combinable with every genre. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	TArray<F__N__GenreEntry> Modifiers;

	/** Modifier ids activated next to the genre of every experience (Scripts/ccgs_genre.py mod add|remove <id>). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	TArray<FName> ActiveModifiers;

	/** Other genres of the chosen preset (presets_rule): active next to the main genre in every experience. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	TArray<FName> OtherGenres;

	/** Plugin names of the active modifiers (unknown ids are skipped). */
	TArray<FString> ActiveModifierPlugins() const
	{
		TArray<FString> Out;
		for (const F__N__GenreEntry& M : Modifiers)
		{
			if (ActiveModifiers.Contains(M.Id))
			{
				Out.Add(M.Plugin);
			}
		}
		return Out;
	}

	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "Genres")
	FSoftObjectPath MainMenuMap;

	/** DT_FxEvents (F__N__FxEventDef) and DT_FxSlots (F__N__FxSlot), built from effects-events.yaml. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") FSoftObjectPath FxEvents;
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") FSoftObjectPath FxSlots;
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") TArray<FName> Surfaces;
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") TArray<F__N__FxDuck> Ducking;
	/** Folder of SCON_<cc>, ATT_<att>, SCL_<bus> and SMIX_Ducking. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") FString MixFolder = TEXT("/Game/FX/Mix");
	/** state_change quantum (bar or 1 s). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") float MusicQuantumSeconds = 1.f;
	/** Global caps of the spec: 64 voices (AudioMaxChannels) and 24 simultaneous impact bursts. */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") int32 MaxImpactBursts = 24;
	/** Licence tags allowed in a Shipping package (licencja_nieznana never). */
	UPROPERTY(Config, EditAnywhere, BlueprintReadOnly, Category = "FX") TArray<FName> ShippingLicences;

	const F__N__GenreEntry* FindGenre(FName Id) const;
	/** Precedence: primary (DefaultGenre when active, else the first active in GenreOrder), then GenreOrder. */
	static TArray<FName> Precedence(const TArray<FName>& Active, FName Primary, const TArray<FName>& Order);
};
