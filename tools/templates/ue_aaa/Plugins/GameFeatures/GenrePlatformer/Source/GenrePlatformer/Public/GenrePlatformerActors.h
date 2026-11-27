#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameFramework/Actor.h"
#include "__N__HudInfo.h"
#include "GenrePlatformerActors.generated.h"

class UBoxComponent;
class USphereComponent;
class UStaticMeshComponent;

/** Checkpoint / respawn, lives and collectibles of the player. */
UCLASS(ClassGroup = (CCGS), meta = (BlueprintSpawnableComponent))
class GENREPLATFORMER_API UGenrePlatformerCheckpointComponent : public UActorComponent, public I__N__HudInfo
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void GetHudValues(TMap<FName, FText>& Out) const override;

	void SetCheckpoint(const FTransform& Where);
	/** Teleports the owner to the last checkpoint (start transform before any). */
	void Respawn();
	/** Hazard: one life lost, respawn at the checkpoint; at 0 lives the lives reset (game over loop of the stub). */
	void Kill();
	void AddCollectible(int32 N = 1);

	int32 Lives = 3;
	int32 Collectibles = 0;
	FTransform Checkpoint = FTransform::Identity;
	bool bHasCheckpoint = false;

private:
	void Fx(FName Event) const;
};

UCLASS()
class GENREPLATFORMER_API AGenrePlatformerCheckpoint : public AActor
{
	GENERATED_BODY()
public:
	AGenrePlatformerCheckpoint();
private:
	UFUNCTION() void OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit);
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<UBoxComponent> Trigger;
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<UStaticMeshComponent> Flag;
};

UCLASS()
class GENREPLATFORMER_API AGenrePlatformerCollectible : public AActor
{
	GENERATED_BODY()
public:
	AGenrePlatformerCollectible();
	virtual void Tick(float DeltaSeconds) override;
private:
	UFUNCTION() void OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit);
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<USphereComponent> Trigger;
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<UStaticMeshComponent> Coin;
};

UCLASS()
class GENREPLATFORMER_API AGenrePlatformerHazardVolume : public AActor
{
	GENERATED_BODY()
public:
	AGenrePlatformerHazardVolume();
private:
	UFUNCTION() void OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit);
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<UBoxComponent> Volume;
};

UCLASS()
class GENREPLATFORMER_API AGenrePlatformerSpring : public AActor
{
	GENERATED_BODY()
public:
	AGenrePlatformerSpring();
	UPROPERTY(EditAnywhere, Category = "Platformer") float LaunchZ = 1400.f;
private:
	UFUNCTION() void OnOverlap(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 Body, bool bSweep, const FHitResult& Hit);
	UPROPERTY(VisibleAnywhere, Category = "Platformer") TObjectPtr<UBoxComponent> Pad;
};
