#pragma once

#include "CoreMinimal.h"
#include "AIController.h"
#include "GameFramework/Character.h"
#include "Perception/AIPerceptionTypes.h"
#include "GenreSurvivalHorrorThreat.generated.h"

class UAIPerceptionComponent;
class UAISenseConfig_Sight;
class UAISenseConfig_Hearing;
class UGenreSurvivalHorrorThreatBrain;

/** Perception: sight + hearing feed the threat brain of the pawn; movement follows the brain state. */
UCLASS()
class GENRESURVIVALHORROR_API AGenreSurvivalHorrorThreatController : public AAIController
{
	GENERATED_BODY()

public:
	AGenreSurvivalHorrorThreatController();
	virtual void Tick(float DeltaSeconds) override;

	/** Feeds one perception stimulus (sight or hearing) to the brain of the possessed threat. */
	void HandleStimulus(AActor* Actor, const FAIStimulus& Stimulus);

	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UAISenseConfig_Sight> Sight;
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UAISenseConfig_Hearing> Hearing;

private:
	UFUNCTION() void OnPerceived(AActor* Actor, FAIStimulus Stimulus);
	UGenreSurvivalHorrorThreatBrain* Brain() const;
};

UCLASS()
class GENRESURVIVALHORROR_API AGenreSurvivalHorrorThreat : public ACharacter
{
	GENERATED_BODY()

public:
	AGenreSurvivalHorrorThreat();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Horror") TObjectPtr<UGenreSurvivalHorrorThreatBrain> Brain;
	UPROPERTY(EditAnywhere, Category = "Horror") float AttackDamage = 25.f;
	virtual void Tick(float DeltaSeconds) override;

private:
	UPROPERTY(VisibleAnywhere, Category = "Horror") TObjectPtr<UStaticMeshComponent> Body;
	double LastAttack = -10.0;
};
