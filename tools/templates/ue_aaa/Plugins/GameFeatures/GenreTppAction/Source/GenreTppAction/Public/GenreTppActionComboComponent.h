#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "__N__HudInfo.h"
#include "GenreTppActionComboComponent.generated.h"

/** Melee combo (input window, overlap hit detection, stamina cost) and dodge with an invulnerability window. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRETPPACTION_API UGenreTppActionComboComponent : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	UGenreTppActionComboComponent();
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	UPROPERTY(EditAnywhere, Category = "Combo") TArray<float> StepDamage = {10.f, 15.f, 25.f};
	UPROPERTY(EditAnywhere, Category = "Combo") float ComboWindow = 0.8f;
	UPROPERTY(EditAnywhere, Category = "Combo") float LightCost = 15.f;
	UPROPERTY(EditAnywhere, Category = "Combo") float HeavyCost = 30.f;
	UPROPERTY(EditAnywhere, Category = "Combo") float Reach = 160.f;
	UPROPERTY(EditAnywhere, Category = "Combo") float Radius = 70.f;
	UPROPERTY(EditAnywhere, Category = "Dodge") float DodgeCost = 20.f;
	UPROPERTY(EditAnywhere, Category = "Dodge") float InvulnerableSeconds = 0.4f;
	UPROPERTY(EditAnywhere, Category = "Stamina") float MaxStamina = 100.f;
	UPROPERTY(EditAnywhere, Category = "Stamina") float StaminaRegen = 20.f;

	/** Performs the next combo step at time Now. Returns the step index (0..N-1) or -1 (no stamina). */
	int32 TryAttack(bool bHeavy, double Now);
	/** Damage of a step (heavy x1.6). */
	float DamageFor(int32 Step, bool bHeavy) const;
	/** Sphere overlap in front of the owner: damages every other actor that can be damaged. Returns hits. */
	int32 StrikeTargets(int32 Step, bool bHeavy);
	bool TryDodge(double Now);
	bool IsInvulnerable(double Now) const { return Now < InvulnerableUntil; }
	float GetStamina() const { return Stamina; }
	int32 GetStep() const { return Step; }

private:
	void Fx(FName Event, const FVector& Where, FName Surface = NAME_None) const;
	float Stamina = 100.f;
	int32 Step = -1;
	double LastAttack = -100.0;
	double InvulnerableUntil = -1.0;
};
