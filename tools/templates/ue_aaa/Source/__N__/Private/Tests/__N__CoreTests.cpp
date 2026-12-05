#include "Misc/AutomationTest.h"
#include "__N__Settings.h"
#include "__N__SaveGame.h"
#include "__N__SaveSubsystem.h"
#include "__N__FxSubsystem.h"
#include "__N__GameUserSettings.h"
#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Misc/PackageName.h"

#if WITH_DEV_AUTOMATION_TESTS

// Core tests know genres only through the CCGS Game settings (no genre names in the core module).

namespace CcgsCoreTests
{
	U__N__FxSubsystem* LoadedFx()
	{
		U__N__FxSubsystem* Fx = NewObject<U__N__FxSubsystem>(NewObject<UGameInstance>(GetTransientPackage()));  // ClassWithin GameInstance
		const U__N__Settings* S = U__N__Settings::Get();
		Fx->SetTables(Cast<UDataTable>(S->FxEvents.TryLoad()), Cast<UDataTable>(S->FxSlots.TryLoad()));
		return Fx;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(F__N__GenreSettingsTest, "__N__.Core.Genres",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F__N__GenreSettingsTest::RunTest(const FString& Parameters)
{
	const U__N__Settings* S = U__N__Settings::Get();
	TestTrue(TEXT("genres configured"), S->Genres.Num() > 0);
	TestEqual(TEXT("genre order lists every genre"), S->GenreOrder.Num(), S->Genres.Num());
	TestNotNull(TEXT("DefaultGenre is one of the genres"), S->FindGenre(S->DefaultGenre));
	for (const F__N__GenreEntry& G : S->Genres)
	{
		TestTrue(FString::Printf(TEXT("%s plugin name Genre*"), *G.Id.ToString()), G.Plugin.StartsWith(TEXT("Genre")));
		TestEqual(FString::Printf(TEXT("%s map in the plugin"), *G.Id.ToString()), G.Map.GetLongPackageName(),
			FString::Printf(TEXT("/%s/Maps/L_%s_Test"), *G.Plugin, *G.Plugin));
		TestTrue(FString::Printf(TEXT("%s map exists"), *G.Id.ToString()), FPackageName::DoesPackageExist(G.Map.GetLongPackageName()));
		TestTrue(FString::Printf(TEXT("%s experience exists"), *G.Id.ToString()), FPackageName::DoesPackageExist(G.Experience.GetLongPackageName()));
		TestFalse(FString::Printf(TEXT("%s display name"), *G.Id.ToString()), G.DisplayName.IsEmpty());
		TestTrue(FString::Printf(TEXT("%s in genre order"), *G.Id.ToString()), S->GenreOrder.Contains(G.Id));
	}
	TestTrue(TEXT("main menu map set"), S->MainMenuMap.IsValid());
	TestTrue(TEXT("surfaces of the effects spec"), S->Surfaces.Num() > 1);
	TestTrue(TEXT("default surface"), S->Surfaces.Contains(TEXT("default")));
	TestFalse(TEXT("licencja_nieznana never allowed in Shipping"), S->ShippingLicences.Contains(TEXT("licencja_nieznana")));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(F__N__SaveGameTest, "__N__.Core.SaveGame",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F__N__SaveGameTest::RunTest(const FString& Parameters)
{
	U__N__SaveGame* Save = NewObject<U__N__SaveGame>();
	TestTrue(TEXT("first score is a best"), Save->RecordScore(TEXT("g"), 10));
	TestFalse(TEXT("lower score is not"), Save->RecordScore(TEXT("g"), 5));
	TestTrue(TEXT("higher score is"), Save->RecordScore(TEXT("g"), 12));
	TestEqual(TEXT("best kept"), Save->GenreBestScore.FindRef(TEXT("g")), 12);
	// Blob round trip through the core save subsystem (the save game object itself as payload).
	U__N__SaveGame* Payload = NewObject<U__N__SaveGame>();
	Payload->Sessions = 7;
	TArray<uint8> Bytes;
	U__N__SaveSubsystem::WriteObject(Payload, Bytes);
	U__N__SaveGame* Back = NewObject<U__N__SaveGame>();
	U__N__SaveSubsystem::ReadObject(Back, Bytes);
	TestEqual(TEXT("SaveGame fields round-trip"), Back->Sessions, 7);
	TestTrue(TEXT("en supported"), U__N__GameUserSettings::IsSupportedCulture(TEXT("en")));
	TestFalse(TEXT("pl not shipped"), U__N__GameUserSettings::IsSupportedCulture(TEXT("pl")));
	TestFalse(TEXT("de not shipped"), U__N__GameUserSettings::IsSupportedCulture(TEXT("de")));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(F__N__FxPrecedenceTest, "__N__.Fx.Precedence",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F__N__FxPrecedenceTest::RunTest(const FString& Parameters)
{
	const TArray<FName> Order = {TEXT("a"), TEXT("b"), TEXT("c")};
	TestEqual(TEXT("primary first"), U__N__Settings::Precedence({TEXT("c"), TEXT("a")}, TEXT("c"), Order), TArray<FName>({TEXT("c"), TEXT("a")}));
	TestEqual(TEXT("primary not active: first in order"), U__N__Settings::Precedence({TEXT("c"), TEXT("b")}, TEXT("a"), Order), TArray<FName>({TEXT("b"), TEXT("c")}));
	TestEqual(TEXT("single"), U__N__Settings::Precedence({TEXT("b")}, TEXT("a"), Order), TArray<FName>({TEXT("b")}));
	return true;
}

/** AC-C12 for every genre combination: every event x surface of the union event set resolves to a slot with a VFX and an SFX. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(F__N__FxHybridsTest, "__N__.Fx.Hybrids",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F__N__FxHybridsTest::RunTest(const FString& Parameters)
{
	U__N__FxSubsystem* Fx = CcgsCoreTests::LoadedFx();
	const U__N__Settings* S = U__N__Settings::Get();
	if (!TestTrue(TEXT("effects tables loaded"), Fx->NumEvents() > 0 && Fx->NumSlots() > 0))
	{
		return false;
	}
	// hybrid_rules.verification of the spec: never all 2^n subsets; every set of 1-3 ids over genres + modifiers that
	// holds a genre, with every genre of the set as primary, plus a seeded sample of larger sets.
	const TArray<FName>& Order = S->GenreOrder;
	TArray<FName> Ids = Order;
	Ids.Append(S->ModifierOrder);
	TArray<TArray<FName>> Sets;
	const int32 N = Ids.Num();
	for (int32 a = 0; a < N; ++a)
	{
		Sets.Add({Ids[a]});
		for (int32 b = a + 1; b < N; ++b)
		{
			Sets.Add({Ids[a], Ids[b]});
			for (int32 c = b + 1; c < N; ++c)
			{
				Sets.Add({Ids[a], Ids[b], Ids[c]});
			}
		}
	}
	const int32 Exhaustive = Sets.Num();
	FRandomStream Rand(20261127);
	for (int32 k = 0; k < 300 && N > 3; ++k)
	{
		TArray<FName> Set;
		for (const FName Id : Ids)
		{
			if (Rand.FRand() < 0.5f) { Set.Add(Id); }
		}
		if (Set.Num() > 3) { Sets.Add(Set); }
	}
	int64 Resolved = 0, Failed = 0;
	int32 Checked = 0;
	for (int32 i = 0; i < Sets.Num(); ++i)
	{
		const TArray<FName>& Active = Sets[i];
		TArray<FName> Primaries;
		for (const FName Id : Active) { if (Order.Contains(Id)) { Primaries.Add(Id); } }
		if (Primaries.Num() == 0) { continue; }  // a set without a genre is invalid
		if (i >= Exhaustive) { Primaries = {Primaries[i % Primaries.Num()]}; }
		++Checked;
		for (const FName Primary : Primaries)
		{
			for (const FName E : Fx->EventSet(Active))
			{
				const F__N__FxEventDef* Def = Fx->FindEvent(E);
				TArray<FName> Surfs = {NAME_None};
				if (Def->bSurfaceDependent) { Surfs = S->Surfaces; }
				for (const FName Sf : Surfs)
				{
					const F__N__FxResult R = Fx->ResolveFor(Active, E, Sf, Primary);
					if (R.bFound && R.bVfx && R.bSfx && R.bInEventSet)
					{
						++Resolved;
					}
					else if (++Failed <= 20)
					{
						AddError(FString::Printf(TEXT("set %d (primary %s) event %s surface %s unresolved (slot %s)"), i, *Primary.ToString(), *E.ToString(), *Sf.ToString(), *R.Slot.ToString()));
					}
				}
			}
		}
	}
	AddInfo(FString::Printf(TEXT("combinations=%d resolved=%lld failed=%lld events=%d slots=%d genres=%d modifiers=%d"), Checked, Resolved, Failed, Fx->NumEvents(), Fx->NumSlots(), Order.Num(), S->ModifierOrder.Num()));
	TestEqual(TEXT("no unresolved slot"), Failed, (int64)0);
	// Unknown surface falls back to default; music of the primary genre only.
	const FName First = Order.Num() ? Order[0] : NAME_None;
	const F__N__FxResult R = Fx->ResolveFor({First}, TEXT("footstep"), TEXT("no_such_surface"));
	TestEqual(TEXT("unknown surface -> default slot"), R.Slot, FName(TEXT("footstep.default")));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(F__N__FxValidateTest, "__N__.Fx.Validate",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool F__N__FxValidateTest::RunTest(const FString& Parameters)
{
	U__N__FxSubsystem* Fx = CcgsCoreTests::LoadedFx();
	const TArray<FString> Problems = Fx->Validate(true);
	for (int32 i = 0; i < FMath::Min(Problems.Num(), 30); ++i)
	{
		AddError(Problems[i]);
	}
	TestEqual(TEXT("no effects problems"), Problems.Num(), 0);
	for (const FName E : Fx->AllEvents())
	{
		const F__N__FxEventDef* D = Fx->FindEvent(E);
		TestTrue(FString::Printf(TEXT("%s priority 0-100"), *E.ToString()), D->Priority >= 0 && D->Priority <= 100);
		TestFalse(FString::Printf(TEXT("%s has a concurrency class"), *E.ToString()), D->Concurrency.IsNone());
		TestFalse(FString::Printf(TEXT("%s has a bus"), *E.ToString()), D->Bus.IsNone());
	}
	AddInfo(FString::Printf(TEXT("events=%d slots=%d blocked_for_shipping=%d"), Fx->NumEvents(), Fx->NumSlots(), Fx->SlotsBlockedForShipping().Num()));
	return true;
}

#endif
