#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameUserSettings.h"
#include "__N__GameUserSettings.generated.h"

/** Player settings (GameUserSettings.ini): language (English), volume, mouse sensitivity, on top of the engine's
 *  resolution / window mode / scalability. */
UCLASS(Config = GameUserSettings, ConfigDoNotCheckDefaults)
class __NU___API U__N__GameUserSettings : public UGameUserSettings
{
	GENERATED_BODY()

public:
	static U__N__GameUserSettings* Get();

	UPROPERTY(Config, BlueprintReadWrite, Category = "Settings")
	FString PreferredCulture = TEXT("en");

	UPROPERTY(Config, BlueprintReadWrite, Category = "Settings")
	float MasterVolume = 1.0f;

	UPROPERTY(Config, BlueprintReadWrite, Category = "Settings")
	float MouseSensitivity = 1.0f;

	/** Sets the culture (English) for the running game and saves it. */
	UFUNCTION(BlueprintCallable, Category = "Settings")
	void ApplyCulture(const FString& Culture);

	static bool IsSupportedCulture(const FString& Culture) { return Culture == TEXT("en"); }
};
