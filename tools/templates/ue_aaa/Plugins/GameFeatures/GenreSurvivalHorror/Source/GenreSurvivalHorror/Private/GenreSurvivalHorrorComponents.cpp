#include "GenreSurvivalHorrorComponents.h"
#include "__N__FxSubsystem.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"

namespace GenreHorror
{
	void Fx(const UActorComponent* C, FName Event)
	{
		const UWorld* W = C->GetWorld();
		if (UGameInstance* GI = W ? W->GetGameInstance() : nullptr)
		{
			if (U__N__FxSubsystem* F = GI->GetSubsystem<U__N__FxSubsystem>())
			{
				F->PlayFx(C, Event, NAME_None, C->GetOwner() ? C->GetOwner()->GetActorLocation() : FVector::ZeroVector, FRotator::ZeroRotator);
			}
		}
	}
}

const UDataTable* UGenreSurvivalHorrorInventory::GetRecipes() const
{
	return RecipeTableOverride ? RecipeTableOverride.Get() : RecipeTable.LoadSynchronous();
}

bool UGenreSurvivalHorrorInventory::Add(FName Item, int32 InCount)
{
	for (FGenreSurvivalHorrorStack& S : Slots)
	{
		if (S.Item == Item) { S.Count += InCount; return true; }
	}
	if (Slots.Num() >= MaxSlots)
	{
		return false;  // slot limited
	}
	Slots.Add({Item, InCount});
	return true;
}

bool UGenreSurvivalHorrorInventory::Remove(FName Item, int32 InCount)
{
	for (int32 i = 0; i < Slots.Num(); ++i)
	{
		if (Slots[i].Item == Item && Slots[i].Count >= InCount)
		{
			Slots[i].Count -= InCount;
			if (Slots[i].Count == 0) { Slots.RemoveAt(i); }
			return true;
		}
	}
	return false;
}

int32 UGenreSurvivalHorrorInventory::Count(FName Item) const
{
	for (const FGenreSurvivalHorrorStack& S : Slots)
	{
		if (S.Item == Item) { return S.Count; }
	}
	return 0;
}

bool UGenreSurvivalHorrorInventory::Craft(FName Recipe)
{
	const UDataTable* T = GetRecipes();
	const FGenreSurvivalHorrorRecipeRow* R = T ? T->FindRow<FGenreSurvivalHorrorRecipeRow>(Recipe, TEXT("Horror"), false) : nullptr;
	if (!R)
	{
		return false;
	}
	for (const TPair<FName, int32>& In : R->Inputs)
	{
		if (Count(In.Key) < In.Value) { return false; }
	}
	const TArray<FGenreSurvivalHorrorStack> Before = Slots;
	for (const TPair<FName, int32>& In : R->Inputs) { Remove(In.Key, In.Value); }
	if (!Add(R->Output, R->OutputCount))
	{
		Slots = Before;  // no free slot: undo
		return false;
	}
	GenreHorror::Fx(this, TEXT("craft"));
	return true;
}

void UGenreSurvivalHorrorInventory::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("inventory"), FText::FromString(FString::Printf(TEXT("%d / %d"), Slots.Num(), MaxSlots)));
}

UGenreSurvivalHorrorFlashlight::UGenreSurvivalHorrorFlashlight()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UGenreSurvivalHorrorFlashlight::Drain(float Seconds)
{
	if (!bOn)
	{
		return;
	}
	Battery = FMath::Max(0.f, Battery - DrainPerSecond * Seconds);
	if (Battery <= 0.f)
	{
		bOn = false;
		if (OnSwitched) { OnSwitched(false); }
	}
}

bool UGenreSurvivalHorrorFlashlight::Toggle()
{
	bOn = !bOn && Battery > 0.f;
	GenreHorror::Fx(this, TEXT("flashlight_toggle"));
	if (OnSwitched) { OnSwitched(bOn); }
	return bOn;
}

void UGenreSurvivalHorrorFlashlight::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Drain(DeltaTime);
}

void UGenreSurvivalHorrorFlashlight::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("battery"), FText::FromString(FString::Printf(TEXT("%d%%%s"), FMath::RoundToInt(Battery), bOn ? TEXT(" *") : TEXT(""))));
}

void UGenreSurvivalHorrorThreatBrain::Set(EGenreSurvivalHorrorThreatState S, double Now)
{
	if (S == State)
	{
		return;
	}
	State = S;
	StateSince = Now;
	if (S == EGenreSurvivalHorrorThreatState::Chase)
	{
		GenreHorror::Fx(this, TEXT("threat_detect"));
		GenreHorror::Fx(this, TEXT("horror_stinger"));
		if (const UWorld* W = GetWorld())
		{
			if (UGameInstance* GI = W->GetGameInstance())
			{
				if (U__N__FxSubsystem* F = GI->GetSubsystem<U__N__FxSubsystem>()) { F->SetMusicState(this, TEXT("tension")); }
			}
		}
	}
	if (OnStateChanged) { OnStateChanged(S); }
}

void UGenreSurvivalHorrorThreatBrain::OnSeen(AActor* InTarget, double Now)
{
	Target = InTarget;
	Set(EGenreSurvivalHorrorThreatState::Chase, Now);
}

void UGenreSurvivalHorrorThreatBrain::OnSightLost(double Now)
{
	if (State == EGenreSurvivalHorrorThreatState::Chase)
	{
		if (Target.IsValid()) { SearchLocation = Target->GetActorLocation(); }
		Set(EGenreSurvivalHorrorThreatState::Lose, Now);
	}
}

void UGenreSurvivalHorrorThreatBrain::OnHeard(const FVector& Location, float Loudness, double Now)
{
	if (Loudness < MinLoudness || State == EGenreSurvivalHorrorThreatState::Chase)
	{
		return;
	}
	SearchLocation = Location;
	Set(EGenreSurvivalHorrorThreatState::Search, Now);
	StateSince = Now;  // a new noise restarts the search
}

EGenreSurvivalHorrorThreatState UGenreSurvivalHorrorThreatBrain::Update(double Now)
{
	if (State == EGenreSurvivalHorrorThreatState::Lose && Now - StateSince >= LoseSeconds)
	{
		Set(EGenreSurvivalHorrorThreatState::Search, Now);
	}
	else if (State == EGenreSurvivalHorrorThreatState::Search && Now - StateSince >= SearchSeconds)
	{
		Set(EGenreSurvivalHorrorThreatState::Idle, Now);
	}
	return State;
}
