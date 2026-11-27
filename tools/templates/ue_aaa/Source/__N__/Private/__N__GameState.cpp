#include "__N__GameState.h"
#include "__N__ExperienceDefinition.h"
#include "Net/UnrealNetwork.h"

A__N__GameState::A__N__GameState()
{
	PrimaryActorTick.bCanEverTick = true;
}

void A__N__GameState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(A__N__GameState, Experience);
	DOREPLIFETIME(A__N__GameState, MatchSeconds);
}

void A__N__GameState::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (HasAuthority())
	{
		MatchSeconds += DeltaSeconds;
	}
}

void A__N__GameState::SetExperience(const U__N__ExperienceDefinition* InExperience)
{
	Experience = InExperience;
	OnRep_Experience();
}

void A__N__GameState::OnRep_Experience()
{
	OnExperienceReady.Broadcast(Experience);
	OnExperienceReady.Clear();
}

void A__N__GameState::CallOrRegisterOnExperienceReady(TFunction<void(const U__N__ExperienceDefinition*)> Callback)
{
	if (Experience)
	{
		Callback(Experience);
	}
	else
	{
		OnExperienceReady.AddLambda(MoveTemp(Callback));
	}
}
