#include "GenreRpgFeature.h"

#define LOCTEXT_NAMESPACE "GenreRpg"

void UGenreRpgFeature::BuildInput()
{
	AddMove();
	AddLook();
	AddButton(TEXT("IA_Interact"), {EKeys::E, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_Inventory"), {EKeys::I, EKeys::Gamepad_FaceButton_Top});
	AddButton(TEXT("IA_QuestLog"), {EKeys::J, EKeys::Gamepad_DPad_Up});
	AddButton(TEXT("IA_Pause"), {EKeys::P, EKeys::Gamepad_Special_Left});
}

TMap<FName, FText> UGenreRpgFeature::HudLabels() const
{
	return {{TEXT("health"), LOCTEXT("Health", "Health")}, {TEXT("xp"), LOCTEXT("Xp", "XP")}, {TEXT("quest"), LOCTEXT("Quest", "Quest")}};
}

#undef LOCTEXT_NAMESPACE
