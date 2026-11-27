#include "__N__GameUserSettings.h"
#include "Internationalization/Internationalization.h"
#include "Engine/Engine.h"
#include "__N__Log.h"

U__N__GameUserSettings* U__N__GameUserSettings::Get()
{
	return GEngine ? Cast<U__N__GameUserSettings>(GEngine->GetGameUserSettings()) : nullptr;
}

void U__N__GameUserSettings::ApplyCulture(const FString& Culture)
{
	const FString Use = IsSupportedCulture(Culture) ? Culture : FString(TEXT("en"));
	PreferredCulture = Use;
	FInternationalization::Get().SetCurrentCulture(Use);
	SaveSettings();
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_CULTURE %s"), *Use);
}
