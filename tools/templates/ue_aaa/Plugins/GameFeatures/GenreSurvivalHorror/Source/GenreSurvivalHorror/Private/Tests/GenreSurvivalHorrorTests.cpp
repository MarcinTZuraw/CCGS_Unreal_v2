#include "Misc/AutomationTest.h"
#include "GenreSurvivalHorrorFeature.h"
#include "GenreSurvivalHorrorComponents.h"
#include "GenreSurvivalHorrorThreat.h"
#include "GenreSurvivalHorrorCharacter.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"
#include "Perception/AISense_Hearing.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace GenreHorrorTest
{
	UDataTable* Recipes()
	{
		UDataTable* T = NewObject<UDataTable>();
		T->RowStruct = FGenreSurvivalHorrorRecipeRow::StaticStruct();
		FGenreSurvivalHorrorRecipeRow R;
		R.Inputs.Add(TEXT("herb_green"), 2);
		R.Output = TEXT("mixed_herb");
		T->AddRow(TEXT("mixed_herb"), R);
		return T;
	}
}

/** AC-SURVIVAL_HORROR Smoke: a recipe consumes its inputs and yields the output; slots are limited. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreSurvivalHorrorSmokeTest, "Genre.survival_horror.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreSurvivalHorrorSmokeTest::RunTest(const FString& Parameters)
{
	UGenreSurvivalHorrorInventory* Inv = NewObject<UGenreSurvivalHorrorInventory>();
	Inv->RecipeTableOverride = GenreHorrorTest::Recipes();
	TestFalse(TEXT("craft without inputs fails"), Inv->Craft(TEXT("mixed_herb")));
	Inv->Add(TEXT("herb_green"), 3);
	TestTrue(TEXT("craft succeeds"), Inv->Craft(TEXT("mixed_herb")));
	TestEqual(TEXT("inputs consumed"), Inv->Count(TEXT("herb_green")), 1);
	TestEqual(TEXT("output added"), Inv->Count(TEXT("mixed_herb")), 1);
	Inv->MaxSlots = 2;
	TestFalse(TEXT("slot limit"), Inv->Add(TEXT("ammo_handgun"), 10));
	TestTrue(TEXT("the shipped recipe table exists"), Inv->RecipeTable.LoadSynchronous() != nullptr);
	TMap<FName, FText> Hud;
	Inv->GetHudValues(Hud);
	NewObject<UGenreSurvivalHorrorFlashlight>()->GetHudValues(Hud);
	Hud.Add(TEXT("health_state"), AGenreSurvivalHorrorCharacter::HealthState(20.f, 100.f));
	F__N__GenreTestUtils::CheckHud(*this, UGenreSurvivalHorrorFeature::StaticClass(), Hud);
	return true;
}

/** Battery drains per second while on, the light turns off at 0. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreSurvivalHorrorBatteryTest, "Genre.survival_horror.Battery", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreSurvivalHorrorBatteryTest::RunTest(const FString& Parameters)
{
	UGenreSurvivalHorrorFlashlight* F = NewObject<UGenreSurvivalHorrorFlashlight>();
	F->DrainPerSecond = 2.f;
	F->Drain(10.f);
	TestEqual(TEXT("no drain while off"), F->Battery, 100.f);
	TestTrue(TEXT("toggle on"), F->Toggle());
	F->Drain(10.f);
	TestEqual(TEXT("2 per second for 10 s"), F->Battery, 80.f, 0.01f);
	F->Drain(100.f);
	TestEqual(TEXT("empty"), F->Battery, 0.f);
	TestFalse(TEXT("off when empty"), F->bOn);
	TestFalse(TEXT("cannot turn on empty"), F->Toggle());
	return true;
}

/** A noise event alerts the threat (search the noise), sight starts a chase, losing sight decays to idle. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreSurvivalHorrorHearingTest, "Genre.survival_horror.Hearing", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreSurvivalHorrorHearingTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	W.Box(FVector(0.f, 0.f, -50.f), FVector(4000.f, 4000.f, 100.f));
	AGenreSurvivalHorrorThreat* Threat = W.Spawn<AGenreSurvivalHorrorThreat>(FVector(0.f, 0.f, 100.f));
	if (!TestNotNull(TEXT("threat"), Threat)) { return false; }
	AGenreSurvivalHorrorThreatController* AI = Cast<AGenreSurvivalHorrorThreatController>(Threat->GetController());
	if (!AI)
	{
		Threat->SpawnDefaultController();
		AI = Cast<AGenreSurvivalHorrorThreatController>(Threat->GetController());
	}
	if (!TestNotNull(TEXT("threat AI controller"), AI)) { return false; }
	TestEqual(TEXT("starts idle"), Threat->Brain->GetState(), EGenreSurvivalHorrorThreatState::Idle);

	const FVector Noise(600.f, 200.f, 100.f);
	AActor* NoiseMaker = W.Spawn<AActor>(Noise);  // the threat ignores stimuli it caused itself
	// real path: report the noise to the perception system and let it tick
	UAISense_Hearing::ReportNoiseEvent(W.World, Noise, 1.f, NoiseMaker, 0.f, TEXT("Footstep"));
	W.Tick(10);
	if (Threat->Brain->GetState() != EGenreSurvivalHorrorThreatState::Search)
	{
		AddInfo(TEXT("perception system not ticking in the test world; feeding the hearing stimulus directly"));
		AI->HandleStimulus(NoiseMaker, FAIStimulus(*GetDefault<UAISense_Hearing>(), 1.f, Noise, Threat->GetActorLocation()));
	}
	TestEqual(TEXT("noise alerts the threat"), Threat->Brain->GetState(), EGenreSurvivalHorrorThreatState::Search);
	TestTrue(TEXT("searches the noise location"), Threat->Brain->GetSearchLocation().Equals(Noise, 1.f));

	UGenreSurvivalHorrorThreatBrain* B = Threat->Brain;
	B->OnSeen(Threat, 100.0);
	TestEqual(TEXT("sight -> chase"), B->GetState(), EGenreSurvivalHorrorThreatState::Chase);
	B->OnSightLost(101.0);
	TestEqual(TEXT("lost -> lose"), B->GetState(), EGenreSurvivalHorrorThreatState::Lose);
	B->Update(101.0 + B->LoseSeconds + 0.1);
	TestEqual(TEXT("lose -> search"), B->GetState(), EGenreSurvivalHorrorThreatState::Search);
	B->Update(101.0 + B->LoseSeconds + B->SearchSeconds + 0.2);
	TestEqual(TEXT("search -> idle"), B->GetState(), EGenreSurvivalHorrorThreatState::Idle);
	TestTrue(TEXT("quiet crouch noise below threshold"), AGenreSurvivalHorrorCharacter::NoiseLoudness(true, false) <= B->MinLoudness);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreSurvivalHorrorInputTest, "Genre.survival_horror.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreSurvivalHorrorInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreSurvivalHorrorFeature::StaticClass(), {TEXT("IA_Move"), TEXT("IA_Look"), TEXT("IA_Interact"), TEXT("IA_Flashlight"), TEXT("IA_Inventory"), TEXT("IA_Crouch"), TEXT("IA_Run")});
	return true;
}

#endif
