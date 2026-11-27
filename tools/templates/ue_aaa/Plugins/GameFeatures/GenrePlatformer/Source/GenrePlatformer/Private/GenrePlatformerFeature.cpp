#include "GenrePlatformerFeature.h"

#define LOCTEXT_NAMESPACE "GenrePlatformer"

void UGenrePlatformerFeature::BuildInput()
{
	AddMove();
	AddButton(TEXT("IA_Jump"), {EKeys::SpaceBar, EKeys::Gamepad_FaceButton_Bottom});
	AddButton(TEXT("IA_Dash"), {EKeys::LeftShift, EKeys::Gamepad_FaceButton_Right});
	AddButton(TEXT("IA_Pause"), {EKeys::P, EKeys::Gamepad_Special_Left});
}

TMap<FName, FText> UGenrePlatformerFeature::HudLabels() const
{
	return {{TEXT("collectibles"), LOCTEXT("Coins", "Coins")}, {TEXT("lives"), LOCTEXT("Lives", "Lives")}};
}

#undef LOCTEXT_NAMESPACE
