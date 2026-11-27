#include "GenreStrategyResourceComponent.h"
#include "GenreStrategySelection.h"
#include "__N__FxSubsystem.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"

UGenreStrategyResourceComponent::UGenreStrategyResourceComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

int32 UGenreStrategyResourceComponent::Gather(float Dt)
{
	Clock += Dt;
	int32 Got = 0;
	while (Clock >= GatherSeconds && Remaining > 0)
	{
		Clock -= GatherSeconds;
		const int32 Take = FMath::Min(AmountPerTick, Remaining);
		Remaining -= Take;
		Got += Take;
	}
	if (Got > 0)
	{
		if (UWorld* W = GetWorld())
		{
			if (UGenreStrategySelection* S = W->GetSubsystem<UGenreStrategySelection>())
			{
				S->AddResources(Got);
			}
			if (UGameInstance* GI = W->GetGameInstance())
			{
				if (U__N__FxSubsystem* Fx = GI->GetSubsystem<U__N__FxSubsystem>())
				{
					Fx->PlayFx(this, TEXT("resource_gather"), NAME_None, GetOwner()->GetActorLocation(), FRotator::ZeroRotator);
				}
			}
		}
	}
	return Got;
}

void UGenreStrategyResourceComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Gather(DeltaTime);
}
