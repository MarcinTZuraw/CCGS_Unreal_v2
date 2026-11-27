#include "__N__FxBurst.h"
#include "__N__FxTypes.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

A__N__FxBurst::A__N__FxBurst()
{
	PrimaryActorTick.bCanEverTick = true;
	SetCanBeDamaged(false);
	Particles = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Particles"));
	RootComponent = Particles;
	Particles->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Particles->SetCastShadow(false);
	Particles->SetMobility(EComponentMobility::Movable);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	if (Sphere.Succeeded())
	{
		Particles->SetStaticMesh(Sphere.Object);
	}
	if (Material.Succeeded())
	{
		Particles->SetMaterial(0, Material.Object);
	}
}

A__N__FxBurst* A__N__FxBurst::Spawn(UWorld* World, const FVector& Location, const F__N__FxSlot& Row, bool bInLoop)
{
	if (!World)
	{
		return nullptr;
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	A__N__FxBurst* Burst = World->SpawnActor<A__N__FxBurst>(Location, FRotator::ZeroRotator, Params);
	if (Burst)
	{
		Burst->bLoop = bInLoop;
		Burst->Init(Row);
	}
	return Burst;
}

void A__N__FxBurst::Init(const F__N__FxSlot& Row)
{
	Speed = Row.BurstSpeed;
	Lifetime = FMath::Max(Row.BurstLifetime, 0.05f);
	Size = Row.BurstSize;
	if (UMaterialInstanceDynamic* MID = Particles->CreateDynamicMaterialInstance(0))
	{
		MID->SetVectorParameterValue(TEXT("Color"), Row.BurstColor);
	}
	const int32 Count = FMath::Clamp(Row.BurstCount, 1, 128);
	for (int32 i = 0; i < Count; ++i)
	{
		Positions.Add(FVector::ZeroVector);
		Velocities.Add(NewVelocity());
		Particles->AddInstance(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(0.08f * Size)));
	}
}

void A__N__FxBurst::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Age += DeltaSeconds;
	if (StopIn >= 0.f)
	{
		StopIn -= DeltaSeconds;
		if (StopIn <= 0.f)
		{
			Destroy();
			return;
		}
	}
	if (bLoop && Age >= Lifetime)
	{
		Age = 0.f;  // loop_bound: the burst repeats until StopLoop
		for (int32 i = 0; i < Positions.Num(); ++i)
		{
			Positions[i] = FVector::ZeroVector;
			Velocities[i] = NewVelocity();
		}
	}
	else if (Age >= Lifetime)
	{
		Destroy();
		return;
	}
	const float Fade = StopIn >= 0.f ? FMath::Clamp(StopIn / FMath::Max(StopFade, 0.01f), 0.f, 1.f) : 1.f;
	const float Scale = 0.08f * Size * (1.f - Age / Lifetime) * Fade;
	for (int32 i = 0; i < Positions.Num(); ++i)
	{
		Velocities[i].Z -= 490.f * DeltaSeconds;
		Positions[i] += Velocities[i] * DeltaSeconds;
		Particles->UpdateInstanceTransform(i, FTransform(FQuat::Identity, Positions[i], FVector(Scale)), false, i == Positions.Num() - 1, true);
	}
}

FVector A__N__FxBurst::NewVelocity() const
{
	return FMath::VRand() * Speed * FMath::FRandRange(0.4f, 1.f) + FVector(0.f, 0.f, Speed * 0.3f);
}

void A__N__FxBurst::StopLoop(float FadeSeconds)
{
	StopFade = FMath::Clamp(FadeSeconds, 0.01f, 0.25f);
	StopIn = StopFade;
}
