#include "__N__PlayerState.h"
#include "AbilitySystemComponent.h"
#include "__N__AttributeSet.h"
#include "Net/UnrealNetwork.h"

A__N__PlayerState::A__N__PlayerState()
{
	AbilitySystem = CreateDefaultSubobject<UAbilitySystemComponent>(TEXT("AbilitySystem"));
	AbilitySystem->SetIsReplicated(true);
	AbilitySystem->SetReplicationMode(EGameplayEffectReplicationMode::Mixed);
	Attributes = CreateDefaultSubobject<U__N__AttributeSet>(TEXT("Attributes"));
	SetNetUpdateFrequency(100.f);
}

void A__N__PlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(A__N__PlayerState, GenreScore);
}
