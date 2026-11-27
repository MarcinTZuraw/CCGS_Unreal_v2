#pragma once

#include "CoreMinimal.h"
#include "__N__Character.h"
#include "GenreActionAdventureCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UGenreActionAdventureAbilities;
class AGenreActionAdventureInteractable;

USTRUCT()
struct GENREACTIONADVENTURE_API FGenreActionAdventureLedge
{
	GENERATED_BODY()

	bool bFound = false;
	/** true: within mantle height; false (with bFound): wall too high -> climb. */
	bool bMantle = false;
	FVector Top = FVector::ZeroVector;
	FVector WallNormal = FVector::ZeroVector;
	float Height = 0.f;
};

UENUM()
enum class EGenreActionAdventureCameraContext : uint8
{
	Explore,
	Traversal,
	Combat
};

/** action_adventure pawn: ledge-trace mantle and climb, spring-arm context offsets, ability-gated interactions, melee. */
UCLASS()
class GENREACTIONADVENTURE_API AGenreActionAdventureCharacter : public A__N__Character
{
	GENERATED_BODY()

public:
	AGenreActionAdventureCharacter();
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	/** Traces forward from Feet+ChestHeight for a wall within Reach, then down from above it for the top.
	 *  Mantle when the top is within MantleHeight of Feet; climb when the wall is taller (up to ClimbHeight). */
	static FGenreActionAdventureLedge FindLedge(const UWorld* World, const FVector& Feet, const FVector& Forward, const AActor* Ignore,
		float Reach = 80.f, float MantleHeight = 180.f, float ClimbHeight = 800.f);

	static void CameraFor(EGenreActionAdventureCameraContext Context, float& OutArm, FVector& OutOffset);

	UGenreActionAdventureAbilities* GetAbilities() const { return Abilities; }
	AGenreActionAdventureInteractable* FindInteractable() const;

protected:
	virtual void BuildInput(UEnhancedInputComponent* Input, U__N__GenreFeatureComponent* InFeature) override;

private:
	void Interact(const FInputActionValue& V);
	void Attack(const FInputActionValue& V);
	void Traverse(const FInputActionValue& V);
	void UseAbility(const FInputActionValue& V);
	void StartMantle(const FVector& Top);

	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<USpringArmComponent> Boom;
	UPROPERTY(VisibleAnywhere, Category = "Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "Adventure") TObjectPtr<UGenreActionAdventureAbilities> Abilities;
	bool bMantling = false;
	bool bClimbing = false;
	FVector MantleFrom = FVector::ZeroVector;
	FVector MantleTo = FVector::ZeroVector;
	float MantleAlpha = 0.f;
	double LastAttack = -10.0;
};
