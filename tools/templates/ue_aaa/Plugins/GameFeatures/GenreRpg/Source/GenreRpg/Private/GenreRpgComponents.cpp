#include "GenreRpgComponents.h"
#include "__N__FxSubsystem.h"
#include "Engine/DataTable.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"

#define LOCTEXT_NAMESPACE "GenreRpg"

namespace GenreRpg
{
	void Fx(const UActorComponent* C, FName Event)
	{
		const UWorld* W = C->GetWorld();
		if (UGameInstance* GI = W ? W->GetGameInstance() : nullptr)
		{
			if (U__N__FxSubsystem* Fx = GI->GetSubsystem<U__N__FxSubsystem>())
			{
				Fx->PlayFx(C, Event, NAME_None, C->GetOwner() ? C->GetOwner()->GetActorLocation() : FVector::ZeroVector, FRotator::ZeroRotator);
			}
		}
	}
}

const FName UGenreRpgStatsComponent::AttrHealth(TEXT("Health"));
const FName UGenreRpgStatsComponent::AttrLevel(TEXT("Level"));
const FName UGenreRpgStatsComponent::AttrXP(TEXT("XP"));

const UDataTable* UGenreRpgStatsComponent::GetLevels() const
{
	return LevelTableOverride ? LevelTableOverride.Get() : LevelTable.LoadSynchronous();
}

int32 UGenreRpgStatsComponent::XpToNext() const
{
	if (const UDataTable* T = GetLevels())
	{
		if (const FGenreRpgLevelRow* Row = T->FindRow<FGenreRpgLevelRow>(FName(*FString::FromInt(Level)), TEXT("GenreRpg"), false))
		{
			return FMath::Max(Row->XpToNext, 1);
		}
	}
	return 100 * Level;
}

int32 UGenreRpgStatsComponent::AddXp(int32 Amount)
{
	XP += FMath::Max(Amount, 0);
	int32 Gained = 0;
	while (XP >= XpToNext())
	{
		XP -= XpToNext();
		++Level;
		++Gained;
		if (const UDataTable* T = GetLevels())
		{
			if (const FGenreRpgLevelRow* Row = T->FindRow<FGenreRpgLevelRow>(FName(*FString::FromInt(Level)), TEXT("GenreRpg"), false))
			{
				MaxHealth = Row->MaxHealth;
			}
		}
		Health = MaxHealth;
		GenreRpg::Fx(this, TEXT("level_up"));
	}
	return Gained;
}

void UGenreRpgStatsComponent::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("health"), FText::FromString(FString::Printf(TEXT("%d / %d"), FMath::RoundToInt(Health), FMath::RoundToInt(MaxHealth))));
	Out.Add(TEXT("xp"), FText::Format(LOCTEXT("XpFmt", "Lv {0}  {1} / {2}"), FText::AsNumber(Level), FText::AsNumber(XP), FText::AsNumber(XpToNext())));
}

const UDataTable* UGenreRpgInventoryComponent::GetItems() const
{
	return ItemTableOverride ? ItemTableOverride.Get() : ItemTable.LoadSynchronous();
}

bool UGenreRpgInventoryComponent::Add(FName Item)
{
	const UDataTable* T = GetItems();
	if (!T || !T->FindRow<FGenreRpgItemRow>(Item, TEXT("GenreRpg"), false))
	{
		return false;
	}
	Items.Add(Item);
	GenreRpg::Fx(this, TEXT("pickup"));
	return true;
}

bool UGenreRpgInventoryComponent::Remove(FName Item)
{
	if (Items.RemoveSingle(Item) == 0)
	{
		return false;
	}
	for (auto It = Equipped.CreateIterator(); It; ++It)
	{
		if (It->Value == Item && !Items.Contains(Item))
		{
			It.RemoveCurrent();
		}
	}
	return true;
}

bool UGenreRpgInventoryComponent::Equip(FName Item)
{
	const UDataTable* T = GetItems();
	const FGenreRpgItemRow* Row = T ? T->FindRow<FGenreRpgItemRow>(Item, TEXT("GenreRpg"), false) : nullptr;
	if (!Row || Row->Slot.IsNone() || !Items.Contains(Item))
	{
		return false;
	}
	Equipped.Add(Row->Slot, Item);
	GenreRpg::Fx(this, TEXT("item_equip"));
	return true;
}

int32 UGenreRpgInventoryComponent::Count(FName Item) const
{
	int32 N = 0;
	for (const FName I : Items) { N += I == Item ? 1 : 0; }
	return N;
}

bool UGenreRpgQuestComponent::Start(FName Quest)
{
	if (StateOf(Quest) != EGenreRpgQuestState::NotStarted)
	{
		return false;
	}
	States.Add(Quest, EGenreRpgQuestState::Active);
	Tracked = Quest;
	GenreRpg::Fx(this, TEXT("quest_update"));
	return true;
}

bool UGenreRpgQuestComponent::Complete(FName Quest)
{
	if (StateOf(Quest) != EGenreRpgQuestState::Active)
	{
		return false;
	}
	States.Add(Quest, EGenreRpgQuestState::Completed);
	GenreRpg::Fx(this, TEXT("quest_update"));
	return true;
}

void UGenreRpgQuestComponent::GetHudValues(TMap<FName, FText>& Out) const
{
	if (Tracked.IsNone())
	{
		Out.Add(TEXT("quest"), LOCTEXT("NoQuest", "-"));
		return;
	}
	const EGenreRpgQuestState S = StateOf(Tracked);
	Out.Add(TEXT("quest"), FText::Format(LOCTEXT("QuestFmt", "{0} ({1})"), FText::FromName(Tracked),
		S == EGenreRpgQuestState::Completed ? LOCTEXT("Done", "completed") : LOCTEXT("Active", "active")));
}

#undef LOCTEXT_NAMESPACE
