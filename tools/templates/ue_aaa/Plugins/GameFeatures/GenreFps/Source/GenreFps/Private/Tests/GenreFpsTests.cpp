#include "Misc/AutomationTest.h"
#include "GenreFpsCharacter.h"
#include "GenreFpsFeature.h"
#include "GenreFpsTargetDummy.h"
#include "GenreFpsWeaponComponent.h"
#include "__N__GenreTestUtils.h"
#include "__N__TestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

/** AC-FPS-07 Smoke: fire at the dummy -> damage applied, ammo decremented; HUD shows crosshair, ammo, hit marker. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreFpsSmokeTest, "Genre.fps.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreFpsSmokeTest::RunTest(const FString& Parameters)
{
	F__N__TestWorld W;
	if (!TestNotNull(TEXT("test world"), W.World)) { return false; }
	AGenreFpsTargetDummy* Dummy = W.Spawn<AGenreFpsTargetDummy>(FVector(500.f, 0.f, 0.f));
	AActor* Shooter = W.Spawn<AGenreFpsTargetDummy>(FVector(-500.f, 0.f, 0.f));
	UGenreFpsWeaponComponent* Weapon = NewObject<UGenreFpsWeaponComponent>(Shooter);
	Weapon->RegisterComponent();
	W.Tick(2);
	const float Before = Dummy->Health;
	FHitResult Hit;
	TestTrue(TEXT("shot fired"), Weapon->FireOnce(FVector(-300.f, 0.f, 0.f), FVector::ForwardVector, Shooter, Hit));
	TestEqual(TEXT("hit the dummy"), Hit.GetActor(), (AActor*)Dummy);
	TestTrue(TEXT("damage applied"), Dummy->Health < Before);
	TestEqual(TEXT("ammo decremented"), Weapon->GetAmmo(), Weapon->MagazineSize - 1);
	TestTrue(TEXT("hit marker"), Weapon->HitMarkerActive());
	TMap<FName, FText> Hud;
	Weapon->GetHudValues(Hud);
	Hud.Add(TEXT("health"), FText::AsNumber(100));
	F__N__GenreTestUtils::CheckHud(*this, UGenreFpsFeature::StaticClass(), Hud);
	// empty magazine -> dry fire, reload refills from the reserve
	while (Weapon->GetAmmo() > 0) { Weapon->FireOnce(FVector(-300.f, 0.f, 0.f), FVector::UpVector, Shooter, Hit); }
	TestFalse(TEXT("dry fire when empty"), Weapon->FireOnce(FVector::ZeroVector, FVector::UpVector, Shooter, Hit));
	Weapon->StartReload();
	Weapon->FinishReload();
	TestEqual(TEXT("reloaded"), Weapon->GetAmmo(), Weapon->MagazineSize);
	// ADS lowers the FOV via the curve
	const AGenreFpsCharacter* Cdo = GetDefault<AGenreFpsCharacter>();
	TestTrue(TEXT("ADS lowers FOV"), Cdo->FovForAlpha(1.f) < Cdo->FovForAlpha(0.f));
	return true;
}

/** AC-FPS-07 FireRate: shots per second equal at 30 and 120 FPS step sizes. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreFpsFireRateTest, "Genre.fps.FireRate", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreFpsFireRateTest::RunTest(const FString& Parameters)
{
	auto ShotsIn = [](int32 Fps, float Seconds)
	{
		UGenreFpsWeaponComponent* W = NewObject<UGenreFpsWeaponComponent>();
		W->SetTrigger(true);
		int32 Shots = 0;
		const int32 Steps = FMath::RoundToInt(Seconds * Fps);
		for (int32 i = 0; i < Steps; ++i) { Shots += W->AdvanceClock(1.f / Fps); }
		return Shots;
	};
	for (const float Seconds : {1.f, 2.5f, 3.f})
	{
		const int32 A = ShotsIn(30, Seconds), B = ShotsIn(120, Seconds), C = ShotsIn(60, Seconds);
		TestEqual(FString::Printf(TEXT("%.1f s: 30 FPS == 120 FPS"), Seconds), A, B);
		TestEqual(FString::Printf(TEXT("%.1f s: 60 FPS == 120 FPS"), Seconds), C, B);
		TestTrue(FString::Printf(TEXT("%.1f s: about 10 rounds per second"), Seconds), FMath::Abs(B - int32(Seconds * 10.f)) <= 1);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreFpsInputTest, "Genre.fps.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreFpsInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreFpsFeature::StaticClass(),
		{TEXT("IA_Move"), TEXT("IA_Look"), TEXT("IA_Jump"), TEXT("IA_Crouch"), TEXT("IA_Sprint"), TEXT("IA_Fire"), TEXT("IA_Aim"), TEXT("IA_Reload"), TEXT("IA_Interact")});
	return true;
}

#endif
