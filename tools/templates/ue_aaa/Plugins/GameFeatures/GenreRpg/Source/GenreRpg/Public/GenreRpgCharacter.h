#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "GenreRpgCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UGenreRpgStatsComponent;
class UGenreRpgInventoryComponent;
class UGenreRpgQuestComponent;

/** rpg pawn: third-person character, spring-arm camera, stats / inventory / quests, NPC talk, save through the core save subsystem. */
UCLASS()
class GENRERPG_API AGenreRpgCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	AGenreRpgCharacter();
	virtual void BeginPlay() override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	UGenreRpgStatsComponent* GetStats() const { return Stats; }
	UGenreRpgInventoryComponent* GetInventory() const { return Inventory; }
	UGenreRpgQuestComponent* GetQuests() const { return Quests; }
	bool SaveProgress();
	bool LoadProgress();

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;

private:
	void Interact(const FInputActionValue& V);
	void ToggleInventory(const FInputActionValue& V);
	void ToggleQuestLog(const FInputActionValue& V);
	void TogglePause(const FInputActionValue& V);

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Boom;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "Rpg") TObjectPtr<UGenreRpgStatsComponent> Stats;
	UPROPERTY(VisibleAnywhere, Category = "Rpg") TObjectPtr<UGenreRpgInventoryComponent> Inventory;
	UPROPERTY(VisibleAnywhere, Category = "Rpg") TObjectPtr<UGenreRpgQuestComponent> Quests;
	FText Dialogue;
	bool bShowInventory = false;
};
