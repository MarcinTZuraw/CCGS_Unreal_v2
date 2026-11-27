#include "__N__PlayerController.h"
#include "__N__ExperienceDefinition.h"
#include "__N__FxSubsystem.h"
#include "__N__Input.h"
#include "__N__Settings.h"
#include "__N__Log.h"
#include "EnhancedInputComponent.h"
#include "InputMappingContext.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/GameInstance.h"
#include "Components/GameFrameworkComponentManager.h"

void A__N__PlayerController::PreInitializeComponents()
{
	Super::PreInitializeComponents();
	UGameFrameworkComponentManager::AddGameFrameworkComponentReceiver(this);
}

void A__N__PlayerController::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameFrameworkComponentManager::RemoveGameFrameworkComponentReceiver(this);
	Super::EndPlay(Reason);
}

void A__N__PlayerController::ClientApplyExperience_Implementation(const U__N__ExperienceDefinition* Experience)
{
	if (!Experience)
	{
		return;
	}
	bInMenu = Experience->bIsMenu;
	SetShowMouseCursor(Experience->bShowMouseCursor || Experience->bIsMenu);
	if (Experience->bIsMenu)
	{
		SetInputMode(FInputModeUIOnly());
	}
	else if (Experience->bShowMouseCursor)
	{
		FInputModeGameAndUI Mode;
		Mode.SetHideCursorDuringCapture(false);
		SetInputMode(Mode);
	}
	else
	{
		SetInputMode(FInputModeGameOnly());
	}
}

void A__N__PlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	CommonContext = NewObject<UInputMappingContext>(this, TEXT("IMC_Common"));
	BackAction = F__N__Input::Action(this, TEXT("IA_Back"), EInputActionValueType::Boolean);
	F__N__Input::Key(CommonContext, BackAction, EKeys::Escape);
	F__N__Input::Key(CommonContext, BackAction, EKeys::Gamepad_Special_Right);
	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(InputComponent))
	{
		EIC->BindAction(BackAction, ETriggerEvent::Started, this, &ThisClass::OnBack);
	}
	F__N__Input::AddContext(this, CommonContext, 100);
}

void A__N__PlayerController::OnBack(const FInputActionValue& Value)
{
	if (!bInMenu)
	{
		ReturnToMainMenu();
	}
}

void A__N__PlayerController::ReturnToMainMenu()
{
	if (U__N__FxSubsystem* Fx = GetGameInstance()->GetSubsystem<U__N__FxSubsystem>())
	{
		Fx->PlayFx(this, TEXT("ui_click"), NAME_None, FVector::ZeroVector, FRotator::ZeroRotator);
	}
	const FSoftObjectPath& Menu = U__N__Settings::Get()->MainMenuMap;
	if (Menu.IsValid())
	{
		UGameplayStatics::OpenLevel(this, FName(*Menu.GetLongPackageName()));
	}
}
