#include "GenrePlatformerActors.h"
#include "GenrePlatformerFeature.h"
#include "__N__FxSubsystem.h"
#include "Components/BoxComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Engine/GameInstance.h"
#include "GameFramework/Character.h"
#include "UObject/ConstructorHelpers.h"

namespace GenrePlatformer
{
	void Fx(const UObject* Ctx, FName Event, const FVector& Where)
	{
		const UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
		if (UGameInstance* GI = W ? W->GetGameInstance() : nullptr)
		{
			if (U__N__FxSubsystem* F = GI->GetSubsystem<U__N__FxSubsystem>())
			{
				F->PlayFx(Ctx, Event, NAME_None, Where, FRotator::ZeroRotator);
			}
		}
	}

	UGenrePlatformerCheckpointComponent* Of(AActor* A)
	{
		return A ? A->FindComponentByClass<UGenrePlatformerCheckpointComponent>() : nullptr;
	}
}

void UGenrePlatformerCheckpointComponent::BeginPlay()
{
	Super::BeginPlay();
	Lives = GetDefault<UGenrePlatformerSettings>()->StartLives;
	if (!bHasCheckpoint && GetOwner())
	{
		Checkpoint = GetOwner()->GetActorTransform();
	}
}

void UGenrePlatformerCheckpointComponent::Fx(FName Event) const
{
	GenrePlatformer::Fx(this, Event, GetOwner() ? GetOwner()->GetActorLocation() : FVector::ZeroVector);
}

void UGenrePlatformerCheckpointComponent::SetCheckpoint(const FTransform& Where)
{
	if (bHasCheckpoint && Checkpoint.GetLocation().Equals(Where.GetLocation(), 1.f))
	{
		return;
	}
	Checkpoint = Where;
	bHasCheckpoint = true;
	Fx(TEXT("checkpoint"));
}

void UGenrePlatformerCheckpointComponent::Respawn()
{
	if (AActor* O = GetOwner())
	{
		O->SetActorLocationAndRotation(Checkpoint.GetLocation(), Checkpoint.GetRotation(), false, nullptr, ETeleportType::ResetPhysics);
		if (ACharacter* C = Cast<ACharacter>(O))
		{
			C->LaunchCharacter(FVector::ZeroVector, true, true);
		}
	}
}

void UGenrePlatformerCheckpointComponent::Kill()
{
	Fx(TEXT("hazard_kill"));
	if (--Lives <= 0)
	{
		Lives = GetDefault<UGenrePlatformerSettings>()->StartLives;
		Collectibles = 0;
	}
	Respawn();
}

void UGenrePlatformerCheckpointComponent::AddCollectible(int32 N)
{
	Collectibles += N;
	Fx(TEXT("collectible"));
}

void UGenrePlatformerCheckpointComponent::GetHudValues(TMap<FName, FText>& Out) const
{
	Out.Add(TEXT("collectibles"), FText::AsNumber(Collectibles));
	Out.Add(TEXT("lives"), FText::AsNumber(Lives));
}

AGenrePlatformerCheckpoint::AGenrePlatformerCheckpoint()
{
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	RootComponent = Trigger;
	Trigger->SetBoxExtent(FVector(60.f, 200.f, 150.f));
	Trigger->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnOverlap);
	Flag = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Flag"));
	Flag->SetupAttachment(Trigger);
	Flag->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> ShapeMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (ShapeMesh.Succeeded()) { Flag->SetStaticMesh(ShapeMesh.Object); }
	Flag->SetRelativeScale3D(FVector(0.1f, 0.1f, 3.f));
}

void AGenrePlatformerCheckpoint::OnOverlap(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (UGenrePlatformerCheckpointComponent* C = GenrePlatformer::Of(Other))
	{
		C->SetCheckpoint(FTransform(GetActorRotation(), GetActorLocation()));
	}
}

AGenrePlatformerCollectible::AGenrePlatformerCollectible()
{
	PrimaryActorTick.bCanEverTick = true;
	Trigger = CreateDefaultSubobject<USphereComponent>(TEXT("Trigger"));
	RootComponent = Trigger;
	Trigger->SetSphereRadius(50.f);
	Trigger->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnOverlap);
	Coin = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Coin"));
	Coin->SetupAttachment(Trigger);
	Coin->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> ShapeMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (ShapeMesh.Succeeded()) { Coin->SetStaticMesh(ShapeMesh.Object); }
	Coin->SetRelativeScale3D(FVector(0.5f, 0.5f, 0.08f));
	Coin->SetRelativeRotation(FRotator(90.f, 0.f, 0.f));
}

void AGenrePlatformerCollectible::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AddActorLocalRotation(FRotator(0.f, 120.f * DeltaSeconds, 0.f));
}

void AGenrePlatformerCollectible::OnOverlap(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (UGenrePlatformerCheckpointComponent* C = GenrePlatformer::Of(Other))
	{
		C->AddCollectible(1);
		Destroy();
	}
}

AGenrePlatformerHazardVolume::AGenrePlatformerHazardVolume()
{
	Volume = CreateDefaultSubobject<UBoxComponent>(TEXT("Volume"));
	RootComponent = Volume;
	Volume->SetBoxExtent(FVector(200.f, 400.f, 50.f));
	Volume->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Volume->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnOverlap);
	Volume->bHiddenInGame = false;
	Volume->ShapeColor = FColor::Red;
}

void AGenrePlatformerHazardVolume::OnOverlap(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (UGenrePlatformerCheckpointComponent* C = GenrePlatformer::Of(Other))
	{
		C->Kill();
	}
}

AGenrePlatformerSpring::AGenrePlatformerSpring()
{
	Pad = CreateDefaultSubobject<UBoxComponent>(TEXT("Pad"));
	RootComponent = Pad;
	Pad->SetBoxExtent(FVector(60.f, 60.f, 20.f));
	Pad->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Pad->OnComponentBeginOverlap.AddDynamic(this, &ThisClass::OnOverlap);
	Pad->bHiddenInGame = false;
}

void AGenrePlatformerSpring::OnOverlap(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (ACharacter* C = Cast<ACharacter>(Other))
	{
		C->LaunchCharacter(FVector(0.f, 0.f, LaunchZ), false, true);
		GenrePlatformer::Fx(this, TEXT("spring_bounce"), GetActorLocation());
	}
}
