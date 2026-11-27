#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "GameFramework/Actor.h"
#include "GenreSurvivalHorrorCharacter.generated.h"

class UCameraComponent;
class USpringArmComponent;
class USpotLightComponent;
class UBoxComponent;
class UGenreSurvivalHorrorInventory;
class UGenreSurvivalHorrorFlashlight;

/** survival_horror pawn: first person or over the shoulder (settings), low camera sway, flashlight with battery,
 *  slot inventory with crafting, GAS stamina for running, noise reported to AI hearing. */
UCLASS()
class GENRESURVIVALHORROR_API AGenreSurvivalHorrorCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	AGenreSurvivalHorrorCharacter();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	/** Health state text bands of the genre (fine / caution / danger). */
	static FText HealthState(float Health, float MaxHealth);
	/** Loudness of the player's own noise: crouch 0.1, walk 0.4, run 1. */
	static float NoiseLoudness(bool bCrouched, bool bRunning);

	bool SaveAtRoom();
	bool LoadFromRoom();

	UGenreSurvivalHorrorInventory* GetInventory() const { return Inventory; }
	UGenreSurvivalHorrorFlashlight* GetFlashlight() const { return Flashlight; }

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;

private:
	void Interact(const FInputActionValue& V);
	void ToggleFlashlight(const FInputActionValue& V);
	void ToggleInventory(const FInputActionValue& V);
	void ToggleCrouch(const FInputActionValue& V);
	void RunStart(const FInputActionValue& V);
	void RunStop(const FInputActionValue& V);
	void SetStamina(float Value);
	float GetStamina() const;

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Boom;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<USpotLightComponent> Light;
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UGenreSurvivalHorrorInventory> Inventory;
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UGenreSurvivalHorrorFlashlight> Flashlight;
	bool bRunning = false;
	bool bInventoryOpen = false;
	float SwayTime = 0.f;
	float NoiseAccumulator = 0.f;
	int32 HeartbeatLoop = 0;
};

/** Save room: overlapping it and pressing Interact saves inventory, flashlight and transform. */
UCLASS()
class GENRESURVIVALHORROR_API AGenreSurvivalHorrorSaveRoom : public AActor
{
	GENERATED_BODY()
public:
	AGenreSurvivalHorrorSaveRoom();
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UBoxComponent> Room;
};

/** Door: Interact opens it (door_creak). */
UCLASS()
class GENRESURVIVALHORROR_API AGenreSurvivalHorrorDoor : public AActor
{
	GENERATED_BODY()
public:
	AGenreSurvivalHorrorDoor();
	void Open();
	bool bOpen = false;
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UStaticMeshComponent> Panel;
};
