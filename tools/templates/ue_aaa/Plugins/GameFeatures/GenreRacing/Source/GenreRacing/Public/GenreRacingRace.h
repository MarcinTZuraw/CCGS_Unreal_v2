#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "GenreRacingRace.generated.h"

UENUM(BlueprintType)
enum class EGenreRacingState : uint8
{
	Countdown,
	Racing,
	Finished
};

/** Ordered checkpoints and laps: checkpoint i counts only when it is the next one; passing the last
 *  checkpoint completes a lap. Race state countdown -> racing -> finished, lap times. */
UCLASS()
class GENRERACING_API UGenreRacingRace : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	void Setup(int32 InCheckpoints, int32 InLaps, double Now, float CountdownSeconds = 3.f);
	/** Advances the countdown; returns the whole seconds left (fires countdown each second). */
	int32 Update(double Now);
	/** True when Index was the next checkpoint (out of order: false, nothing changes). */
	bool PassCheckpoint(int32 Index, double Now);

	EGenreRacingState GetState() const { return State; }
	int32 GetLap() const { return FMath::Min(Lap, Laps); }
	int32 GetLaps() const { return Laps; }
	int32 GetNext() const { return Next; }
	int32 GetCheckpoints() const { return Checkpoints; }
	double CurrentLapTime(double Now) const { return State == EGenreRacingState::Racing ? Now - LapStart : 0.0; }
	const TArray<double>& GetLapTimes() const { return LapTimes; }
	int32 LastCheckpoint() const { return Next == 0 ? Checkpoints - 1 : Next - 1; }

private:
	void Fx(FName Event) const;
	int32 Checkpoints = 0;
	int32 Laps = 3;
	int32 Lap = 1;
	int32 Next = 0;
	double GoTime = 0.0;
	double LapStart = 0.0;
	int32 LastCountdown = -1;
	EGenreRacingState State = EGenreRacingState::Countdown;
	TArray<double> LapTimes;
};
