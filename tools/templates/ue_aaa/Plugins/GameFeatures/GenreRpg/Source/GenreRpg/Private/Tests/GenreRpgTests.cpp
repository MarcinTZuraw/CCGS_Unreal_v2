#include "Misc/AutomationTest.h"
#include "GenreRpgFeature.h"
#include "GenreRpgComponents.h"
#include "GenreRpgNpc.h"
#include "__N__SaveGame.h"
#include "__N__SaveSubsystem.h"
#include "__N__GenreTestUtils.h"
#include "Engine/DataTable.h"
#include "Kismet/GameplayStatics.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace GenreRpgTests
{
	UDataTable* Levels()
	{
		UDataTable* T = NewObject<UDataTable>();
		T->RowStruct = FGenreRpgLevelRow::StaticStruct();
		FGenreRpgLevelRow A; A.XpToNext = 100; A.MaxHealth = 100.f;
		FGenreRpgLevelRow B; B.XpToNext = 250; B.MaxHealth = 120.f;
		FGenreRpgLevelRow C; C.XpToNext = 500; C.MaxHealth = 150.f;
		T->AddRow(TEXT("1"), A);
		T->AddRow(TEXT("2"), B);
		T->AddRow(TEXT("3"), C);
		return T;
	}
	UDataTable* Items()
	{
		UDataTable* T = NewObject<UDataTable>();
		T->RowStruct = FGenreRpgItemRow::StaticStruct();
		FGenreRpgItemRow Sword; Sword.Slot = TEXT("weapon"); Sword.Value = 10;
		FGenreRpgItemRow Herb; Herb.Value = 1;
		T->AddRow(TEXT("old_blade"), Sword);
		T->AddRow(TEXT("herb"), Herb);
		return T;
	}
}

/** AC-RPG-07 Smoke: XP reaches the threshold and levels up from the data table. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRpgSmokeTest, "Genre.rpg.Smoke", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRpgSmokeTest::RunTest(const FString& Parameters)
{
	UGenreRpgStatsComponent* S = NewObject<UGenreRpgStatsComponent>();
	S->LevelTableOverride = GenreRpgTests::Levels();
	TestEqual(TEXT("threshold from the table"), S->XpToNext(), 100);
	TestEqual(TEXT("below the threshold: no level"), S->AddXp(99), 0);
	TestEqual(TEXT("threshold reached: level up"), S->AddXp(1), 1);
	TestEqual(TEXT("level 2"), S->Level, 2);
	TestEqual(TEXT("next threshold from row 2"), S->XpToNext(), 250);
	TestEqual(TEXT("max health from the table"), S->MaxHealth, 120.f);
	TestEqual(TEXT("GAS-ready names"), UGenreRpgStatsComponent::AttrXP, FName(TEXT("XP")));
	TestFalse(TEXT("NPC string-table line"), GetDefault<AGenreRpgNpc>()->GetLine(false).IsEmpty());
	UGenreRpgQuestComponent* Q = NewObject<UGenreRpgQuestComponent>();
	Q->Start(TEXT("old_blade"));
	TMap<FName, FText> Hud;
	S->GetHudValues(Hud);
	Q->GetHudValues(Hud);
	Hud.Add(TEXT("dialogue"), FText::FromString(TEXT("-")));
	F__N__GenreTestUtils::CheckHud(*this, UGenreRpgFeature::StaticClass(), Hud);
	return true;
}

/** AC-RPG-07 Inventory: add / remove / equip with data-table items. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRpgInventoryTest, "Genre.rpg.Inventory", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRpgInventoryTest::RunTest(const FString& Parameters)
{
	UGenreRpgInventoryComponent* I = NewObject<UGenreRpgInventoryComponent>();
	I->ItemTableOverride = GenreRpgTests::Items();
	TestTrue(TEXT("add a table item"), I->Add(TEXT("old_blade")));
	TestFalse(TEXT("unknown item refused"), I->Add(TEXT("no_such_item")));
	TestTrue(TEXT("add herb"), I->Add(TEXT("herb")));
	TestTrue(TEXT("equip the blade"), I->Equip(TEXT("old_blade")));
	TestEqual(TEXT("weapon slot"), I->EquippedIn(TEXT("weapon")), FName(TEXT("old_blade")));
	TestFalse(TEXT("herb not equippable"), I->Equip(TEXT("herb")));
	TestTrue(TEXT("remove the blade"), I->Remove(TEXT("old_blade")));
	TestTrue(TEXT("unequipped when removed"), I->EquippedIn(TEXT("weapon")).IsNone());
	TestEqual(TEXT("herb left"), I->Count(TEXT("herb")), 1);
	return true;
}

/** AC-RPG-07 Save: stats and quest state round-trip through the core save subsystem. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRpgSaveTest, "Genre.rpg.Save", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRpgSaveTest::RunTest(const FString& Parameters)
{
	const FString Slot = TEXT("ccgs_test_genre_rpg");
	UGenreRpgStatsComponent* S = NewObject<UGenreRpgStatsComponent>();
	S->LevelTableOverride = GenreRpgTests::Levels();
	S->AddXp(130);
	UGenreRpgQuestComponent* Q = NewObject<UGenreRpgQuestComponent>();
	Q->Start(TEXT("old_blade"));
	U__N__SaveGame* Save = Cast<U__N__SaveGame>(UGameplayStatics::CreateSaveGameObject(U__N__SaveGame::StaticClass()));
	TestTrue(TEXT("save stats"), U__N__SaveSubsystem::SaveObject(Save, TEXT("rpg_stats"), S, Slot));
	TestTrue(TEXT("save quests"), U__N__SaveSubsystem::SaveObject(Save, TEXT("rpg_quests"), Q, Slot));
	UGenreRpgStatsComponent* S2 = NewObject<UGenreRpgStatsComponent>();
	UGenreRpgQuestComponent* Q2 = NewObject<UGenreRpgQuestComponent>();
	TestTrue(TEXT("load stats"), U__N__SaveSubsystem::LoadObject(TEXT("rpg_stats"), S2, Slot));
	TestTrue(TEXT("load quests"), U__N__SaveSubsystem::LoadObject(TEXT("rpg_quests"), Q2, Slot));
	TestEqual(TEXT("level restored"), S2->Level, 2);
	TestEqual(TEXT("xp restored"), S2->XP, 30);
	TestEqual(TEXT("quest state restored"), (int32)Q2->StateOf(TEXT("old_blade")), (int32)EGenreRpgQuestState::Active);
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGenreRpgInputTest, "Genre.rpg.Input", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FGenreRpgInputTest::RunTest(const FString& Parameters)
{
	F__N__GenreTestUtils::CheckInput(*this, UGenreRpgFeature::StaticClass(),
		{TEXT("IA_Move"), TEXT("IA_Look"), TEXT("IA_Interact"), TEXT("IA_Inventory"), TEXT("IA_QuestLog"), TEXT("IA_Pause")});
	return true;
}

#endif
