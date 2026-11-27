#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "__N__GameInstance.generated.h"

class U__N__SaveGame;

UCLASS()
class __NU___API U__N__GameInstance : public UGameInstance
{
	GENERATED_BODY()

public:
	virtual void Init() override;

	UFUNCTION(BlueprintCallable, Category = "CCGS")
	U__N__SaveGame* GetSave();

private:
	UPROPERTY()
	TObjectPtr<U__N__SaveGame> Save;
};
