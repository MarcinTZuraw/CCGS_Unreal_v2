#include "__N__EditorSetup.h"
#include "__N__Settings.h"
#include "__N__Log.h"
#include "GameFeatureData.h"
#include "GameFeatureAction_AddComponents.h"
#include "Interfaces/IPluginManager.h"
#include "Modules/ModuleManager.h"

bool U__N__EditorSetup::ConfigureGameFeatureData(UGameFeatureData* Data, const FString& ActorClassPath, const FString& ComponentClassPath)
{
#if WITH_EDITOR
	if (!Data)
	{
		return false;
	}
	UGameFeatureAction_AddComponents* Action = NewObject<UGameFeatureAction_AddComponents>(Data, NAME_None, RF_Transactional);
	FGameFeatureComponentEntry Entry;
	Entry.ActorClass = TSoftClassPtr<AActor>(FSoftObjectPath(ActorClassPath));
	Entry.ComponentClass = TSoftClassPtr<UActorComponent>(FSoftObjectPath(ComponentClassPath));
	Entry.bClientComponent = true;
	Entry.bServerComponent = true;
	Action->ComponentList.Add(Entry);
	Data->GetMutableActionsInEditor().Reset();
	Data->GetMutableActionsInEditor().Add(Action);
	Data->MarkPackageDirty();
	return true;
#else
	return false;
#endif
}

TArray<FString> U__N__EditorSetup::DescribeGameFeatureData(const UGameFeatureData* Data)
{
	TArray<FString> Out;
	if (!Data)
	{
		return Out;
	}
	for (const UGameFeatureAction* A : Data->GetActions())
	{
		if (const UGameFeatureAction_AddComponents* Add = Cast<UGameFeatureAction_AddComponents>(A))
		{
			for (const FGameFeatureComponentEntry& E : Add->ComponentList)
			{
				Out.Add(FString::Printf(TEXT("AddComponents %s -> %s"), *E.ActorClass.ToString(), *E.ComponentClass.ToString()));
			}
		}
		else if (A)
		{
			Out.Add(A->GetClass()->GetName());
		}
	}
	return Out;
}

TArray<FString> U__N__EditorSetup::LoadGenreModules()
{
	TArray<FString> Out;
#if WITH_EDITOR
	for (const F__N__GenreEntry& G : U__N__Settings::Get()->Genres)
	{
		TSharedPtr<IPlugin> P = IPluginManager::Get().FindPlugin(G.Plugin);
		if (P.IsValid() && !P->IsMounted())
		{
			IPluginManager::Get().MountExplicitlyLoadedPlugin(G.Plugin);
		}
		if (FModuleManager::Get().LoadModule(FName(*G.Plugin)))
		{
			Out.Add(G.Plugin);
		}
		else
		{
			UE_LOG(LogCcgsGame, Warning, TEXT("CCGS_SETUP module %s not loaded"), *G.Plugin);
		}
	}
#endif
	return Out;
}
