#include "Misc/AutomationTest.h"
#include "GenrePlatformerFeature.h"
#include "GenrePlatformerCharacter.h"
#include "GenrePlatformerActors.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-PLATFORMER-07 Smoke: jump allowed inside the coyote window, refused after it (plus the jump buffer). */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenrePlatformerSmokeTest, "Genre.platformer.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenrePlatformerSmokeTest::RunTest(const FString& Parameters)
{
	const float C = GetDefault<AGenrePlatformerCharacter>()->CoyoteSeconds;
	TestTrue(TEXT("on the ground"), AGenrePlatformerCharacter::CanCoyoteJump(true, false, 10.0, 0.0, C));
	TestTrue(TEXT("inside the coyote window"), AGenrePlatformerCharacter::CanCoyoteJump(false, false, 10.0 + C * 0.5, 10.0, C));
	TestFalse(TEXT("after the coyote window"), AGenrePlatformerCharacter::CanCoyoteJump(false, false, 10.0 + C + 0.05, 10.0, C));
	TestFalse(TEXT("no coyote after a real jump"), AGenrePlatformerCharacter::CanCoyoteJump(false, true, 10.0 + C * 0.5, 10.0, C));
	TestTrue(TEXT("buffered press before landing"), AGenrePlatformerCharacter::BufferedJump(5.0, 5.08, 0.12f));
	TestFalse(TEXT("press too early"), AGenrePlatformerCharacter::BufferedJump(5.0, 5.3, 0.12f));
	const AGenrePlatformerCharacter* Cdo = GetDefault<AGenrePlatformerCharacter>();
	TestTrue(TEXT("variable jump height"), Cdo->JumpMaxHoldTime > 0.f);
	TestEqual(TEXT("double jump"), Cdo->JumpMaxCount, 2);
	TMap<FName, FText> Hud;
	NewObject<UGenrePlatformerCheckpointComponent>()->GetHudValues(Hud);
	F__N__GenreTestUtils::CheckHud(*this, UGenrePlatformerFeature::StaticClass(), Hud);
	return true;
}

/** AC-PLATFORMER-07 Checkpoint: respawn at the last checkpoint. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenrePlatformerCheckpointTest, "Genre.platformer.Checkpoint", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenrePlatformerCheckpointTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	AActor* Player = W.Spawn<AGenrePlatformerCollectible>(FVector::ZeroVector);
	Player->SetActorEnableCollision(false);
	UGenrePlatformerCheckpointComponent* C = NewObject<UGenrePlatformerCheckpointComponent>(Player);
	C->RegisterComponent();
	C->SetCheckpoint(FTransform(FVector(400.f, 0.f, 100.f)));
	C->SetCheckpoint(FTransform(FVector(1200.f, 0.f, 300.f)));
	Player->SetActorLocation(FVector(1500.f, 0.f, -800.f));
	const int32 Lives = C->Lives;
	C->Kill();
	TestTrue(TEXT("respawned at the last checkpoint"), Player->GetActorLocation().Equals(FVector(1200.f, 0.f, 300.f), 1.f));
	TestEqual(TEXT("a life lost"), C->Lives, Lives - 1);
	C->AddCollectible(3);
	TestEqual(TEXT("collectibles counted"), C->Collectibles, 3);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenrePlatformerInputTest, "Genre.platformer.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenrePlatformerInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenrePlatformerFeature::StaticClass(), {TEXT("IA_Move"), TEXT("IA_Jump"), TEXT("IA_Dash"), TEXT("IA_Pause")});
	return true;
}

#endif
