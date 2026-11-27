#include "GenreRacingRace.h"
#include "__N__FxSubsystem.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"

void UGenreRacingRace::Fx(FName Event) const
{
	const UWorld* W = GetWorld();
	if (UGameInstance* GI = W ? W->GetGameInstance() : nullptr)
	{
		if (U__N__FxSubsystem* F = GI->GetSubsystem<U__N__FxSubsystem>())
		{
			F->PlayFx(this, Event, NAME_None, FVector::ZeroVector, FRotator::ZeroRotator);
		}
	}
}

void UGenreRacingRace::Setup(int32 InCheckpoints, int32 InLaps, double Now, float CountdownSeconds)
{
	Checkpoints = FMath::Max(InCheckpoints, 1);
	Laps = FMath::Max(InLaps, 1);
	Lap = 1;
	Next = 0;
	LapTimes.Reset();
	GoTime = Now + CountdownSeconds;
	LastCountdown = -1;
	State = CountdownSeconds > 0.f ? EGenreRacingState::Countdown : EGenreRacingState::Racing;
	LapStart = GoTime;
}

int32 UGenreRacingRace::Update(double Now)
{
	if (State != EGenreRacingState::Countdown)
	{
		return 0;
	}
	const int32 Left = FMath::CeilToInt(GoTime - Now);
	if (Left != LastCountdown)
	{
		LastCountdown = Left;
		Fx(TEXT("countdown"));
	}
	if (Now >= GoTime)
	{
		State = EGenreRacingState::Racing;
		LapStart = Now;
	}
	return FMath::Max(Left, 0);
}

bool UGenreRacingRace::PassCheckpoint(int32 Index, double Now)
{
	if (State != EGenreRacingState::Racing || Index != Next)
	{
		return false;
	}
	Next = (Next + 1) % Checkpoints;
	if (Next == 0)
	{
		LapTimes.Add(Now - LapStart);
		LapStart = Now;
		Fx(TEXT("lap_complete"));
		if (++Lap > Laps)
		{
			State = EGenreRacingState::Finished;
		}
	}
	else
	{
		Fx(TEXT("checkpoint"));
	}
	return true;
}
