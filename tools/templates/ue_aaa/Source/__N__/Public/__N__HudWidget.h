#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "__N__HudWidget.generated.h"

class UVerticalBox;
class UTextBlock;

/** HUD stub widget (UMG, built in code, no asset): one line per listed value. Created by the genre's
 *  feature component, which the genre's GameFeatureData adds to the player controller. */
UCLASS(NotBlueprintable)
class __NU___API U__N__HudWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual bool Initialize() override;

	void SetKeys(const TArray<FName>& Keys, const TMap<FName, FText>& Labels);
	void SetValues(const TMap<FName, FText>& Values);
	/** Text shown for Key (tests read this). */
	FText GetValue(FName Key) const;

	/** Tests: builds a widget, shows Values, returns the Keys whose line stays empty. */
	static TArray<FName> MissingValues(const TArray<FName>& Keys, const TMap<FName, FText>& Values);

private:
	UPROPERTY() TObjectPtr<UVerticalBox> Box;
	UPROPERTY() TMap<FName, TObjectPtr<UTextBlock>> Lines;
	TMap<FName, FText> LabelOf;
	TMap<FName, FText> Shown;
};
