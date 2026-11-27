#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameFramework/Actor.h"
#include "GameplayTagContainer.h"
#include "GenreActionAdventureActors.generated.h"

class UBoxComponent;
class UStaticMeshComponent;

/** Abilities granted to the owner (tags). Mirrors them as loose tags on the ability system when one exists. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENREACTIONADVENTURE_API UGenreActionAdventureAbilities : public UActorComponent
{
	GENERATED_BODY()

public:
	void Grant(FGameplayTag Tag);
	bool Has(FGameplayTag Tag) const { return Granted.HasTag(Tag); }
	UPROPERTY(SaveGame, VisibleAnywhere, Category = "Adventure") FGameplayTagContainer Granted;
};

/** Anything Interact can use; Prompt is shown on the HUD. */
UCLASS(Abstract)
class GENREACTIONADVENTURE_API AGenreActionAdventureInteractable : public AActor
{
	GENERATED_BODY()

public:
	AGenreActionAdventureInteractable();
	virtual void Interact(AActor* User) {}
	virtual FText GetPrompt() const { return Prompt; }
	UPROPERTY(EditAnywhere, Category = "Adventure") FText Prompt;

protected:
	void Fx(FName Event, FName Surface = NAME_None) const;
	UPROPERTY(VisibleAnywhere, Category = "Adventure") TObjectPtr<UStaticMeshComponent> Mesh;
};

UCLASS()
class GENREACTIONADVENTURE_API AGenreActionAdventureDoor : public AGenreActionAdventureInteractable
{
	GENERATED_BODY()

public:
	AGenreActionAdventureDoor();
	void SetOpen(bool bInOpen);
	bool IsOpen() const { return bOpen; }

private:
	bool bOpen = false;
	FVector ClosedLocation = FVector::ZeroVector;
	bool bHasClosed = false;
};

/** Gate: opens only for a user whose granted tags contain RequiredTag. */
UCLASS()
class GENREACTIONADVENTURE_API AGenreActionAdventureGate : public AGenreActionAdventureDoor
{
	GENERATED_BODY()

public:
	AGenreActionAdventureGate();
	virtual void Interact(AActor* User) override;
	static bool CanOpen(const FGameplayTagContainer& Granted, const FGameplayTag& Required);
	UPROPERTY(EditAnywhere, Category = "Adventure") FGameplayTag RequiredTag;
};

/** Shrine: grants an ability tag. */
UCLASS()
class GENREACTIONADVENTURE_API AGenreActionAdventureShrine : public AGenreActionAdventureInteractable
{
	GENERATED_BODY()

public:
	AGenreActionAdventureShrine();
	virtual void Interact(AActor* User) override;
	UPROPERTY(EditAnywhere, Category = "Adventure") FGameplayTag GrantTag;
};

/** Switch with state: toggles its doors; puzzle_solve when it opens them. */
UCLASS()
class GENREACTIONADVENTURE_API AGenreActionAdventureSwitch : public AGenreActionAdventureInteractable
{
	GENERATED_BODY()

public:
	AGenreActionAdventureSwitch();
	virtual void Interact(AActor* User) override { Toggle(); }
	void Toggle();
	bool IsOn() const { return bOn; }
	UPROPERTY(EditAnywhere, Category = "Adventure") TArray<TObjectPtr<AGenreActionAdventureDoor>> Doors;

private:
	bool bOn = false;
};

/** Secret: secret_found once on overlap. */
UCLASS()
class GENREACTIONADVENTURE_API AGenreActionAdventureSecret : public AActor
{
	GENERATED_BODY()

public:
	AGenreActionAdventureSecret();

private:
	UFUNCTION() void OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit);
	UPROPERTY(VisibleAnywhere, Category = "Adventure") TObjectPtr<UBoxComponent> Trigger;
	bool bFound = false;
};
