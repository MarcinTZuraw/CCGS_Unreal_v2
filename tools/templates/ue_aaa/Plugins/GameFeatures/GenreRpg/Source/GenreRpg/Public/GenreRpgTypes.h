#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GenreRpgTypes.generated.h"

/** DT_RpgLevels: row name = level ("1", "2", ...), XpToNext = XP needed to reach the next level. */
USTRUCT(BlueprintType)
struct GENRERPG_API FGenreRpgLevelRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rpg") int32 XpToNext = 100;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rpg") float MaxHealth = 100.f;
};

/** DT_RpgItems: row name = item id. */
USTRUCT(BlueprintType)
struct GENRERPG_API FGenreRpgItemRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rpg") FText DisplayName;
	/** Equipment slot (weapon, armor, ring...); None = not equippable. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rpg") FName Slot;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Rpg") int32 Value = 1;
};

UENUM(BlueprintType)
enum class EGenreRpgQuestState : uint8
{
	NotStarted,
	Active,
	Completed
};
