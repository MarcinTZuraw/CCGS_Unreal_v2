#!/usr/bin/env python3
"""The vendored UnrealClaude pin stays 5.7.0 and does not move the project pin."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import governance as G  # noqa: E402
import install_unrealclaude as U  # noqa: E402


class UnrealClaudeTests(unittest.TestCase):
    def test_check_passes_and_declares_57(self):
        code = U.main(["--check"])
        self.assertEqual(code, 0)
        pin = U.load_json(U.PIN_PATH)
        uplugin = U.load_json(U.UPLUGIN)
        self.assertEqual(uplugin["EngineVersion"], "5.7.0")
        self.assertEqual(uplugin["VersionName"], "1.5.1")
        self.assertEqual(pin["commit"], "1f978379f0ff9d3af2b3e4032131cc003fa04dcb")
        self.assertEqual(pin["bridge"]["commit"], "e7c96c617143f43070d47e41d3783a449d2519a4")

    def test_project_pins_stay_574_and_584(self):
        # Owner decision 2026-11-16: both engines fully supported, UE 5.7.4 and UE 5.8.4.
        version = (ROOT / "docs" / "engine-reference" / "unreal" / "VERSION.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        for pin in ("Unreal Engine **5.7.4**", "Unreal Engine **5.8.4**"):
            self.assertIn(pin, version)
            self.assertIn(pin, truth)
        self.assertIn("5.7.0", truth)
        self.assertIn("nie zmienia pinu", truth)
        rc, msg = G.truth_check(ROOT)
        self.assertEqual(rc, 0, msg)

    def test_script_consent_stays_off(self):
        settings = U.SETTINGS.read_text(encoding="utf-8")
        router = U.ROUTER.read_text(encoding="utf-8")
        self.assertIn("bAutoApproveScripts = false", settings)
        self.assertIn('"execute_script"', router)
        self.assertIn('"run_console_command"', router)

    def test_geopogo_stays_uninstalled(self):
        note = (ROOT / "docs" / "GEOPOGO.md").read_text(encoding="utf-8")
        gap = (ROOT / "production" / "gaps" / "GAP-003-geopogo-kompatybilnosc.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowane", note)
        self.assertIn("5.3", note)
        self.assertIn("Win64", note)
        self.assertIn("status: open", gap)
        self.assertFalse((ROOT / "Plugins" / "OSMLoader").exists())

    def test_unrealmcp_stays_out(self):
        note = (ROOT / "docs" / "UNREALMCP.md").read_text(encoding="utf-8")
        gap = (ROOT / "production" / "gaps" / "GAP-005-unrealmcp.md").read_text(encoding="utf-8")
        mcp = (ROOT / ".mcp.json").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowane", note)
        self.assertIn("5.7", note)
        self.assertIn("unrealmcp", note)
        self.assertIn("execute_python", note)
        self.assertIn("status: open", gap)
        self.assertNotIn("unrealmcp", mcp)
        self.assertNotIn("55557", mcp)
        self.assertFalse((ROOT / "Plugins" / "UnrealMCP").exists())

    def test_gas_catalog_stays_out(self):
        note = (ROOT / "docs" / "GAS-POLECENIA.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("GameplayAbilities", note)
        self.assertIn("5.8", note)
        self.assertIn("SetBaseAttributeValueFromReplication", note)
        self.assertIn("nie jest zainstalowany", truth)
        self.assertNotIn("AS_Character", truth)
        self.assertFalse((ROOT / "Content" / "GAS").exists())

    def test_blueprint_catalog_stays_out(self):
        note = (ROOT / "docs" / "BLUEPRINT-POLECENIA.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("UserDefinedStruct", note)
        self.assertIn("5.8", note)
        self.assertIn("Katalog planu Blueprint", truth)
        self.assertNotIn("BP_Spawner", truth)
        self.assertNotIn("S_Loot", truth)
        self.assertNotIn("E_MoveMode", truth)
        self.assertFalse((ROOT / "Content" / "Blueprints").exists())
        self.assertFalse((ROOT / "Content" / "Data").exists())
        self.assertFalse((ROOT / "Content" / "UI").exists())

    def test_editor_catalog_stays_out(self):
        note = (ROOT / "docs" / "EDYTOR-POLECENIA.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("Niagara", note)
        self.assertIn("MetaSound", note)
        self.assertIn("Control Rig", note)
        self.assertIn("5.8", note)
        self.assertIn("Katalog edytora", truth)
        self.assertIn("audio-director", truth)
        for name in ("M_Glow", "NS_Sparks", "ABP_Hero", "SC_Footstep", "BP_Door"):
            self.assertNotIn(name, truth)
        for folder in ("Materials", "VFX", "Anims", "Audio", "Characters", "FX", "Rigs"):
            self.assertFalse((ROOT / "Content" / folder).exists())

    def test_world_data_catalog_stays_out(self):
        note = (ROOT / "docs" / "SWIAT-DANE.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("Mutable", note)
        self.assertIn("UUIComponent", note)
        self.assertIn("GrowthCycles", note)
        self.assertIn("5.8", note)
        self.assertIn("Katalog świata i danych", truth)
        for name in ("CO_Hero", "PV_Oak", "River_Main", "IA_Jump", "DT_Items", "WBP_Menu"):
            self.assertNotIn(name, truth)
        for folder in ("Chars", "Wardrobe", "Veg", "Foliage", "Input", "HLOD", "Curves"):
            self.assertFalse((ROOT / "Content" / folder).exists())

    def test_character_skills_pack_stays_out(self):
        note = (ROOT / "docs" / "CHARACTER-SKILLS.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        gap = (ROOT / "production" / "gaps" / "GAP-006-character-skills.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("UE4", note)
        self.assertIn("Physics Volume", note)
        self.assertIn("5.8", note)
        self.assertIn("drzewko umiejętności", note)
        self.assertIn("Pakiet Character Skills", truth)
        self.assertIn("Konstruktor umiejętności zostaje", truth)
        self.assertIn("drzewko umiejętności", truth)
        self.assertNotIn("BP_CharacterSkills", truth)
        self.assertNotIn("AnimBP_CS", truth)
        self.assertIn("status: open", gap)
        self.assertFalse((ROOT / "Content" / "CharacterSkills").exists())
        self.assertFalse((ROOT / "Plugins" / "CharacterSkills").exists())

    def test_editor_tools_catalog_stays_out(self):
        note = (ROOT / "docs" / "NARZEDZIA-EDYTORA.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("IConsoleManager", note)
        self.assertIn("Quit", note)
        self.assertIn("OpenRouter", note)
        self.assertIn("5.8", note)
        self.assertIn("Katalog narzędzi edytora", truth)
        for name in ("BP_Miner", "DumpMassMemory", "ScreenPercentage", "ConveyorProcessor"):
            self.assertNotIn(name, truth)

    def test_catalog_index_lists_every_record(self):
        index = (ROOT / "docs" / "KATALOGI.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("docs/KATALOGI.md", truth)
        for name in (
            "UNREALCLAUDE.md",
            "BLENDER-MCP.md",
            "GEOPOGO.md",
            "UNREALMCP.md",
            "GAS-POLECENIA.md",
            "BLUEPRINT-POLECENIA.md",
            "EDYTOR-POLECENIA.md",
            "SWIAT-DANE.md",
            "CHARACTER-SKILLS.md",
            "NARZEDZIA-EDYTORA.md",
            "PROMPTY.md",
            "PLIKI-PC.md",
            "GAP-006-character-skills.md",
        ):
            self.assertIn(name, index)
            self.assertTrue((ROOT / "docs" / name).exists() or (ROOT / "production" / "gaps" / name).exists(), name)

    def test_prompt_notes_stay_short_and_the_game_stays_on_the_pc(self):
        note = (ROOT / "docs" / "PROMPTY.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("the private game", note)
        self.assertIn("komputerze użytkownika", truth)
        self.assertIn("Notatki o promptach", truth)
        self.assertNotIn("Łysy", truth)
        self.assertNotIn("bejsbol", truth)
        self.assertNotIn("BOH", truth)

    def test_pc_files_stay_on_the_pc(self):
        note = (ROOT / "docs" / "PLIKI-PC.md").read_text(encoding="utf-8")
        truth = (ROOT / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
        self.assertIn("nie jest zainstalowany", note)
        self.assertIn("the editor product", note)
        self.assertIn("LOCKDOWN", note)
        self.assertIn("Pliki z komputera", truth)
        self.assertIn("Notatki opisują edytor 5.7", truth)  # GAP-001 closed by the owner (pins 5.7.4 + 5.8.4); notes still do not set a pin
        self.assertIn("To nie zmienia pinu", truth)
        canon = (ROOT / "design" / "narrative" / "REMOVED.md").read_text(encoding="utf-8")
        self.assertIn("Ghost i Dziekan to jedna osoba", canon)
        self.assertIn("dialogi tylko wlasciciel", canon)
        self.assertIn("Roman i Lech", canon)
        self.assertIn("bez echa", canon)
        self.assertIn("Kasowanie z alarmu nie jest wykonywane", canon)
        self.assertIn("tekst kanonu", truth)
        self.assertNotIn("nie ma zatwierdzonego tekstu kanonu", truth)
        self.assertNotIn("taskkill", note)
        self.assertIn("Cache zapytań Cesium nie wchodzi", note)
        self.assertFalse((ROOT / "cesium-request-cache.sqlite").exists())
        gap1 = (ROOT / "production" / "gaps" / "GAP-001-pin-silnika.md").read_text(encoding="utf-8")
        # closed only by the owner's decision (2026-11-16), never by the PC notes
        self.assertIn("status: filled", gap1)
        self.assertIn("source: user", gap1)

    def test_gap_stays_open(self):
        gap = ROOT / "production" / "gaps" / "GAP-002-unrealclaude-silnik.md"
        text = gap.read_text(encoding="utf-8")
        self.assertIn("status: open", text)
        self.assertNotIn("status: filled", text)


if __name__ == "__main__":
    unittest.main()
