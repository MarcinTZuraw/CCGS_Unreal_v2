#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "__N__SaveGame.generated.h"

/** Named blob of SaveGame-flagged properties (U__N__SaveSubsystem). */
USTRUCT()
struct __NU___API F__N__SaveBlob
{
	GENERATED_BODY()

	UPROPERTY(SaveGame)
	TArray<uint8> Bytes;
};

UCLASS()
class __NU___API U__N__SaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	static constexpr const TCHAR* SlotName = TEXT("ccgs_slot0");

	UPROPERTY(SaveGame)
	FName LastGenre;

	UPROPERTY(SaveGame)
	int32 Sessions = 0;

	UPROPERTY(SaveGame)
	TMap<FName, int32> GenreBestScore;

	UPROPERTY(SaveGame)
	TMap<FName, F__N__SaveBlob> Blobs;

	/** Keeps the best score per genre; returns true when Score is a new best. */
	bool RecordScore(FName Genre, int32 Score);

	static U__N__SaveGame* LoadOrCreate();
	bool SaveNow();
};
