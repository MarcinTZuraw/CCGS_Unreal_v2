#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "Curves/CurveFloat.h"
#include "GenreFpsCharacter.generated.h"

class UCameraComponent;
class UGenreFpsWeaponComponent;

/** fps pawn: first-person camera at eye height, walk / sprint / crouch / jump, ADS lowers the FOV via a curve. */
UCLASS()
class GENREFPS_API AGenreFpsCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	AGenreFpsCharacter();
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	/** ADS alpha (0 hip .. 1 aimed) -> field of view. */
	UPROPERTY(EditAnywhere, Category = "Camera") FRuntimeFloatCurve AdsFovCurve;
	UPROPERTY(EditAnywhere, Category = "Camera") float AdsSeconds = 0.18f;
	UPROPERTY(EditAnywhere, Category = "Movement") float WalkSpeed = 450.f;
	UPROPERTY(EditAnywhere, Category = "Movement") float SprintSpeed = 750.f;

	UGenreFpsWeaponComponent* GetWeapon() const { return Weapon; }
	float FovForAlpha(float Alpha) const;

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;

private:
	void FirePressed(const FInputActionValue& V);
	void FireReleased(const FInputActionValue& V);
	void AimPressed(const FInputActionValue& V) { bAiming = true; }
	void AimReleased(const FInputActionValue& V) { bAiming = false; }
	void Reload(const FInputActionValue& V);
	void SprintOn(const FInputActionValue& V);
	void SprintOff(const FInputActionValue& V);
	void CrouchToggle(const FInputActionValue& V);
	void Interact(const FInputActionValue& V);

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "Weapon") TObjectPtr<UGenreFpsWeaponComponent> Weapon;
	float AdsAlpha = 0.f;
	bool bAiming = false;
};
