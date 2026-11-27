#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "Input/Reply.h"
#include "__N__HUD.generated.h"

class SWidget;
class U__N__ExperienceDefinition;

/** UI root. Menu experience: Slate main menu (genres from CCGS Game settings, language pl/en, quit).
 *  Genre maps: in-game HUD lines (genre, health, the pawn's own line). */
UCLASS()
class __NU___API A__N__HUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void DrawHUD() override;

private:
	void OnExperience(const U__N__ExperienceDefinition* Experience);
	void BuildMenu();
	void RemoveMenu();
	FReply OnGenreClicked(int32 Index);
	FReply OnLanguageClicked();
	FReply OnQuitClicked();
	void OnButtonHovered();
	void UiFx(FName Event);

	TSharedPtr<SWidget> MenuWidget;
	TSharedPtr<SWidget> MenuHost;
	TWeakObjectPtr<const U__N__ExperienceDefinition> ActiveExperience;
};
