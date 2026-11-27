#pragma once

#include "CoreMinimal.h"
#include "GameFramework/WorldSettings.h"
#include "__N__WorldSettings.generated.h"

class U__N__ExperienceDefinition;

UCLASS()
class __NU___API A__N__WorldSettings : public AWorldSettings
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "CCGS")
	TSoftObjectPtr<U__N__ExperienceDefinition> DefaultExperience;
};
