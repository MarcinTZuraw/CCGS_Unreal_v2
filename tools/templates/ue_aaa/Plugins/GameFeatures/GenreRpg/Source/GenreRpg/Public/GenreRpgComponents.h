#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "__N__HudInfo.h"
#include "GenreRpgTypes.h"
#include "GenreRpgComponents.generated.h"

class UDataTable;

/** Stats with GAS-ready attribute names (Health, Level, XP); levels come from DT_RpgLevels. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRERPG_API UGenreRpgStatsComponent : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	static const FName AttrHealth;
	static const FName AttrLevel;
	static const FName AttrXP;

	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	/** Adds XP; levels up while XP reaches the level's XpToNext. Returns levels gained. */
	int32 AddXp(int32 Amount);
	int32 XpToNext() const;
	const UDataTable* GetLevels() const;

	UPROPERTY(EditAnywhere, Category = "Rpg") TSoftObjectPtr<UDataTable> LevelTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/GenreRpg/Data/DT_RpgLevels.DT_RpgLevels")));
	/** Tests: overrides LevelTable. */
	UPROPERTY(Transient) TObjectPtr<UDataTable> LevelTableOverride;

	UPROPERTY(SaveGame, VisibleAnywhere, BlueprintReadOnly, Category = "Rpg") float Health = 100.f;
	UPROPERTY(SaveGame, VisibleAnywhere, BlueprintReadOnly, Category = "Rpg") float MaxHealth = 100.f;
	UPROPERTY(SaveGame, VisibleAnywhere, BlueprintReadOnly, Category = "Rpg") int32 Level = 1;
	UPROPERTY(SaveGame, VisibleAnywhere, BlueprintReadOnly, Category = "Rpg") int32 XP = 0;
};

/** Items from DT_RpgItems: add / remove / equip by slot. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRERPG_API UGenreRpgInventoryComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	bool Add(FName Item);
	bool Remove(FName Item);
	bool Equip(FName Item);
	FName EquippedIn(FName Slot) const { return Equipped.FindRef(Slot); }
	int32 Count(FName Item) const;
	const UDataTable* GetItems() const;

	UPROPERTY(EditAnywhere, Category = "Rpg") TSoftObjectPtr<UDataTable> ItemTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/GenreRpg/Data/DT_RpgItems.DT_RpgItems")));
	UPROPERTY(Transient) TObjectPtr<UDataTable> ItemTableOverride;

	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Rpg") TArray<FName> Items;
	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Rpg") TMap<FName, FName> Equipped;
};

/** Quests: NotStarted -> Active -> Completed. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRERPG_API UGenreRpgQuestComponent : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;
	bool Start(FName Quest);
	bool Complete(FName Quest);
	EGenreRpgQuestState StateOf(FName Quest) const { return States.FindRef(Quest); }

	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Rpg") TMap<FName, EGenreRpgQuestState> States;
	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Rpg") FName Tracked;
};
