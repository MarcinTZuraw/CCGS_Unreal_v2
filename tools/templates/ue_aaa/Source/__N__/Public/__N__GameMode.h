#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "__N__GameMode.generated.h"

class U__N__ExperienceDefinition;
namespace UE::GameFeatures { struct FResult; }

/** Loads the map's experience, activates its Game Feature plugins (Genre*), then spawns the experience pawn.
 *  Players that join before the features are active wait (no default pawn flicker).
 *  -CcgsSelfTest on the command line: fire every event of the genre's event set once, log CCGS_SELFTEST, quit. */
UCLASS()
class __NU___API A__N__GameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	A__N__GameMode();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
	virtual void HandleStartingNewPlayer_Implementation(APlayerController* NewPlayer) override;
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void InitGameState() override;

	const U__N__ExperienceDefinition* GetExperience() const { return Experience; }
	bool IsExperienceReady() const { return bExperienceReady; }

private:
	void OnFeatureDone(const UE::GameFeatures::FResult& Result, FString PluginName);
	void FinishExperience();
	void PublishExperience();
	void RunSelfTest();
	/** Second half of the self-test, after the pawn check (I__N__SelfTestPawn) had its time. */
	void FinishSelfTest();
	FString PawnCheck = TEXT("none");
	bool bPawnCheckOk = true;

	UPROPERTY()
	TObjectPtr<const U__N__ExperienceDefinition> Experience;

	TArray<TWeakObjectPtr<APlayerController>> WaitingPlayers;
	int32 PendingFeatures = 0;
	int32 FailedFeatures = 0;
	bool bRequestsSent = false;
	bool bExperienceReady = false;
	bool bPublished = false;
	FTimerHandle SelfTestTimer;
};
