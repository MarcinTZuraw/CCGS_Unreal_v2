#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AbilitySystemInterface.h"
#include "InputActionValue.h"
#include "__N__HudInfo.h"
#include "__N__Character.generated.h"

class UEnhancedInputComponent;
class UInputAction;
class UInputMappingContext;
class UPhysicalMaterial;
class U__N__GenreFeatureComponent;

/** Base character for character-driven genres: GAS health from the player state, Enhanced Input built in
 *  code, footstep / jump / land / damage / death FX through the FX subsystem with the floor's surface. */
UCLASS(Abstract)
class __NU___API A__N__Character : public ACharacter, public IAbilitySystemInterface, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	A__N__Character();

	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;
	virtual void PossessedBy(AController* NewController) override;
	virtual void OnRep_PlayerState() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void Landed(const FHitResult& Hit) override;
	virtual void OnJumped_Implementation() override;
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;
	virtual void PreInitializeComponents() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	UFUNCTION(BlueprintCallable, Category = "CCGS")
	float GetHealth() const;

	UFUNCTION(BlueprintCallable, Category = "CCGS")
	void FireFx(FName Event, FVector Location, FName Surface = NAME_None);

	FName GetGenreId() const { return GenreId; }
	U__N__GenreFeatureComponent* GetFeature() const { return Feature; }
	bool IsDead() const { return bDead; }

protected:
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	/** Genre hook: bind handlers to the actions of the genre feature component (Feature->Action(TEXT("IA_..."))). */
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) {}
	/** Binds IA_Move, IA_Look and IA_Jump (when the genre has them) to the default handlers. */
	void BindMoveLookJump(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature);

	virtual void Move(const FInputActionValue& Value);
	virtual void Look(const FInputActionValue& Value);
	virtual void Die();

	/** Line trace from the view point: "fire" at the muzzle, "hit" at the impact with the hit surface, point damage. */
	bool FireHitscan(float Range, float Damage, FHitResult& OutHit);
	/** Sphere sweep in front: "hit" at each impact, damage to every other pawn. Returns the number of hits. */
	int32 MeleeStrike(float Reach, float Radius, float Damage);
	/** Takes the nearest actor tagged Pickup within Radius (destroys it), fires "pickup". */
	bool TakeNearbyPickup(float Radius);

	FName FloorSurface() const;
	void InitAbilityActorInfo();

	UPROPERTY(EditDefaultsOnly, Category = "CCGS")
	FName GenreId;

	/** Distance between footstep events while walking (cm). */
	UPROPERTY(EditDefaultsOnly, Category = "CCGS")
	float StrideLength = 160.f;

	/** Feature component class of the genre (added by its GameFeatureData; created on the pawn as a fallback). */
	UPROPERTY(EditDefaultsOnly, Category = "CCGS")
	TSubclassOf<U__N__GenreFeatureComponent> FeatureClass;

	UPROPERTY() TObjectPtr<U__N__GenreFeatureComponent> Feature;

	float StrideAccumulator = 0.f;
	bool bDead = false;
	FTimerHandle RespawnTimer;
};
