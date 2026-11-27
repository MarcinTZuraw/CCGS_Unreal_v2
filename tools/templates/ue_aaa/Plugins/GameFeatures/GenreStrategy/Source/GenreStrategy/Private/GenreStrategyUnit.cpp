#include "GenreStrategyUnit.h"
#include "AIController.h"
#include "Navigation/PathFollowingComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DecalComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

AGenreStrategyUnit::AGenreStrategyUnit()
{
	PrimaryActorTick.bCanEverTick = true;
	AIControllerClass = AAIController::StaticClass();
	AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
	GetCapsuleComponent()->InitCapsuleSize(35.f, 80.f);
	GetCharacterMovement()->MaxWalkSpeed = 400.f;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	SelectionRing = CreateDefaultSubobject<UDecalComponent>(TEXT("SelectionRing"));
	SelectionRing->SetupAttachment(RootComponent);
	SelectionRing->DecalSize = FVector(32.f, 60.f, 60.f);
	SelectionRing->SetRelativeRotation(FRotator(-90.f, 0.f, 0.f));
	SelectionRing->SetRelativeLocation(FVector(0.f, 0.f, -80.f));
	SelectionRing->SetVisibility(false);
	Tags.Add(TEXT("StrategyUnit"));
}

void AGenreStrategyUnit::CommandMove(const FVector& Target)
{
	MoveTarget = Target;
	bHasTarget = true;
	bDirect = true;
	if (AAIController* AI = Cast<AAIController>(GetController()))
	{
		const EPathFollowingRequestResult::Type R = AI->MoveToLocation(Target, AcceptRadius * 0.5f, true, true, false, true);
		bDirect = R == EPathFollowingRequestResult::Failed;  // no NavMesh / no path: steer directly
	}
}

bool AGenreStrategyUnit::HasArrived() const
{
	return !bHasTarget || FVector::Dist2D(GetActorLocation(), MoveTarget) <= AcceptRadius;
}

bool AGenreStrategyUnit::StepDirect(float Dt)
{
	if (HasArrived())
	{
		return true;
	}
	const FVector Delta = (MoveTarget - GetActorLocation()) * FVector(1.f, 1.f, 0.f);
	const float Step = FMath::Min(Delta.Size(), DirectSpeed * Dt);
	SetActorLocation(GetActorLocation() + Delta.GetSafeNormal() * Step, false, nullptr, ETeleportType::TeleportPhysics);
	return HasArrived();
}

void AGenreStrategyUnit::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (bHasTarget && bDirect)
	{
		AddMovementInput((MoveTarget - GetActorLocation()).GetSafeNormal2D());
	}
	if (bHasTarget && HasArrived())
	{
		bHasTarget = false;
	}
}

void AGenreStrategyUnit::SetSelected(bool bOn)
{
	bSelected = bOn;
	SelectionRing->SetVisibility(bOn);
}
