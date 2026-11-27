#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/DataTable.h"
#include "__N__HudInfo.h"
#include "GenreSurvivalHorrorComponents.generated.h"

USTRUCT(BlueprintType)
struct GENRESURVIVALHORROR_API FGenreSurvivalHorrorStack
{
	GENERATED_BODY()

	UPROPERTY(SaveGame, EditAnywhere, BlueprintReadOnly, Category = "Horror") FName Item;
	UPROPERTY(SaveGame, EditAnywhere, BlueprintReadOnly, Category = "Horror") int32 Count = 0;
};

/** DT_HorrorRecipes: row name = recipe id. */
USTRUCT(BlueprintType)
struct GENRESURVIVALHORROR_API FGenreSurvivalHorrorRecipeRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Horror") TMap<FName, int32> Inputs;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Horror") FName Output;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Horror") int32 OutputCount = 1;
};

/** Slot-limited inventory (one item id per slot, stacks) with crafting from a recipe data table. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRESURVIVALHORROR_API UGenreSurvivalHorrorInventory : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;
	bool Add(FName Item, int32 Count = 1);
	bool Remove(FName Item, int32 Count = 1);
	int32 Count(FName Item) const;
	/** Consumes the recipe inputs and adds its output; false (nothing changes) when inputs or a free slot are missing. */
	bool Craft(FName Recipe);
	const UDataTable* GetRecipes() const;

	UPROPERTY(EditAnywhere, Category = "Horror") int32 MaxSlots = 6;
	UPROPERTY(EditAnywhere, Category = "Horror") TSoftObjectPtr<UDataTable> RecipeTable = TSoftObjectPtr<UDataTable>(FSoftObjectPath(TEXT("/GenreSurvivalHorror/Data/DT_HorrorRecipes.DT_HorrorRecipes")));
	UPROPERTY(Transient) TObjectPtr<UDataTable> RecipeTableOverride;
	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Horror") TArray<FGenreSurvivalHorrorStack> Slots;
};

/** Flashlight battery: drains per second while on, toggles the light. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRESURVIVALHORROR_API UGenreSurvivalHorrorFlashlight : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	UGenreSurvivalHorrorFlashlight();
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	void Drain(float Seconds);
	bool Toggle();
	void Recharge(float Amount) { Battery = FMath::Min(100.f, Battery + Amount); }

	UPROPERTY(EditAnywhere, Category = "Horror") float DrainPerSecond = 1.f;
	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Horror") float Battery = 100.f;
	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Horror") bool bOn = false;
	TFunction<void(bool)> OnSwitched;
};

UENUM(BlueprintType)
enum class EGenreSurvivalHorrorThreatState : uint8
{
	Idle,
	Search,
	Chase,
	Lose
};

/** Threat brain: sight -> chase; hearing -> search the noise; lost sight -> lose -> search -> idle. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENRESURVIVALHORROR_API UGenreSurvivalHorrorThreatBrain : public UActorComponent
{
	GENERATED_BODY()

public:
	void OnSeen(AActor* Target, double Now);
	void OnSightLost(double Now);
	void OnHeard(const FVector& Location, float Loudness, double Now);
	/** Advances timers; returns the current state. */
	EGenreSurvivalHorrorThreatState Update(double Now);

	EGenreSurvivalHorrorThreatState GetState() const { return State; }
	FVector GetSearchLocation() const { return SearchLocation; }
	AActor* GetTarget() const { return Target.Get(); }

	UPROPERTY(EditAnywhere, Category = "Horror") float LoseSeconds = 4.f;
	UPROPERTY(EditAnywhere, Category = "Horror") float SearchSeconds = 8.f;
	UPROPERTY(EditAnywhere, Category = "Horror") float MinLoudness = 0.1f;
	TFunction<void(EGenreSurvivalHorrorThreatState)> OnStateChanged;

private:
	void Set(EGenreSurvivalHorrorThreatState S, double Now);
	EGenreSurvivalHorrorThreatState State = EGenreSurvivalHorrorThreatState::Idle;
	TWeakObjectPtr<AActor> Target;
	FVector SearchLocation = FVector::ZeroVector;
	double StateSince = 0.0;
};
