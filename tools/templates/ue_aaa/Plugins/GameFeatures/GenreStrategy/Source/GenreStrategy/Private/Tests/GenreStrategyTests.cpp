#include "Misc/AutomationTest.h"
#include "GenreStrategyFeature.h"
#include "GenreStrategySelection.h"
#include "GenreStrategyUnit.h"
#include "GenreStrategyResourceComponent.h"
#include "GenreStrategyCameraPawn.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-STRATEGY-07 Smoke: box-select 3 units, move command, all reach the target. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreStrategySmokeTest, "Genre.strategy.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreStrategySmokeTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	TArray<AGenreStrategyUnit*> Units;
	for (int32 i = 0; i < 4; ++i)
	{
		Units.Add(W.Spawn<AGenreStrategyUnit>(FVector(i * 200.f, i < 3 ? 0.f : 3000.f, 100.f)));
	}
	// top-down projection: screen = world XY
	TArray<FVector2D> Screen;
	for (AGenreStrategyUnit* U : Units) { Screen.Add(FVector2D(U->GetActorLocation())); }
	const TArray<int32> In = UGenreStrategySelection::InRect(Screen, FVector2D(-100.f, -100.f), FVector2D(700.f, 100.f));
	TestEqual(TEXT("box selects 3 units"), In.Num(), 3);
	UGenreStrategySelection* S = W.World->GetSubsystem<UGenreStrategySelection>();
	if (!TestNotNull(TEXT("selection subsystem"), S)) { return false; }
	TArray<AGenreStrategyUnit*> Picked;
	for (const int32 i : In) { Picked.Add(Units[i]); }
	S->SelectMany(Picked);
	TestEqual(TEXT("3 selected"), S->NumSelected(), 3);
	TestEqual(TEXT("3 ordered"), S->CommandMove(FVector(2000.f, 1500.f, 100.f)), 3);
	for (int32 Step = 0; Step < 2000; ++Step)
	{
		bool bAll = true;
		for (AGenreStrategyUnit* U : Picked) { bAll &= U->StepDirect(1.f / 30.f); }
		if (bAll) { break; }
	}
	for (AGenreStrategyUnit* U : Picked)
	{
		TestTrue(*FString::Printf(TEXT("%s reached its formation slot"), *U->GetName()), U->HasArrived());
		TestTrue(*FString::Printf(TEXT("%s near the target"), *U->GetName()), FVector::Dist2D(U->GetActorLocation(), FVector(2000.f, 1500.f, 0.f)) < 400.f);
	}
	TestFalse(TEXT("unselected unit stays"), FVector::Dist2D(Units[3]->GetActorLocation(), FVector(600.f, 3000.f, 0.f)) > 1.f);
	// grid placement validation and map bounds
	TSet<FIntPoint> Occupied = {FIntPoint(1, 1)};
	const FIntRect Bounds(0, 0, 10, 10);
	TestTrue(TEXT("free cells"), UGenreStrategySelection::IsPlacementValid(FIntPoint(3, 3), FIntPoint(2, 2), Occupied, Bounds));
	TestFalse(TEXT("occupied cell"), UGenreStrategySelection::IsPlacementValid(FIntPoint(0, 0), FIntPoint(2, 2), Occupied, Bounds));
	TestFalse(TEXT("outside bounds"), UGenreStrategySelection::IsPlacementValid(FIntPoint(9, 9), FIntPoint(2, 2), Occupied, Bounds));
	const AGenreStrategyCameraPawn* Cdo = GetDefault<AGenreStrategyCameraPawn>();
	TestEqual(TEXT("camera clamped to the map bounds"), Cdo->ClampToBounds(FVector(99999.f, 0.f, 0.f)).X, Cdo->MapBounds.Max.X);
	TMap<FName, FText> Hud = {{TEXT("resources"), FText::AsNumber(0)}, {TEXT("selected"), FText::AsNumber(S->NumSelected())}, {TEXT("minimap"), FText::FromString(TEXT("[0, 0]"))}};
	F__N__GenreTestUtils::CheckHud(*this, UGenreStrategyFeature::StaticClass(), Hud);
	return true;
}

/** AC-STRATEGY-07 Gather: resource total increases per tick. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreStrategyGatherTest, "Genre.strategy.Gather", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreStrategyGatherTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	AActor* Node = W.Spawn<AGenreStrategyUnit>(FVector::ZeroVector);
	UGenreStrategyResourceComponent* R = NewObject<UGenreStrategyResourceComponent>(Node);
	R->RegisterComponent();
	UGenreStrategySelection* S = W.World->GetSubsystem<UGenreStrategySelection>();
	int32 Last = S->GetResources();
	for (int32 i = 0; i < 3; ++i)
	{
		TestEqual(*FString::Printf(TEXT("tick %d gathers"), i), R->Gather(R->GatherSeconds), R->AmountPerTick);
		TestTrue(*FString::Printf(TEXT("total increased at tick %d"), i), S->GetResources() > Last);
		Last = S->GetResources();
	}
	TestEqual(TEXT("total after 3 ticks"), S->GetResources(), 3 * R->AmountPerTick);
	TestEqual(TEXT("half a tick gathers nothing"), R->Gather(R->GatherSeconds * 0.5f), 0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreStrategyInputTest, "Genre.strategy.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreStrategyInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreStrategyFeature::StaticClass(),
		{TEXT("IA_CameraPan"), TEXT("IA_CameraZoom"), TEXT("IA_CameraRotate"), TEXT("IA_Select"), TEXT("IA_SelectBox"), TEXT("IA_Command"), TEXT("IA_Cancel")});
	return true;
}

#endif
