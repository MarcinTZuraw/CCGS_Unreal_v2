#include "__N__HUD.h"
#include "__N__ExperienceDefinition.h"
#include "__N__GameState.h"
#include "__N__GameUserSettings.h"
#include "__N__FxSubsystem.h"
#include "__N__HudInfo.h"
#include "__N__Settings.h"
#include "__N__Log.h"
#include "Engine/Canvas.h"
#include "Internationalization/Culture.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/GameViewportClient.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Internationalization/Internationalization.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SWeakWidget.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Styling/CoreStyle.h"

#define LOCTEXT_NAMESPACE "CcgsMenu"

void A__N__HUD::BeginPlay()
{
	Super::BeginPlay();
	if (A__N__GameState* GS = GetWorld()->GetGameState<A__N__GameState>())
	{
		TWeakObjectPtr<A__N__HUD> Self(this);
		GS->CallOrRegisterOnExperienceReady([Self](const U__N__ExperienceDefinition* Exp)
		{
			if (Self.IsValid())
			{
				Self->OnExperience(Exp);
			}
		});
	}
}

void A__N__HUD::EndPlay(const EEndPlayReason::Type Reason)
{
	RemoveMenu();
	Super::EndPlay(Reason);
}

void A__N__HUD::OnExperience(const U__N__ExperienceDefinition* Experience)
{
	ActiveExperience = Experience;
	if (Experience && Experience->bIsMenu)
	{
		BuildMenu();
	}
}

void A__N__HUD::UiFx(FName Event)
{
	if (U__N__FxSubsystem* Fx = GetGameInstance()->GetSubsystem<U__N__FxSubsystem>())
	{
		Fx->PlayFx(this, Event, NAME_None, FVector::ZeroVector, FRotator::ZeroRotator);
	}
}

void A__N__HUD::BuildMenu()
{
	RemoveMenu();
	if (!GEngine || !GEngine->GameViewport)
	{
		return;
	}
	const FSlateFontInfo TitleFont = FCoreStyle::GetDefaultFontStyle("Bold", 40);
	const FSlateFontInfo ButtonFont = FCoreStyle::GetDefaultFontStyle("Regular", 20);
	TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
	Column->AddSlot().AutoHeight().Padding(0.f, 0.f, 0.f, 24.f)
	[
		SNew(STextBlock).Text(FText::FromString(FApp::GetProjectName())).Font(TitleFont)
	];
	Column->AddSlot().AutoHeight().Padding(0.f, 0.f, 0.f, 12.f)
	[
		SNew(STextBlock).Text(LOCTEXT("ChooseGenre", "Choose a game type")).Font(ButtonFont)
	];
	const TArray<F__N__GenreEntry>& Genres = U__N__Settings::Get()->Genres;
	for (int32 i = 0; i < Genres.Num(); ++i)
	{
		Column->AddSlot().AutoHeight().Padding(0.f, 4.f)
		[
			SNew(SButton)
			.OnClicked(FOnClicked::CreateUObject(this, &ThisClass::OnGenreClicked, i))
			.OnHovered(FSimpleDelegate::CreateUObject(this, &ThisClass::OnButtonHovered))
			[
				SNew(STextBlock).Text(Genres[i].Id == U__N__Settings::Get()->DefaultGenre
					? FText::Format(LOCTEXT("DefaultGenre", "{0} (default)"), Genres[i].DisplayName) : Genres[i].DisplayName).Font(ButtonFont)
			]
		];
	}
	Column->AddSlot().AutoHeight().Padding(0.f, 16.f, 0.f, 4.f)
	[
		SNew(SButton)
		.OnClicked(FOnClicked::CreateUObject(this, &ThisClass::OnLanguageClicked))
		.OnHovered(FSimpleDelegate::CreateUObject(this, &ThisClass::OnButtonHovered))
		[
			SNew(STextBlock).Text(LOCTEXT("Language", "Language: English (switch to Polish)")).Font(ButtonFont)
		]
	];
	Column->AddSlot().AutoHeight().Padding(0.f, 4.f)
	[
		SNew(SButton)
		.OnClicked(FOnClicked::CreateUObject(this, &ThisClass::OnQuitClicked))
		.OnHovered(FSimpleDelegate::CreateUObject(this, &ThisClass::OnButtonHovered))
		[
			SNew(STextBlock).Text(LOCTEXT("Quit", "Quit")).Font(ButtonFont)
		]
	];
	MenuWidget = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
	[
		SNew(SBorder).Padding(32.f)[ Column ]
	];
	MenuHost = SNew(SWeakWidget).PossiblyNullContent(MenuWidget);
	GEngine->GameViewport->AddViewportWidgetContent(MenuHost.ToSharedRef(), 10);
	UE_LOG(LogCcgsGame, Log, TEXT("CCGS_MENU genres=%d culture=%s"), Genres.Num(), *FInternationalization::Get().GetCurrentCulture()->GetName());
}

void A__N__HUD::RemoveMenu()
{
	if (MenuHost.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(MenuHost.ToSharedRef());
	}
	MenuHost.Reset();
	MenuWidget.Reset();
}

FReply A__N__HUD::OnGenreClicked(int32 Index)
{
	const TArray<F__N__GenreEntry>& Genres = U__N__Settings::Get()->Genres;
	if (Genres.IsValidIndex(Index) && Genres[Index].Map.IsValid())
	{
		UiFx(TEXT("ui_confirm"));
		UE_LOG(LogCcgsGame, Log, TEXT("CCGS_MENU open %s"), *Genres[Index].Map.ToString());
		UGameplayStatics::OpenLevel(this, FName(*Genres[Index].Map.GetLongPackageName()));
	}
	return FReply::Handled();
}

FReply A__N__HUD::OnLanguageClicked()
{
	UiFx(TEXT("ui_click"));
	const bool bPolish = FInternationalization::Get().GetCurrentCulture()->GetTwoLetterISOLanguageName() == TEXT("pl");
	if (U__N__GameUserSettings* S = U__N__GameUserSettings::Get())
	{
		S->ApplyCulture(bPolish ? TEXT("en") : TEXT("pl"));
	}
	else
	{
		FInternationalization::Get().SetCurrentCulture(bPolish ? TEXT("en") : TEXT("pl"));
	}
	BuildMenu();
	return FReply::Handled();
}

FReply A__N__HUD::OnQuitClicked()
{
	UiFx(TEXT("ui_click"));
	UKismetSystemLibrary::QuitGame(this, GetOwningPlayerController(), EQuitPreference::Quit, false);
	return FReply::Handled();
}

void A__N__HUD::OnButtonHovered()
{
	UiFx(TEXT("ui_click"));
}

void A__N__HUD::DrawHUD()
{
	Super::DrawHUD();
	const U__N__ExperienceDefinition* Exp = ActiveExperience.Get();
	if (!Exp || Exp->bIsMenu || !Canvas)
	{
		return;
	}
	UFont* Font = GEngine->GetMediumFont();
	float Y = Canvas->ClipY - 72.f;  // genre values: the feature component's HUD widget (top left)
	const F__N__GenreEntry* Genre = U__N__Settings::Get()->FindGenre(Exp->GenreId);
	DrawText(Genre ? Genre->DisplayName.ToString() : Exp->GenreId.ToString(), FLinearColor::White, 24.f, Y, Font);
	Y += 24.f;
	DrawText(LOCTEXT("BackHint", "Esc: main menu").ToString(), FLinearColor(0.7f, 0.7f, 0.7f), 24.f, Y, Font);
}

#undef LOCTEXT_NAMESPACE
