#include "GenreTppActionFeature.h"

#define LOCTEXT_NAMESPACE "GenreTppAction"

void UGenreTppActionFeature::BuildInput()
{
	AddMove();
	AddLook();
	AddButton(TEXT("IA_Jump"), {EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_Dodge"), {EKeys::LeftAlt, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_LightAttack"), {EKeys::LeftMouseButton, EKeys::Gamepad_RightShoulder});
	AddButton(TEXT("IA_HeavyAttack"), {EKeys::RightMouseButton, EKeys::Gamepad_RightTrigger});
	AddButton(TEXT("IA_Block"), {EKeys::LeftShift, EKeys::Gamepad_LeftTrigger});
	AddButton(TEXT("IA_LockOn"), {EKeys::MiddleMouseButton, EKeys::Tab, EKeys::Gamepad_RightThumbstick});
}

TMap<FName, FText> UGenreTppActionFeature::HudLabels() const
{
	return {{TEXT("health"), LOCTEXT("Health", "Health")}, {TEXT("stamina"), LOCTEXT("Stamina", "Stamina")}, {TEXT("lock_on"), LOCTEXT("LockOn", "Target")}};
}

#undef LOCTEXT_NAMESPACE
