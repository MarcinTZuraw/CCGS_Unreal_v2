#include "Misc/AutomationTest.h"
#include "GenreTppActionFeature.h"
#include "GenreTppActionComboComponent.h"
#include "GenreTppActionDummy.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-TPP_ACTION-07 Smoke: a 3-hit combo advances and damages a dummy. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreTppSmokeTest, "Genre.tpp_action.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreTppSmokeTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	AActor* Fighter = W.Spawn<AGenreTppActionDummy>(FVector::ZeroVector);
	Fighter->SetActorEnableCollision(false);
	AGenreTppActionDummy* Dummy = W.Spawn<AGenreTppActionDummy>(FVector(160.f, 0.f, 0.f));
	UGenreTppActionComboComponent* Combo = NewObject<UGenreTppActionComboComponent>(Fighter);
	Combo->RegisterComponent();
	W.Tick(2);
	const float Start = Dummy->Health;
	double T = 10.0;
	int32 Hits = 0;
	for (int32 Expected = 0; Expected < 3; ++Expected)
	{
		const int32 Step = Combo->TryAttack(false, T);
		TestEqual(FString::Printf(TEXT("combo step %d"), Expected), Step, Expected);
		Hits += Combo->StrikeTargets(Step, false);
		T += 0.5;  // inside the input window
	}
	TestEqual(TEXT("three hits landed"), Hits, 3);
	TestEqual(TEXT("damage of the 3-hit combo"), Start - Dummy->Health, Combo->DamageFor(0, false) + Combo->DamageFor(1, false) + Combo->DamageFor(2, false));
	TestEqual(TEXT("window expired: back to step 0"), Combo->TryAttack(false, T + 5.0), 0);
	TestTrue(TEXT("stamina spent"), Combo->GetStamina() < Combo->MaxStamina);
	TMap<FName, FText> Hud;
	Combo->GetHudValues(Hud);
	Hud.Add(TEXT("health"), FText::AsNumber(100));
	Hud.Add(TEXT("lock_on"), FText::FromString(TEXT("-")));
	F__N__GenreTestUtils::CheckHud(*this, UGenreTppActionFeature::StaticClass(), Hud);
	return true;
}

/** AC-TPP_ACTION-07 Dodge: invulnerable during the window, not after. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreTppDodgeTest, "Genre.tpp_action.Dodge", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreTppDodgeTest::RunTest(const FString& Parameters)
{
	UGenreTppActionComboComponent* C = NewObject<UGenreTppActionComboComponent>();
	TestFalse(TEXT("not invulnerable before"), C->IsInvulnerable(1.0));
	TestTrue(TEXT("dodge"), C->TryDodge(1.0));
	TestTrue(TEXT("invulnerable inside the window"), C->IsInvulnerable(1.0 + C->InvulnerableSeconds * 0.5));
	TestFalse(TEXT("vulnerable after the window"), C->IsInvulnerable(1.0 + C->InvulnerableSeconds + 0.01));
	TestEqual(TEXT("dodge costs stamina"), C->GetStamina(), C->MaxStamina - C->DodgeCost);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreTppInputTest, "Genre.tpp_action.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreTppInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreTppActionFeature::StaticClass(),
		{TEXT("IA_Move"), TEXT("IA_Look"), TEXT("IA_Jump"), TEXT("IA_Dodge"), TEXT("IA_LightAttack"), TEXT("IA_HeavyAttack"), TEXT("IA_Block"), TEXT("IA_LockOn")});
	return true;
}

#endif
