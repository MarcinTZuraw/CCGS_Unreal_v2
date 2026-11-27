#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "InputActionValue.h"
#include "__N__PlayerController.generated.h"

class U__N__ExperienceDefinition;
class UInputAction;
class UInputMappingContext;

UCLASS()
class __NU___API A__N__PlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	/** Receiver for GameFeatureAction_AddComponents (genre feature components). */
	virtual void PreInitializeComponents() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** Server -> owning client: cursor and input mode for the experience (menu = UI only). */
	UFUNCTION(Client, Reliable)
	void ClientApplyExperience(const U__N__ExperienceDefinition* Experience);

	/** Back to the main menu map (Escape in every genre map). */
	UFUNCTION(BlueprintCallable, Category = "CCGS")
	void ReturnToMainMenu();

protected:
	virtual void SetupInputComponent() override;

private:
	void OnBack(const FInputActionValue& Value);

	UPROPERTY() TObjectPtr<UInputMappingContext> CommonContext;
	UPROPERTY() TObjectPtr<UInputAction> BackAction;
	bool bInMenu = false;
};
