#include "GenreActionAdventureFeature.h"

#define LOCTEXT_NAMESPACE "GenreActionAdventure"

UE_DEFINE_GAMEPLAY_TAG_COMMENT(TAG_GenreActionAdventure_Ability_Gate, "Ability.ActionAdventure.Gate", "Granted by a shrine; opens gates that require it.");

void UGenreActionAdventureFeature::BuildInput()
{
	AddMove();
	AddLook();
	AddButton(TEXT("IA_Jump"), {EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_Interact"), {EKeys::E, EKeys::Gamepad_FaceButton_Left});
	AddButton(TEXT("IA_Attack"), {EKeys::LeftMouseButton, EKeys::Gamepad_RightTrigger});
	AddButton(TEXT("IA_Traverse"), {EKeys::LeftShift, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_UseAbility"), {EKeys::Q, EKeys::Gamepad_LeftShoulder});
}

TMap<FName, FText> UGenreActionAdventureFeature::HudLabels() const
{
	return {{TEXT("health"), LOCTEXT("Health", "Health")}, {TEXT("prompt"), LOCTEXT("Prompt", "Action")}};
}

#undef LOCTEXT_NAMESPACE
