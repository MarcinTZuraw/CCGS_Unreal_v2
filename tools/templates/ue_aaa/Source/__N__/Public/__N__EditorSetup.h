#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "__N__EditorSetup.generated.h"

class UGameFeatureData;

/** Editor Python helpers for Scripts/ccgs_aaa_setup.py (no-ops outside the editor). */
UCLASS()
class __NU___API U__N__EditorSetup : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Replaces the actions of Data with one GameFeatureAction_AddComponents: ComponentClass on ActorClass (client+server). */
	UFUNCTION(BlueprintCallable, Category = "CCGS|Setup")
	static bool ConfigureGameFeatureData(UGameFeatureData* Data, const FString& ActorClassPath, const FString& ComponentClassPath);

	/** "AddComponents <actor> -> <component>" per entry, for the setup log and checks. */
	UFUNCTION(BlueprintCallable, Category = "CCGS|Setup")
	static TArray<FString> DescribeGameFeatureData(const UGameFeatureData* Data);

	/** Loads the Genre* plugin modules now (editor); returns the plugins whose module is loaded. */
	UFUNCTION(BlueprintCallable, Category = "CCGS|Setup")
	static TArray<FString> LoadGenreModules();
};
