#pragma once

#include "CoreMinimal.h"
#include "InputActionValue.h"
#include "InputCoreTypes.h"

class UInputAction;
class UInputMappingContext;
class APlayerController;

/** Enhanced Input built in code: genre plugins own their bindings without .uasset input assets. */
struct __NU___API F__N__Input
{
	static UInputAction* Action(UObject* Outer, FName Name, EInputActionValueType Type);
	static void Key(UInputMappingContext* Context, const UInputAction* Action, const FKey& Key, bool bNegate = false, bool bSwizzleYX = false);
	/** W/S = +Y/-Y, D/A = +X/-X on an Axis2D action. */
	static void WASD(UInputMappingContext* Context, const UInputAction* Move);
	static void AddContext(APlayerController* Controller, UInputMappingContext* Context, int32 Priority);
};
