#include "GenreRacingFeature.h"
#include "__N__Input.h"
#include "InputAction.h"

#define LOCTEXT_NAMESPACE "GenreRacing"

void UGenreRacingFeature::BuildInput()
{
	UInputAction* Throttle = AddAction(TEXT("IA_Throttle"), EInputActionValueType::Axis1D);
	F__N__Input::Key(Context, Throttle, EKeys::W);
	F__N__Input::Key(Context, Throttle, EKeys::Up);
	F__N__Input::Key(Context, Throttle, EKeys::Gamepad_RightTriggerAxis);
	UInputAction* Brake = AddAction(TEXT("IA_Brake"), EInputActionValueType::Axis1D);
	F__N__Input::Key(Context, Brake, EKeys::S);
	F__N__Input::Key(Context, Brake, EKeys::Down);
	F__N__Input::Key(Context, Brake, EKeys::Gamepad_LeftTriggerAxis);
	UInputAction* Steer = AddAction(TEXT("IA_Steer"), EInputActionValueType::Axis1D);
	F__N__Input::Key(Context, Steer, EKeys::D);
	F__N__Input::Key(Context, Steer, EKeys::A, true);
	F__N__Input::Key(Context, Steer, EKeys::Gamepad_LeftX);
	AddButton(TEXT("IA_Handbrake"), {EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_ResetVehicle"), {EKeys::R, EKeys::Gamepad_FaceButton_Top});
	AddButton(TEXT("IA_CameraToggle"), {EKeys::C, EKeys::Gamepad_RightThumbstick});
}

TMap<FName, FText> UGenreRacingFeature::HudLabels() const
{
	return {{TEXT("speed"), LOCTEXT("Speed", "km/h")}, {TEXT("lap"), LOCTEXT("Lap", "Lap")}, {TEXT("lap_time"), LOCTEXT("LapTime", "Time")}, {TEXT("race"), LOCTEXT("Race", "Race")}};
}

#undef LOCTEXT_NAMESPACE
