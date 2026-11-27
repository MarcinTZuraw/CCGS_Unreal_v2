#pragma once

#include "CoreMinimal.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/WorldSettings.h"

/** Transient game world for automation tests (genre components, traces against simple geometry). */
struct F__N__TestWorld
{
	UWorld* World = nullptr;
	FWorldContext* Context = nullptr;

	F__N__TestWorld()
	{
		// The default CreateWorld values turn physics simulation off and create no AI system for game worlds
		// (Engine/Source/Runtime/Engine/Private/World.cpp, UWorld::CreateWorld, same on 5.7.4 and 5.8.4); vehicles and
		// AI perception tests need both.
		const UWorld::InitializationValues IVS = UWorld::InitializationValues()
			.CreatePhysicsScene(true)
			.ShouldSimulatePhysics(true)
			.EnableTraceCollision(true)
			.CreateNavigation(false)
			.CreateAISystem(true);
		World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("CcgsTestWorld"), nullptr, true, ERHIFeatureLevel::Num, &IVS);
		if (GEngine && World)
		{
			Context = &GEngine->CreateNewWorldContext(EWorldType::Game);
			Context->SetCurrentWorld(World);
			World->InitializeActorsForPlay(FURL());
			World->BeginPlay();
			if (!World->HasBegunPlay() && World->GetWorldSettings())
			{
				World->GetWorldSettings()->NotifyBeginPlay();  // no GameMode in the test world: start actor BeginPlay/Tick directly
			}
		}
	}

	~F__N__TestWorld()
	{
		if (World)
		{
			if (World->HasBegunPlay())
			{
				World->EndPlay(EEndPlayReason::Quit);  // actors get EndPlay before CleanupWorld
			}
			if (GEngine)
			{
				GEngine->DestroyWorldContext(World);
			}
			World->DestroyWorld(false);
			World = nullptr;
		}
	}

	template <class T>
	T* Spawn(const FVector& Location = FVector::ZeroVector, const FRotator& Rotation = FRotator::ZeroRotator)
	{
		FActorSpawnParameters P;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		return World ? World->SpawnActor<T>(Location, Rotation, P) : nullptr;
	}

	/** Engine cube (100 cm) scaled to Size cm, blocking all channels. */
	AStaticMeshActor* Box(const FVector& Center, const FVector& Size)
	{
		AStaticMeshActor* A = Spawn<AStaticMeshActor>(Center);
		UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		if (A && Cube)
		{
			A->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
			A->GetStaticMeshComponent()->SetStaticMesh(Cube);
			A->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));
			A->SetActorScale3D(Size / 100.f);
		}
		return A;
	}

	void Tick(int32 Frames = 1, float Dt = 1.f / 60.f)
	{
		for (int32 i = 0; World && i < Frames; ++i)
		{
			// Each call is one engine frame. FTickTaskManager queues a tick function (StartPhysics/EndPhysics, actor and
			// component ticks such as the Chaos vehicle movement) at most once per GFrameCounter (TickTaskManager.cpp,
			// QueueTickFunction / TickVisitedGFrameCounter), and the automation test body runs inside a single editor
			// frame, so without advancing the counter only the first World->Tick steps physics and actors.
			++GFrameCounter;
			World->Tick(LEVELTICK_All, Dt);
		}
	}
};
