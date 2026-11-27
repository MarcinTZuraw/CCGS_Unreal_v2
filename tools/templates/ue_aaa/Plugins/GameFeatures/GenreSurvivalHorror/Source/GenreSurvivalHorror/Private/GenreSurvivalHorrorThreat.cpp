#include "GenreSurvivalHorrorThreat.h"
#include "GenreSurvivalHorrorComponents.h"
#include "Perception/AIPerceptionComponent.h"
#include "Perception/AISenseConfig_Sight.h"
#include "Perception/AISenseConfig_Hearing.h"
#include "Perception/AISense_Sight.h"
#include "Perception/AISense_Hearing.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/DamageEvents.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UObject/ConstructorHelpers.h"

AGenreSurvivalHorrorThreatController::AGenreSurvivalHorrorThreatController()
{
	PrimaryActorTick.bCanEverTick = true;
	UAIPerceptionComponent* Perception = CreateDefaultSubobject<UAIPerceptionComponent>(TEXT("Perception"));
	SetPerceptionComponent(*Perception);
	Sight = CreateDefaultSubobject<UAISenseConfig_Sight>(TEXT("Sight"));
	Sight->SightRadius = 1500.f;
	Sight->LoseSightRadius = 1800.f;
	Sight->PeripheralVisionAngleDegrees = 60.f;
	Sight->DetectionByAffiliation.bDetectEnemies = true;
	Sight->DetectionByAffiliation.bDetectNeutrals = true;
	Sight->DetectionByAffiliation.bDetectFriendlies = true;
	Hearing = CreateDefaultSubobject<UAISenseConfig_Hearing>(TEXT("Hearing"));
	Hearing->HearingRange = 2000.f;
	Hearing->DetectionByAffiliation.bDetectEnemies = true;
	Hearing->DetectionByAffiliation.bDetectNeutrals = true;
	Hearing->DetectionByAffiliation.bDetectFriendlies = true;
	Perception->ConfigureSense(*Sight);
	Perception->ConfigureSense(*Hearing);
	Perception->SetDominantSense(Sight->GetSenseImplementation());
	Perception->OnTargetPerceptionUpdated.AddDynamic(this, &ThisClass::OnPerceived);
}

UGenreSurvivalHorrorThreatBrain* AGenreSurvivalHorrorThreatController::Brain() const
{
	return GetPawn() ? GetPawn()->FindComponentByClass<UGenreSurvivalHorrorThreatBrain>() : nullptr;
}

void AGenreSurvivalHorrorThreatController::OnPerceived(AActor* Actor, FAIStimulus Stimulus)
{
	HandleStimulus(Actor, Stimulus);
}

void AGenreSurvivalHorrorThreatController::HandleStimulus(AActor* Actor, const FAIStimulus& Stimulus)
{
	UGenreSurvivalHorrorThreatBrain* B = Brain();
	if (!B || !Actor || Actor == GetPawn() || !Stimulus.Type.IsValid() || (!Actor->IsA<APawn>() && Stimulus.Type != UAISense::GetSenseID<UAISense_Hearing>()))
	{
		return;
	}
	const double Now = GetWorld()->GetTimeSeconds();
	if (Stimulus.Type == UAISense::GetSenseID<UAISense_Sight>())
	{
		if (Stimulus.WasSuccessfullySensed()) { B->OnSeen(Actor, Now); } else { B->OnSightLost(Now); }
	}
	else if (Stimulus.Type == UAISense::GetSenseID<UAISense_Hearing>())
	{
		B->OnHeard(Stimulus.StimulusLocation, Stimulus.Strength, Now);
	}
}

void AGenreSurvivalHorrorThreatController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UGenreSurvivalHorrorThreatBrain* B = Brain();
	if (!B)
	{
		return;
	}
	switch (B->Update(GetWorld()->GetTimeSeconds()))
	{
	case EGenreSurvivalHorrorThreatState::Chase:
		if (AActor* T = B->GetTarget()) { MoveToActor(T, 80.f); }
		break;
	case EGenreSurvivalHorrorThreatState::Search:
	case EGenreSurvivalHorrorThreatState::Lose:
		MoveToLocation(B->GetSearchLocation(), 60.f);
		break;
	default:
		break;
	}
}

AGenreSurvivalHorrorThreat::AGenreSurvivalHorrorThreat()
{
	PrimaryActorTick.bCanEverTick = true;
	AIControllerClass = AGenreSurvivalHorrorThreatController::StaticClass();
	AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
	Brain = CreateDefaultSubobject<UGenreSurvivalHorrorThreatBrain>(TEXT("Brain"));
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(RootComponent);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (CylinderMesh.Succeeded()) { Body->SetStaticMesh(CylinderMesh.Object); }
	Body->SetRelativeScale3D(FVector(0.7f, 0.7f, 1.8f));
	GetCharacterMovement()->MaxWalkSpeed = 380.f;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	bUseControllerRotationYaw = false;
	Tags.Add(TEXT("Threat"));
}

void AGenreSurvivalHorrorThreat::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AActor* T = Brain->GetTarget();
	const double Now = GetWorld()->GetTimeSeconds();
	if (Brain->GetState() == EGenreSurvivalHorrorThreatState::Chase && T && FVector::Dist(T->GetActorLocation(), GetActorLocation()) < 150.f && Now - LastAttack > 1.5)
	{
		LastAttack = Now;
		T->TakeDamage(AttackDamage, FDamageEvent(), GetController(), this);
	}
}
