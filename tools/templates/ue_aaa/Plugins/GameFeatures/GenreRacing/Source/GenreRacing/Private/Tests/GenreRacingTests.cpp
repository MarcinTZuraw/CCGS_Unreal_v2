#include "PhysicsEngine/PhysicsAsset.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Misc/AutomationTest.h"
#include "Misc/PackageName.h"
#include "GenreRacingFeature.h"
#include "GenreRacingRace.h"
#include "GenreRacingVehicle.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-RACING-07 Smoke: checkpoints out of order do not count; a full ordered lap completes. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRacingSmokeTest, "Genre.racing.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRacingSmokeTest::RunTest(const FString& Parameters)
{
	UGenreRacingRace* R = NewObject<UGenreRacingRace>();
	R->Setup(3, 2, 0.0, 3.f);
	TestEqual(TEXT("countdown first"), (int32)R->GetState(), (int32)EGenreRacingState::Countdown);
	TestFalse(TEXT("no checkpoint during the countdown"), R->PassCheckpoint(0, 1.0));
	R->Update(3.1);
	TestEqual(TEXT("racing after the countdown"), (int32)R->GetState(), (int32)EGenreRacingState::Racing);
	TestFalse(TEXT("out of order: 1 before 0"), R->PassCheckpoint(1, 4.0));
	TestFalse(TEXT("out of order: 2 before 0"), R->PassCheckpoint(2, 4.0));
	TestEqual(TEXT("still waiting for 0"), R->GetNext(), 0);
	TestTrue(TEXT("0"), R->PassCheckpoint(0, 5.0));
	TestFalse(TEXT("0 again does not count"), R->PassCheckpoint(0, 5.5));
	TestTrue(TEXT("1"), R->PassCheckpoint(1, 6.0));
	TestTrue(TEXT("2 completes the lap"), R->PassCheckpoint(2, 7.0));
	TestEqual(TEXT("one lap time"), R->GetLapTimes().Num(), 1);
	TestTrue(TEXT("lap time measured from the start"), FMath::IsNearlyEqual(R->GetLapTimes()[0], 7.0 - 3.1, 0.01));
	TestEqual(TEXT("lap 2 of 2"), R->GetLap(), 2);
	R->PassCheckpoint(0, 8.0); R->PassCheckpoint(1, 9.0); R->PassCheckpoint(2, 10.0);
	TestEqual(TEXT("finished after the last lap"), (int32)R->GetState(), (int32)EGenreRacingState::Finished);
	TMap<FName, FText> Hud = {{TEXT("speed"), FText::AsNumber(0)}, {TEXT("lap"), FText::FromString(TEXT("2/2"))}, {TEXT("lap_time"), FText::FromString(TEXT("0.00 s"))}, {TEXT("race"), FText::FromString(TEXT("finished"))}};
	F__N__GenreTestUtils::CheckHud(*this, UGenreRacingFeature::StaticClass(), Hud);
	return true;
}

/** AC-RACING-07 Vehicle: throttle input moves the vehicle forward (Chaos wheeled vehicle, 4 wheels). */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRacingVehicleTest, "Genre.racing.Vehicle", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRacingVehicleTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	// without the imported car mesh Chaos has no wheel bones and raises an ensure; stop with a clear message instead
	if (!TestTrue(TEXT("vehicle mesh imported (run Scripts/ccgs_aaa_setup.py first)"), FPackageName::DoesPackageExist(TEXT("/GenreRacing/Vehicle/SK_GenreRacingCar"))))
	{
		return false;
	}
	W.Box(FVector(0.f, 0.f, -50.f), FVector(20000.f, 20000.f, 100.f));
	AGenreRacingVehicle* Car = W.Spawn<AGenreRacingVehicle>(FVector(0.f, 0.f, 80.f));
	if (!TestNotNull(TEXT("vehicle"), Car)) { return false; }
	TestTrue(TEXT("vehicle mesh present"), Car->GetMesh()->GetSkeletalMeshAsset() != nullptr);
	TestEqual(TEXT("4 wheels"), CastChecked<UChaosWheeledVehicleMovementComponent>(Car->GetVehicleMovement())->WheelSetups.Num(), 4);
	Car->GetVehicleMovement()->SetRequiresControllerForInputs(false);  // no PlayerController in the test world
	const float Z0 = Car->GetActorLocation().Z;
	AStaticMeshActor* Drop = W.Box(FVector(3000.f, 3000.f, 1000.f), FVector(50.f, 50.f, 50.f));  // diag: does physics step?
	if (Drop) { Drop->GetStaticMeshComponent()->SetSimulatePhysics(true); }
	W.Tick(30);  // settle on the suspension
	const FVector Start = Car->GetActorLocation();
	USkeletalMeshComponent* Mesh = Car->GetMesh();
	AddInfo(FString::Printf(TEXT("diag: drop cube z 1000 -> %.1f after 30 frames (free fall ~877); car velocity %s; world time %.2f s"),
		Drop ? Drop->GetActorLocation().Z : -1.f, *Mesh->GetPhysicsLinearVelocity().ToString(), W.World->GetTimeSeconds()));
	AddInfo(FString::Printf(TEXT("diag: z %.1f -> %.1f after settle; simulating=%d bodies=%d physics_asset=%s world_sim=%d phys_scene=%d"),
		Z0, Start.Z, Mesh->IsSimulatingPhysics() ? 1 : 0, Mesh->Bodies.Num(),
		Mesh->GetPhysicsAsset() ? *Mesh->GetPhysicsAsset()->GetName() : TEXT("none"),
		W.World->bShouldSimulatePhysics ? 1 : 0, W.World->GetPhysicsScene() != nullptr ? 1 : 0));
	for (int32 i = 0; i < 180; ++i)
	{
		Car->SetThrottle(1.f);
		W.Tick(1);
	}
	const FVector Moved = Car->GetActorLocation() - Start;
	AddInfo(FString::Printf(TEXT("moved %.1f cm forward, %.1f km/h"), FVector::DotProduct(Moved, Car->GetActorForwardVector()), Car->GetSpeedKmh()));
	AddInfo(FString::Printf(TEXT("diag: throttle_input=%.2f forward_speed=%.1f z=%.1f"), Car->GetVehicleMovement()->GetThrottleInput(),
		Car->GetVehicleMovement()->GetForwardSpeed(), Car->GetActorLocation().Z));
	TestTrue(TEXT("throttle moves the vehicle forward"), FVector::DotProduct(Moved, Car->GetActorForwardVector()) > 100.f);
	Car->ToggleCamera();
	TestFalse(TEXT("bumper camera after toggle"), Car->IsChaseCamera());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRacingInputTest, "Genre.racing.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRacingInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreRacingFeature::StaticClass(),
		{TEXT("IA_Throttle"), TEXT("IA_Brake"), TEXT("IA_Steer"), TEXT("IA_Handbrake"), TEXT("IA_ResetVehicle"), TEXT("IA_CameraToggle")});
	return true;
}

#endif
