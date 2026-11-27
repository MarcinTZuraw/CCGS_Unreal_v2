#include "GenreSurvivalHorrorFeature.h"

#define LOCTEXT_NAMESPACE "GenreSurvivalHorror"

void UGenreSurvivalHorrorFeature::BuildInput()
{
	AddMove();
	AddLook();
	AddButton(TEXT("IA_Interact"), {EKeys::E, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_Flashlight"), {EKeys::F, EKeys::Gamepad_FaceButton_Top});
	AddButton(TEXT("IA_Inventory"), {EKeys::Tab, EKeys::Gamepad_Special_Left});
	AddButton(TEXT("IA_Crouch"), {EKeys::LeftControl, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_Run"), {EKeys::LeftShift, EKeys::Gamepad_LeftThumbstick});
}

TMap<FName, FText> UGenreSurvivalHorrorFeature::HudLabels() const
{
	return {{TEXT("health_state"), LOCTEXT("State", "Condition")}, {TEXT("battery"), LOCTEXT("Battery", "Battery")}, {TEXT("inventory"), LOCTEXT("Inventory", "Items")}};
}

#undef LOCTEXT_NAMESPACE
