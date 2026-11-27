#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "__N__HudInfo.generated.h"

UINTERFACE(MinimalAPI, meta = (CannotImplementInterfaceInBlueprint))
class U__N__HudInfo : public UInterface
{
	GENERATED_BODY()
};

/** Live HUD values of a pawn or component (ammo, stamina, lap, battery...), keyed by the names the genre's
 *  HUD component lists. Read by the HUD widget every frame and by the genre automation tests. */
class __NU___API I__N__HudInfo
{
	GENERATED_BODY()

public:
	virtual void GetHudValues(TMap<FName, FText>& Out) const = 0;
};
