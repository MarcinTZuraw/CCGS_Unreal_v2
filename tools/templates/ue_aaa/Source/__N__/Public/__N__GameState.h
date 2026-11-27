#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "__N__GameState.generated.h"

class U__N__ExperienceDefinition;

DECLARE_MULTICAST_DELEGATE_OneParam(F__N__OnExperienceReady, const U__N__ExperienceDefinition*);

UCLASS()
class __NU___API A__N__GameState : public AGameStateBase
{
	GENERATED_BODY()

public:
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	void SetExperience(const U__N__ExperienceDefinition* InExperience);
	const U__N__ExperienceDefinition* GetExperience() const { return Experience; }

	/** Calls Callback now when the experience is known, otherwise once it arrives. */
	void CallOrRegisterOnExperienceReady(TFunction<void(const U__N__ExperienceDefinition*)> Callback);

	UPROPERTY(Replicated, BlueprintReadOnly, Category = "CCGS")
	float MatchSeconds = 0.f;

	virtual void Tick(float DeltaSeconds) override;
	A__N__GameState();

private:
	UFUNCTION()
	void OnRep_Experience();

	UPROPERTY(ReplicatedUsing = OnRep_Experience)
	TObjectPtr<const U__N__ExperienceDefinition> Experience;

	F__N__OnExperienceReady OnExperienceReady;
};
