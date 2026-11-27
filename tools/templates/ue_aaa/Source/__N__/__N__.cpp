#include "__N__Log.h"
#include "Runtime/Launch/Resources/Version.h"
#include "__N__Settings.h"
#include "Modules/ModuleManager.h"
#include "Misc/CoreDelegates.h"
#include "Containers/Ticker.h"
#include "GameFeaturesSubsystem.h"
#include "GameFeaturePluginOperationResult.h"

DEFINE_LOG_CATEGORY(LogCcgsGame);

/** In the editor every Genre* plugin is loaded (not activated), so its classes, maps and Genre.<id>.* tests
 *  exist whichever genre is the default; in a game only the default genre starts Active. */
class F__N__Module : public FDefaultGameModuleImpl
{
public:
	virtual void StartupModule() override
	{
#if WITH_EDITOR
		if (GIsEditor)
		{
#if ENGINE_MAJOR_VERSION > 5 || (ENGINE_MAJOR_VERSION == 5 && ENGINE_MINOR_VERSION >= 8)
			FCoreDelegates::GetOnPostEngineInit().AddLambda([this]()
#else
			FCoreDelegates::OnPostEngineInit.AddLambda([this]()
#endif
			{
				Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateRaw(this, &F__N__Module::LoadGenresTick), 0.1f);
			});
		}
#endif
	}

	virtual void ShutdownModule() override
	{
		if (Ticker.IsValid())
		{
			FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
		}
	}

private:
	bool LoadGenresTick(float)
	{
		if (!UObjectInitialized() || !GEngine)
		{
			return true;
		}
		UGameFeaturesSubsystem& GF = UGameFeaturesSubsystem::Get();
		int32 Missing = 0;
		TArray<F__N__GenreEntry> Entries = U__N__Settings::Get()->Genres;
		Entries.Append(U__N__Settings::Get()->Modifiers);
		for (const F__N__GenreEntry& G : Entries)
		{
			if (Requested.Contains(G.Plugin))
			{
				continue;
			}
			FString Url;
			if (!GF.GetPluginURLByName(FStringView(G.Plugin), Url))
			{
				++Missing;
				continue;
			}
			Requested.Add(G.Plugin);
			const FString Plugin = G.Plugin;
			GF.LoadGameFeaturePlugin(Url, FGameFeaturePluginLoadComplete::CreateLambda([Plugin](const UE::GameFeatures::FResult& R)
			{
				UE_LOG(LogCcgsGame, Log, TEXT("CCGS_EDITOR_GENRE_LOADED %s %s"), *Plugin, R.HasError() ? *UE::GameFeatures::ToString(R) : TEXT("ok"));
			}));
		}
		if (Missing > 0 && ++Attempts < 300)
		{
			return true;  // built-in plugins not registered yet
		}
		Ticker.Reset();
		return false;
	}

	FTSTicker::FDelegateHandle Ticker;
	TSet<FString> Requested;
	int32 Attempts = 0;
};

IMPLEMENT_PRIMARY_GAME_MODULE(F__N__Module, __N__, "__N__");
