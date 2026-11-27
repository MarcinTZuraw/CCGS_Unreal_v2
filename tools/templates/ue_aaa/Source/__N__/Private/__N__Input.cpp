#include "__N__Input.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/PlayerController.h"

UInputAction* F__N__Input::Action(UObject* Outer, FName Name, EInputActionValueType Type)
{
	UInputAction* A = NewObject<UInputAction>(Outer, Name);
	A->ValueType = Type;
	return A;
}

void F__N__Input::Key(UInputMappingContext* Context, const UInputAction* Action, const FKey& InKey, bool bNegate, bool bSwizzleYX)
{
	FEnhancedActionKeyMapping& M = Context->MapKey(Action, InKey);
	if (bSwizzleYX)
	{
		M.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Context));
	}
	if (bNegate)
	{
		M.Modifiers.Add(NewObject<UInputModifierNegate>(Context));
	}
}

void F__N__Input::WASD(UInputMappingContext* Context, const UInputAction* Move)
{
	Key(Context, Move, EKeys::W, false, true);
	Key(Context, Move, EKeys::S, true, true);
	Key(Context, Move, EKeys::D);
	Key(Context, Move, EKeys::A, true);
	Key(Context, Move, EKeys::Gamepad_Left2D);
}

void F__N__Input::AddContext(APlayerController* Controller, UInputMappingContext* Context, int32 Priority)
{
	if (!Controller || !Context)
	{
		return;
	}
	if (ULocalPlayer* LP = Controller->GetLocalPlayer())
	{
		if (UEnhancedInputLocalPlayerSubsystem* Sub = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
		{
			Sub->AddMappingContext(Context, Priority);
		}
	}
}
