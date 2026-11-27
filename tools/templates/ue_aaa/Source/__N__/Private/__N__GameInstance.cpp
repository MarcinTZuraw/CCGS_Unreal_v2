#include "__N__GameInstance.h"
#include "__N__GameUserSettings.h"
#include "__N__SaveGame.h"
#include "__N__Log.h"

void U__N__GameInstance::Init()
{
	Super::Init();
	if (U__N__GameUserSettings* Settings = U__N__GameUserSettings::Get())
	{
		FString Culture = Settings->PreferredCulture;
		FParse::Value(FCommandLine::Get(), TEXT("CcgsCulture="), Culture);
		Settings->ApplyCulture(Culture);
	}
	if (U__N__SaveGame* S = GetSave())
	{
		S->Sessions++;
		S->SaveNow();
	}
}

U__N__SaveGame* U__N__GameInstance::GetSave()
{
	if (!Save)
	{
		Save = U__N__SaveGame::LoadOrCreate();
	}
	return Save;
}
