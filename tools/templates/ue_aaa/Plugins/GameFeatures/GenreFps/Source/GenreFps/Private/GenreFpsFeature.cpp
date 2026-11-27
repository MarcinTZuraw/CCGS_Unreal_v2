#include "GenreFpsFeature.h"

#define LOCTEXT_NAMESPACE "GenreFps"

void UGenreFpsFeature::BuildInput()
{
	AddMove();
	AddLook();
	AddButton(TEXT("IA_Jump"), {EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_Crouch"), {EKeys::LeftControl, EKeys::C, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_Sprint"), {EKeys::LeftShift, EKeys::Gamepad_LeftThumbstick});
	AddButton(TEXT("IA_Fire"), {EKeys::LeftMouseButton, EKeys::Gamepad_RightTrigger});
	AddButton(TEXT("IA_Aim"), {EKeys::RightMouseButton, EKeys::Gamepad_LeftTrigger});
	AddButton(TEXT("IA_Reload"), {EKeys::R, EKeys::Gamepad_FaceButton_Left});
	AddButton(TEXT("IA_Interact"), {EKeys::E, EKeys::Gamepad_FaceButton_Top});
}

TMap<FName, FText> UGenreFpsFeature::HudLabels() const
{
	return {{TEXT("ammo"), LOCTEXT("Ammo", "Ammo")}, {TEXT("hit_marker"), LOCTEXT("Hit", "Hit")}, {TEXT("health"), LOCTEXT("Health", "Health")}};
}

#undef LOCTEXT_NAMESPACE
