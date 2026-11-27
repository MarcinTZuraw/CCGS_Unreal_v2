#include "GenreStrategyFeature.h"
#include "__N__Input.h"
#include "InputAction.h"

#define LOCTEXT_NAMESPACE "GenreStrategy"

void UGenreStrategyFeature::BuildInput()
{
	AddMove(TEXT("IA_CameraPan"));
	UInputAction* Zoom = AddAction(TEXT("IA_CameraZoom"), EInputActionValueType::Axis1D);
	F__N__Input::Key(Context, Zoom, EKeys::MouseWheelAxis);
	F__N__Input::Key(Context, Zoom, EKeys::Gamepad_RightTriggerAxis);
	F__N__Input::Key(Context, Zoom, EKeys::Gamepad_LeftTriggerAxis, true);
	UInputAction* Rotate = AddAction(TEXT("IA_CameraRotate"), EInputActionValueType::Axis1D);
	F__N__Input::Key(Context, Rotate, EKeys::E);
	F__N__Input::Key(Context, Rotate, EKeys::Q, true);
	F__N__Input::Key(Context, Rotate, EKeys::Gamepad_RightX);
	AddButton(TEXT("IA_Select"), {EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_SelectBox"), {EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Left});
	AddButton(TEXT("IA_Command"), {EKeys::RightMouseButton, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_Cancel"), {EKeys::BackSpace, EKeys::Gamepad_FaceButton_Top});
}

TMap<FName, FText> UGenreStrategyFeature::HudLabels() const
{
	return {{TEXT("resources"), LOCTEXT("Resources", "Resources")}, {TEXT("selected"), LOCTEXT("Selected", "Selected")}, {TEXT("minimap"), LOCTEXT("Minimap", "Minimap")}};
}

#undef LOCTEXT_NAMESPACE
