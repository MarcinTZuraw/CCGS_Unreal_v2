#include "Misc/AutomationTest.h"
#include "GenreActionAdventureFeature.h"
#include "GenreActionAdventureActors.h"
#include "GenreActionAdventureCharacter.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-ACTION_ADVENTURE-07 Smoke: the gate opens only with the ability tag (granted by the shrine). */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreActionAdventureSmokeTest, "Genre.action_adventure.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreActionAdventureSmokeTest::RunTest(const FString& Parameters)
{
	const FGameplayTag Tag = TAG_GenreActionAdventure_Ability_Gate;
	TestTrue(TEXT("native tag registered"), Tag.IsValid());
	FGameplayTagContainer None;
	FGameplayTagContainer With;
	With.AddTag(Tag);
	TestFalse(TEXT("no tag -> closed"), AGenreActionAdventureGate::CanOpen(None, Tag));
	TestTrue(TEXT("tag -> open"), AGenreActionAdventureGate::CanOpen(With, Tag));

	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	AGenreActionAdventureGate* Gate = W.Spawn<AGenreActionAdventureGate>(FVector(300.f, 0.f, 150.f));
	AGenreActionAdventureShrine* Shrine = W.Spawn<AGenreActionAdventureShrine>(FVector(-300.f, 0.f, 50.f));
	AGenreActionAdventureCharacter* Hero = W.Spawn<AGenreActionAdventureCharacter>(FVector(0.f, 0.f, 100.f));
	if (!TestNotNull(TEXT("actors"), Gate) || !Shrine || !Hero) { return false; }
	Gate->Interact(Hero);
	TestFalse(TEXT("gate stays closed without the ability"), Gate->IsOpen());
	Shrine->Interact(Hero);
	TestTrue(TEXT("shrine grants the ability"), Hero->GetAbilities()->Has(Tag));
	Gate->Interact(Hero);
	TestTrue(TEXT("gate opens with the ability"), Gate->IsOpen());

	float ArmE, ArmT, ArmC; FVector OffE, OffT, OffC;
	AGenreActionAdventureCharacter::CameraFor(EGenreActionAdventureCameraContext::Explore, ArmE, OffE);
	AGenreActionAdventureCharacter::CameraFor(EGenreActionAdventureCameraContext::Traversal, ArmT, OffT);
	AGenreActionAdventureCharacter::CameraFor(EGenreActionAdventureCameraContext::Combat, ArmC, OffC);
	TestTrue(TEXT("context camera offsets differ"), ArmE != ArmT && ArmE != ArmC && !OffT.Equals(OffC));

	TMap<FName, FText> Hud;
	Hero->GetHudValues(Hud);
	Hud.FindOrAdd(TEXT("health")) = FText::AsNumber(100);
	F__N__GenreTestUtils::CheckHud(*this, UGenreActionAdventureFeature::StaticClass(), Hud);
	return true;
}

/** Mantle: a ledge is found on the test geometry (low wall -> mantle, tall wall -> climb, nothing -> none). */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreActionAdventureMantleTest, "Genre.action_adventure.Mantle", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreActionAdventureMantleTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	W.Box(FVector(0.f, 0.f, -50.f), FVector(4000.f, 4000.f, 100.f));
	W.Box(FVector(200.f, 0.f, 70.f), FVector(100.f, 400.f, 140.f));      // low wall, top at z=140
	W.Box(FVector(200.f, 1000.f, 300.f), FVector(100.f, 400.f, 600.f));  // tall wall, top at z=600
	W.Tick(1);

	const FGenreActionAdventureLedge Low = AGenreActionAdventureCharacter::FindLedge(W.World, FVector(100.f, 0.f, 0.f), FVector::ForwardVector, nullptr);
	TestTrue(TEXT("low wall: ledge found"), Low.bFound);
	TestTrue(TEXT("low wall: mantle"), Low.bMantle);
	TestEqual(TEXT("low wall: top height"), Low.Height, 140.f, 2.f);

	const FGenreActionAdventureLedge Tall = AGenreActionAdventureCharacter::FindLedge(W.World, FVector(100.f, 1000.f, 0.f), FVector::ForwardVector, nullptr);
	TestTrue(TEXT("tall wall: found"), Tall.bFound);
	TestFalse(TEXT("tall wall: climb, not mantle"), Tall.bMantle);
	TestEqual(TEXT("tall wall: top height"), Tall.Height, 600.f, 2.f);

	const FGenreActionAdventureLedge Open = AGenreActionAdventureCharacter::FindLedge(W.World, FVector(-1000.f, 0.f, 0.f), FVector::BackwardVector, nullptr);
	TestFalse(TEXT("open ground: nothing"), Open.bFound);
	return true;
}

/** Puzzle: the switch toggles the door (state both ways). */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreActionAdventurePuzzleTest, "Genre.action_adventure.Puzzle", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreActionAdventurePuzzleTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	AGenreActionAdventureDoor* Door = W.Spawn<AGenreActionAdventureDoor>(FVector(500.f, 0.f, 150.f));
	AGenreActionAdventureSwitch* Lever = W.Spawn<AGenreActionAdventureSwitch>(FVector(0.f, 0.f, 50.f));
	if (!TestNotNull(TEXT("actors"), Door) || !Lever) { return false; }
	Lever->Doors.Add(Door);
	TestFalse(TEXT("door starts closed"), Door->IsOpen());
	Lever->Interact(nullptr);
	TestTrue(TEXT("switch on"), Lever->IsOn());
	TestTrue(TEXT("door open"), Door->IsOpen());
	TestFalse(TEXT("open door does not block"), Door->GetActorEnableCollision());
	Lever->Toggle();
	TestFalse(TEXT("switch off"), Lever->IsOn());
	TestFalse(TEXT("door closed again"), Door->IsOpen());
	TestTrue(TEXT("door back in place"), Door->GetActorLocation().Equals(FVector(500.f, 0.f, 150.f), 1.f));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreActionAdventureInputTest, "Genre.action_adventure.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreActionAdventureInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreActionAdventureFeature::StaticClass(), {TEXT("IA_Move"), TEXT("IA_Look"), TEXT("IA_Jump"), TEXT("IA_Interact"), TEXT("IA_Attack"), TEXT("IA_Traverse"), TEXT("IA_UseAbility")});
	return true;
}

#endif
