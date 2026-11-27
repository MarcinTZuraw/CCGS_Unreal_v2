#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "AbilitySystemInterface.h"
#include "__N__PlayerState.generated.h"

class UAbilitySystemComponent;
class U__N__AttributeSet;

/** Owns the ability system so it survives pawn respawns. */
UCLASS()
class __NU___API A__N__PlayerState : public APlayerState, public IAbilitySystemInterface
{
	GENERATED_BODY()

public:
	A__N__PlayerState();

	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override { return AbilitySystem; }
	U__N__AttributeSet* GetAttributes() const { return Attributes; }

	UPROPERTY(Replicated, BlueprintReadOnly, Category = "CCGS")
	int32 GenreScore = 0;

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
	UPROPERTY(VisibleAnywhere, Category = "CCGS")
	TObjectPtr<UAbilitySystemComponent> AbilitySystem;

	UPROPERTY()
	TObjectPtr<U__N__AttributeSet> Attributes;
};
