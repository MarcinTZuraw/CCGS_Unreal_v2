#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "__N__SelfTestPawn.generated.h"

UINTERFACE(MinimalAPI, meta = (CannotImplementInterfaceInBlueprint))
class U__N__SelfTestPawn : public UInterface
{
	GENERATED_BODY()
};

/** Pawn behaviour check for -CcgsSelfTest (packaged build): the game mode calls BeginSelfTest, waits
 *  SelfTestSeconds() and then EndSelfTest; a false result fails CCGS_SELFTEST (e.g. a vehicle that does not move). */
class __NU___API I__N__SelfTestPawn
{
	GENERATED_BODY()

public:
	virtual void BeginSelfTest() = 0;
	virtual bool EndSelfTest(FString& OutDetail) = 0;
	virtual float SelfTestSeconds() const { return 3.f; }
};
