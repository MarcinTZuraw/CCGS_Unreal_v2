#include "__N__SaveGame.h"
#include "Kismet/GameplayStatics.h"

bool U__N__SaveGame::RecordScore(FName Genre, int32 Score)
{
	int32& Best = GenreBestScore.FindOrAdd(Genre, 0);
	if (Score > Best)
	{
		Best = Score;
		return true;
	}
	return false;
}

U__N__SaveGame* U__N__SaveGame::LoadOrCreate()
{
	if (UGameplayStatics::DoesSaveGameExist(SlotName, 0))
	{
		if (U__N__SaveGame* Loaded = Cast<U__N__SaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, 0)))
		{
			return Loaded;
		}
	}
	return Cast<U__N__SaveGame>(UGameplayStatics::CreateSaveGameObject(U__N__SaveGame::StaticClass()));
}

bool U__N__SaveGame::SaveNow()
{
	return UGameplayStatics::SaveGameToSlot(this, SlotName, 0);
}
