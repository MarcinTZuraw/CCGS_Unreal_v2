#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "__N__SaveSubsystem.generated.h"

class U__N__SaveGame;

/** Core save subsystem: genre systems store their SaveGame-flagged properties as named blobs in one slot.
 *  WriteObject / ReadObject also work without a game instance (automation tests). */
UCLASS()
class __NU___API U__N__SaveSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** Serialises the UPROPERTY(SaveGame) fields of Object. */
	static void WriteObject(UObject* Object, TArray<uint8>& OutBytes);
	static void ReadObject(UObject* Object, const TArray<uint8>& Bytes);

	/** Stores Object under Key in Save and writes the slot. */
	static bool SaveObject(U__N__SaveGame* Save, FName Key, UObject* Object, const FString& Slot);
	/** Loads the slot and restores Object from Key. False when the slot or the key is missing. */
	static bool LoadObject(FName Key, UObject* Object, const FString& Slot);

	UFUNCTION(BlueprintCallable, Category = "CCGS|Save")
	bool Save(FName Key, UObject* Object);
	UFUNCTION(BlueprintCallable, Category = "CCGS|Save")
	bool Load(FName Key, UObject* Object);
};
