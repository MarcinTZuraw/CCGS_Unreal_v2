#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "__N__EditorSetup.generated.h"

class UGameFeatureData;
class USkeletalMesh;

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

	/** Replaces the collision of Mesh's single-body physics asset with one box (Center and full Size in component
	 *  space, cm). The imported physics asset uses the engine default capsule, which
	 *  for a wide car sticks out below the tyres and keeps Chaos wheels off the road. Returns "" or an error. */
	UFUNCTION(BlueprintCallable, Category = "CCGS|Setup")
	static FString SetBoxCollision(USkeletalMesh* Mesh, FVector Center, FVector Size);
};
