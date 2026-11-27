#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "GenreTppActionCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UGenreTppActionComboComponent;

/** tpp_action pawn: orient rotation to movement, spring-arm camera with a collision probe, lock-on keeps the target framed. */
UCLASS()
class GENRETPPACTION_API AGenreTppActionCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	AGenreTppActionCharacter();
	virtual void Tick(float DeltaSeconds) override;
	virtual float TakeDamage(float Damage, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	UPROPERTY(EditAnywhere, Category = "LockOn") float LockOnRange = 1500.f;
	UGenreTppActionComboComponent* GetCombo() const { return Combo; }
	AActor* GetLockTarget() const { return LockTarget.Get(); }

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;

private:
	void Light(const FInputActionValue& V) { Attack(false); }
	void Heavy(const FInputActionValue& V) { Attack(true); }
	void Attack(bool bHeavy);
	void Dodge(const FInputActionValue& V);
	void BlockOn(const FInputActionValue& V) { bBlocking = true; }
	void BlockOff(const FInputActionValue& V) { bBlocking = false; }
	void ToggleLockOn(const FInputActionValue& V);

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Boom;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "Combat") TObjectPtr<UGenreTppActionComboComponent> Combo;
	TWeakObjectPtr<AActor> LockTarget;
	bool bBlocking = false;
};
