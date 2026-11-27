#!/usr/bin/env python3
"""tools/ue_aaa_template.py + tools/templates/ue_aaa: static acceptance checks of the AAA skeleton (no engine needed).

Covers the common criteria AC-C01..C14 of .claude/docs/genres/genre-acceptance.json that can be checked without an
engine, every genre's input actions, HUD values, automation test names, test map and README line, the effects
tables (every event x surface of effects-events.yaml; hybrid_rules.verification: every 1-3 id set of genres + modifiers
with every genre as primary plus a seeded sample, through a Python mirror of the C++ resolution), presets, the
default-genre switch, localisation and hygiene. Engine-side criteria (build, package, launch, map contents) are
verified by `ue_run build/test/package/launch` and Scripts/ccgs_verify_content.py.
Usage: python tools/test_ue_aaa_template.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ue_aaa_template as T  # noqa: E402

KIT = HERE.parent
GENRES_DIR = KIT / ".claude" / "docs" / "genres"
ACCEPT = json.loads((GENRES_DIR / "genre-acceptance.json").read_text(encoding="utf-8"))
SPEC = T.load_effects(GENRES_DIR / "effects-events.yaml")
TPL = T.TEMPLATE
GF = TPL / "Plugins" / "GameFeatures"
ALLOWED_PLUGINS = {"GameFeatures", "ModularGameplay", "EnhancedInput", "CommonUI", "GameplayAbilities", "StateTree",
                   "GameplayStateTree", "Niagara", "Metasound", "ChaosVehiclesPlugin"}
ENGINE_MODULES = {"Core", "CoreUObject", "Engine", "InputCore", "PhysicsCore", "EnhancedInput", "GameplayAbilities",
                  "GameplayTags", "GameplayTasks", "UMG", "Slate", "SlateCore", "AIModule", "NavigationSystem",
                  "ChaosVehicles", "DeveloperSettings", "Niagara", "ModularGameplay", "GameFeatures"}
DRIVE = re.compile(r"(?:^|[\s\"'`(=,])([A-Z]):[\\/](?![\\/])[A-Za-z0-9_ .\-]")
# the forbidden names are assembled so this file does not trip the repository hygiene lint itself
_NAMES = "|".join(r"\b%s\b" % n for n in ("W" + "GL", "PROTE" + "USZ"))
PERSONAL = re.compile(r"(?-i:\bE:[\\/])|" + _NAMES + r"|\\" + "Desk" + r"top\\|\b[A-Za-z]:\\Users\\(?![<%{$]|Public\\|Default\\)[\w.-]+\\", re.I)


HAND = [g for g in T.GENRES if g not in T.SCAFFOLD_GENRES]  # hand-written plugins in the template


def genre_src(g):
    p = T.PLUGINS[g]
    return GF / p / "Source" / p


def read_all(root, exts=(".h", ".cpp", ".cs")):
    return {p: p.read_text(encoding="utf-8") for p in Path(root).rglob("*") if p.suffix in exts}


class Catalogue(unittest.TestCase):
    def test_genre_ids_and_plugins_match_the_catalogue(self):
        self.assertLessEqual(set(SPEC["genre_order"]), set(T.GENRES))
        self.assertEqual([g for g in SPEC["genre_order"] if g in HAND], SPEC["genre_order"][:len([g for g in SPEC["genre_order"] if g in HAND])])
        acc = T.CATALOG["acceptance"]
        for g in T.GENRES:
            a = acc.get(g, {})
            if a.get("plugin_name_proposal", "").startswith("Genre"):
                self.assertEqual(T.PLUGINS[g], a["plugin_name_proposal"])
            if a.get("test_map"):
                self.assertEqual(T.plugin_map(g), a["test_map"])
        ids = T.load_catalog_ids(KIT)
        if ids:
            self.assertLessEqual(set(T.GENRES) | set(T.MODIFIERS), set(ids) | set(T.MODIFIERS))

    def test_every_catalogue_entry_has_a_plugin_and_criteria(self):
        """Fails when a genre or modifier of the catalogue has no GameFeature plugin or no acceptance criteria."""
        self.assertTrue(T.CATALOG["found"], "genre catalogue missing: %s" % T.CATALOG["dir"])
        generated = T.scaffold_files()
        for g in T.GENRES + T.MODIFIERS:
            mod = g in T.MODIFIERS
            p = T.MOD_PLUGINS[g] if mod else T.PLUGINS[g]
            self.assertTrue(re.match(r"^(Mod|Genre)%s$" % T.pascal(g), p) or p.startswith("Mod" if mod else "Genre"), p)
            rel = "Plugins/GameFeatures/%s/%s.uplugin" % (p, p)
            self.assertTrue((TPL / rel).is_file() or rel in generated, "no plugin for catalogue entry %s" % g)
            readme = (TPL / ("Plugins/GameFeatures/%s/README.md" % p))
            text = readme.read_text(encoding="utf-8") if readme.is_file() else generated.get(
                "Plugins/GameFeatures/%s/README.md" % p, "")
            self.assertIn("%s: %s" % ("modifier_id" if mod else "genre_id", g), text, p)
            crit = T.CATALOG["acceptance"].get(g, {}).get("criteria") or []
            self.assertTrue(crit, "no acceptance criteria for catalogue entry %s" % g)


SYN_GENRES = {"schema": "test", "genre_order": ["fps", "puzzle"],
              "genres": [{"id": "fps", "label_en": "First-person shooter"},
                         {"id": "puzzle", "label_en": "Puzzle", "label_pl": "Logiczna"},
                         {"id": "open_world", "kind": "modifier", "label_en": "Open world"}],
              "modifiers_catalogue": [{"id": "coop", "label_en": "Co-op"}],
              "presets": [{"id": "coop_puzzle", "genre": "puzzle", "modifiers": ["coop", "open_world"]}]}
SYN_ACCEPT = {"genres": {
    "fps": {"criteria": ["x"], "plugin_name_proposal": "GenreFps", "test_map": "/GenreFps/Maps/L_GenreFps_Test"},
    "puzzle": {"criteria": ["Board resets", "Move counter"], "input_actions": ["IA_Move", "IA_Rotate", "IA_Undo"],
               "listed_tests": ["Genre.puzzle.Reset"]}},
    "modifiers": {"open_world": {"criteria": ["streaming"]}, "coop": {"criteria": ["two players"]}}}


class SyntheticCatalogue(unittest.TestCase):
    """A catalogue with a new genre, modifiers (kind and separate key) and a preset yields generated plugins."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        d = Path(cls.tmp) / "kit" / ".claude" / "docs" / "genres"
        d.mkdir(parents=True)
        (d / "genres.json").write_text(json.dumps(SYN_GENRES), encoding="utf-8")
        (d / "genre-acceptance.json").write_text(json.dumps(SYN_ACCEPT), encoding="utf-8")
        cls.cat = T.use_catalog(Path(cls.tmp) / "kit")
        cls.dest = Path(cls.tmp) / "Gra"
        try:
            cls.files, cls.stats, cls.notes = T.render("Gra", "5.8", cls.dest, "V6", "Unreal5_8", preset="coop_puzzle",
                                                       effects=GENRES_DIR / "effects-events.yaml")
        finally:
            T.use_catalog()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def read(self, rel):
        return (self.dest / rel).read_text(encoding="utf-8")

    def test_kind_and_keys(self):
        self.assertEqual(self.cat["genres"], ["fps", "puzzle"])
        self.assertEqual(sorted(self.cat["modifiers"]), ["coop", "open_world"])
        self.assertEqual(self.cat["presets"]["coop_puzzle"]["modifiers"], ["coop", "open_world"])

    def test_generated_genre_plugin(self):
        readme = self.read("Plugins/GameFeatures/GenrePuzzle/README.md")
        self.assertIn("genre_id: puzzle", readme)
        self.assertIn("Board resets", readme)
        self.assertIn("Genre.puzzle.Reset", readme)  # listed design test stays open, not faked
        tests = self.read("Plugins/GameFeatures/GenrePuzzle/Source/GenrePuzzle/Private/Tests/GenrePuzzleTests.cpp")
        self.assertIn('"Genre.puzzle.Smoke"', tests)
        self.assertIn("Genre.puzzle.Input", tests)
        self.assertNotIn("__N__", tests)
        up = json.loads(self.read("Plugins/GameFeatures/GenrePuzzle/GenrePuzzle.uplugin"))
        self.assertEqual(up["BuiltInInitialFeatureState"], "Active")
        feat = self.read("Plugins/GameFeatures/GenrePuzzle/Source/GenrePuzzle/Private/GenrePuzzleFeature.cpp")
        for a in ("Rotate", "Undo"):
            self.assertIn(a, feat)

    def test_generated_modifier_plugins_and_preset(self):
        for m, p in (("open_world", "ModOpenWorld"), ("coop", "ModCoop")):
            self.assertIn("modifier_id: %s" % m, self.read("Plugins/GameFeatures/%s/README.md" % p))
            tests = self.read("Plugins/GameFeatures/%s/Source/%s/Private/Tests/%sTests.cpp" % (p, p, p))
            self.assertIn("Mod.%s.Smoke" % m, tests)
            self.assertIn("Mod.%s.Combine" % m, tests)
            self.assertEqual(json.loads(self.read("Plugins/GameFeatures/%s/%s.uplugin" % (p, p)))["BuiltInInitialFeatureState"],
                             "Active")
        ini = self.read("Config/DefaultGame.ini")
        self.assertIn("DefaultGenre=puzzle", ini)
        self.assertIn('+Modifiers=(Id="coop"', ini)
        self.assertIn("+ActiveModifiers=coop", ini)
        self.assertIn("+ActiveModifiers=open_world", ini)
        names = [x["Name"] for x in json.loads(self.read("Gra.uproject"))["Plugins"]]
        self.assertLessEqual({"GenreFps", "GenrePuzzle", "ModCoop", "ModOpenWorld"}, set(names))
        readme = self.read("README.md")
        self.assertIn("| `puzzle` | `GenrePuzzle` |", readme)
        self.assertIn("| `coop` | `ModCoop` | tak |", readme)
        self.assertNotIn("__GENRE_COUNT__", readme)
        cfg = json.loads(self.read("Scripts/ccgs_aaa_config.json"))
        self.assertEqual(cfg["mod_components"]["coop"], "/Script/ModCoop.ModCoopComponent")

    def test_selection_errors(self):
        T.use_catalog(Path(self.tmp) / "kit")
        try:
            self.assertEqual(T.resolve_selection("fps", ["coop"]), ("fps", ["coop"]))
            with self.assertRaises(ValueError):
                T.resolve_selection(preset="nope")
            with self.assertRaises(ValueError):
                T.resolve_selection("fps", ["nope"])
        finally:
            T.use_catalog()


class PluginCriteria(unittest.TestCase):
    def test_ac_c01_descriptor(self):
        for g in HAND:
            p = T.PLUGINS[g]
            up = json.loads((GF / p / (p + ".uplugin")).read_text(encoding="utf-8"))
            self.assertTrue(up["ExplicitlyLoaded"], p)
            self.assertTrue(up["CanContainContent"], p)
            self.assertIn(up["BuiltInInitialFeatureState"], ("Registered", "Active"), p)
            self.assertEqual([m["Name"] for m in up["Modules"]], [p])

    def test_ac_c02_readme(self):
        for g in HAND:
            p = T.PLUGINS[g]
            txt = (GF / p / "README.md").read_text(encoding="utf-8")
            self.assertIn("\ngenre_id: %s\n" % g, txt.replace("\r\n", "\n"), p)
            adds = txt.split("## What the plugin adds", 1)
            self.assertEqual(len(adds), 2, p)
            self.assertGreaterEqual(adds[1].count("\n- "), 3, p)
            for test in self._listed_tests(g):
                self.assertIn(test, txt, "%s README must list %s" % (p, test))

    def test_ac_c03_dependencies(self):
        for g in HAND:
            p = T.PLUGINS[g]
            up = json.loads((GF / p / (p + ".uplugin")).read_text(encoding="utf-8"))
            deps = {d["Name"] for d in up.get("Plugins", [])}
            self.assertLessEqual(deps, ALLOWED_PLUGINS, p)
            if g == "racing":
                self.assertIn("ChaosVehiclesPlugin", deps)
            else:
                self.assertNotIn("ChaosVehiclesPlugin", deps, p)
            cs = (genre_src(g) / (p + ".Build.cs")).read_text(encoding="utf-8")
            mods = set(re.findall(r'"([A-Za-z_]+)"', cs.split("DependencyModuleNames", 1)[1]))
            self.assertLessEqual(mods - {"__N__"}, ENGINE_MODULES, p)
            self.assertIn("__N__", mods, p)

    def test_ac_c04_core_has_no_genre_code(self):
        core = read_all(TPL / "Source" / "__N__")
        names = list(T.PLUGINS.values()) + ["UGenre", "AGenre"]
        for path, txt in core.items():
            for n in names:
                self.assertNotIn(n, txt, "%s names %s" % (path.name, n))
            for g in HAND:
                self.assertIsNone(re.search(r'TEXT\("%s"\)|"%s"' % (g, g), txt), "%s names genre %s" % (path.name, g))

    def test_ac_c04_feature_component_and_game_feature_action(self):
        setup = (TPL / "Scripts" / "ccgs_aaa_setup.py").read_text(encoding="utf-8")
        self.assertIn("configure_game_feature_data(gfd, PC_CLASS, CFG[\"features\"][g])", setup)
        self.assertIn('GFD_EXPECTED = len(CFG["genres"]) + len(CFG.get("modifiers", []))', setup)  # Mod* plugins count too
        for g in HAND:
            p = T.PLUGINS[g]
            h = (genre_src(g) / "Public" / (p + "Feature.h")).read_text(encoding="utf-8")
            self.assertIn("class %s_API U%sFeature : public U__N__GenreFeatureComponent" % (p.upper(), p), h)
            self.assertIn('GetGenreId() const override { return TEXT("%s"); }' % g, h)

    def _feature_actions(self, g):
        p = T.PLUGINS[g]
        cpp = (genre_src(g) / "Private" / (p + "Feature.cpp")).read_text(encoding="utf-8")
        body = cpp.split("::BuildInput()", 1)[1].split("\n}", 1)[0]
        acts = set(re.findall(r'TEXT\("(IA_\w+)"\)', body))
        if "AddMove()" in body:
            acts.add("IA_Move")
        if "AddLook()" in body:
            acts.add("IA_Look")
        return acts, body

    def test_ac_c06_input_actions(self):
        for g in HAND:
            acts, body = self._feature_actions(g)
            want = set(ACCEPT["genres"][g]["input_actions"])
            self.assertEqual(want - acts, set(), "%s misses input actions" % g)
            self.assertIn("Gamepad_", body + ("Gamepad" if ("AddMove()" in body or "AddLook()" in body) else ""), g)
            for line in re.findall(r"AddButton\([^;]+;", body):
                self.assertIn("Gamepad_", line, "%s: %s has no gamepad key" % (g, line))
                self.assertRegex(line, r"EKeys::(?!Gamepad_)\w+", "%s: %s has no keyboard/mouse key" % (g, line))

    def test_ac_c08_hud_values(self):
        for g in HAND:
            p = T.PLUGINS[g]
            h = (genre_src(g) / "Public" / (p + "Feature.h")).read_text(encoding="utf-8")
            keys = re.findall(r'TEXT\("([a-z_]+)"\)', h.split("HudKeys()", 1)[1].split(";", 1)[0])
            self.assertGreaterEqual(len(keys), len(ACCEPT["genres"][g]["hud_values"]), g)

    def _listed_tests(self, g):
        crit = [c["check"] for c in ACCEPT["genres"][g]["criteria"] if c["area"] == "test"]
        return sorted(set(re.findall(r"Genre\.%s\.\w+" % g, " ".join(crit))))

    def test_ac_c09_tests_named_and_present(self):
        for g in HAND:
            src = "\n".join(read_all(genre_src(g) / "Private" / "Tests").values())
            names = set(re.findall(r'"(Genre\.%s\.\w+)"' % g, src))
            self.assertIn("Genre.%s.Smoke" % g, names)
            self.assertIn("Genre.%s.Input" % g, names)
            self.assertLessEqual(set(self._listed_tests(g)), names, g)
            self.assertNotIn("EAutomationTestFlags::ClientContext", src)

    def test_ac_c07_maps_in_setup_and_cook(self):
        setup = (TPL / "Scripts" / "ccgs_aaa_setup.py").read_text(encoding="utf-8")
        for s in ("PlayerStart", "default_game_mode", "default_experience", "NavMeshBoundsVolume"):
            self.assertIn(s, setup)
        cook = T.cook_ini()
        for g in HAND:
            self.assertIn('+MapsToCook=(FilePath="%s")' % T.plugin_map(g), cook)

    def test_ac_c12_every_genre_event_paired_for_every_surface(self):
        slots = T.default_slots(SPEC)
        ctx = T._Ctx(SPEC)
        for g in HAND:
            evs = ACCEPT["genres"][g]["events"]
            self.assertLessEqual(set(evs), set(ctx.events), g)
            for e in evs:
                self.assertTrue(g in ctx.events[e]["genres"] or ctx.events[e].get("base"), "%s not an event of %s" % (e, g))
                for s in (T.surfaces(SPEC) if ctx.events[e]["surface_dependent"] else [None]):
                    k, _ = T.resolve(SPEC, slots, [g], g, e, s, ctx)
                    row = slots.get(k)
                    self.assertTrue(row and row["Sound"] and (row["BurstCount"] > 0 or row["bScreenVfx"]), (g, e, s, k))

    def test_ac_c13_template_assets_are_own(self):
        slots = T.default_slots(SPEC)
        self.assertEqual({r["Licence"] for r in slots.values()}, {"wlasny_PP"})
        self.assertLessEqual({"wlasny_PP", "cc0", "mit"}, set(T.LICENCES))
        self.assertNotIn("licencja_nieznana", T.SHIPPING_LICENCES)
        binaries = [p for p in TPL.rglob("*") if p.suffix.lower() in (".uasset", ".umap", ".wav", ".png", ".fbx")]
        self.assertEqual(binaries, [], "template holds only text; binaries are generated (wlasny_PP)")

    def test_ac_c14_hygiene(self):
        for p in TPL.rglob("*"):
            if not p.is_file() or p.suffix == ".pyc":
                continue
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                for m in DRIVE.finditer(line):
                    if m.group(1) not in ("C", "X", "Q", "D"):
                        self.fail("%s:%d drive %s:" % (p.relative_to(TPL), n, m.group(1)))
                self.assertIsNone(PERSONAL.search(line), "%s:%d %s" % (p.relative_to(TPL), n, line.strip()))


class Effects(unittest.TestCase):
    def test_sizes(self):
        slots = T.default_slots(SPEC)
        st = T.matrix_stats(SPEC, slots)
        self.assertEqual(st["events"], len(SPEC["events"]))
        self.assertEqual(st["surfaces"], len(SPEC["surfaces"]))
        self.assertEqual(st["concurrency_classes"], len(SPEC["concurrency_classes"]))
        self.assertEqual(st["buses"], len(SPEC["buses"]))
        self.assertEqual(st["ducking_rules"], len(SPEC["ducking"]))
        n_surface_events = sum(1 for e in SPEC["events"] if e["surface_dependent"])
        self.assertEqual(st["surface_slots"], n_surface_events * len(SPEC["surfaces"]))

    def test_every_event_has_sound_and_vfx_recipe(self):
        """Data-driven recipes: every event of the spec gets a wlasny_PP sound and a VFX (burst or screen)."""
        slots = T.default_slots(SPEC)
        ids = set(T.sound_ids(SPEC))
        by_event = {}
        for r in slots.values():
            by_event.setdefault(r["Event"], []).append(r)
        for e in SPEC["events"]:
            self.assertIn(e["id"], by_event, "no slot for event %s" % e["id"])
            kind, b = T.vfx_recipe(e)
            self.assertIn(kind, ("burst", "screen"), e["id"])
            for r in by_event[e["id"]]:
                sid = r["Sound"].rsplit(".S_", 1)[1]
                self.assertIn(sid, ids, "event %s uses sound %s without recipe" % (e["id"], sid))
                self.assertTrue(r["BurstCount"] > 0 or r["bScreenVfx"], e["id"])
                self.assertEqual(r["Licence"], "wlasny_PP")
        for e in SPEC["events"]:
            if e["category"] != "music":
                self.assertIn(T.sound_recipe(e)[0], ("loop", "noise", "tones"))

    def test_hybrid_verification(self):
        """hybrid_rules.verification: every set of 1-3 ids (genres + modifiers, at least one genre) with every genre of
        the set as primary, a seeded sample of larger sets, order independence and locality; never 2^n."""
        from math import comb
        slots = T.default_slots(SPEC)
        problems, checked, st = T.check_hybrids(SPEC, slots)
        self.assertEqual(problems[:5], [])
        ng, nm = len(SPEC["genre_order"]), len(SPEC["modifier_order"])
        n = ng + nm
        expect = sum(comb(n, k) - comb(nm, k) for k in (1, 2, 3))
        self.assertEqual(st["exhaustive_sets"], expect)
        self.assertEqual(st["sampled_sets"], T.HYBRID_SAMPLE)
        ex, sa = T.verification_sets(SPEC)
        self.assertEqual((ex, sa), T.verification_sets(SPEC))  # seeded, reproducible
        self.assertTrue(all(any(i in SPEC["genre_order"] for i in c) for c in ex + sa))
        self.assertTrue(all(len(c) > 3 for c in sa))

    def test_hybrid_rules(self):
        slots = T.default_slots(SPEC)
        self.assertEqual(T.precedence(["rpg", "fps"], "rpg", SPEC["genre_order"]), ["rpg", "fps"])
        self.assertEqual(T.precedence(["rpg", "fps"], "racing", SPEC["genre_order"]), ["fps", "rpg"])
        self.assertEqual(T.resolve(SPEC, slots, ["fps"], "fps", "footstep", "lava")[0], "footstep.default")
        self.assertEqual(T.resolve(SPEC, slots, ["fps"], "fps", "footstep", None)[0], "footstep.default")
        self.assertEqual(T.resolve(SPEC, slots, ["fps"], "fps", "footstep", "metal"), ("footstep.metal", 1))
        # override events take the variant of the highest-precedence genre that has one
        self.assertEqual(T.resolve(SPEC, slots, ["platformer", "rpg"], "platformer", "pickup")[0], "pickup@platformer")
        self.assertEqual(T.resolve(SPEC, slots, ["platformer", "fps"], "platformer", "shot")[0], "shot@fps")
        # music uses the primary genre's set only
        self.assertEqual(T.resolve(SPEC, slots, ["fps", "rpg"], "rpg", "music_state_combat")[0], "music_state_combat@rpg")
        # base events are in every event set; genre events only with their genre
        self.assertIn("footstep", T.event_set(SPEC, ["strategy"]))
        self.assertNotIn("vehicle_engine", T.event_set(SPEC, ["fps"]))
        self.assertIn("vehicle_engine", T.event_set(SPEC, ["fps", "racing"]))

    def test_event_rows_match_the_spec(self):
        rows = T.event_rows(SPEC)
        self.assertEqual([r["Name"] for r in rows], [e["id"] for e in SPEC["events"]])
        self.assertEqual({r["Sync"] for r in rows} - set(T.SYNC_ENUM.values()), set())
        for r, e in zip(rows, SPEC["events"]):
            self.assertEqual((r["Priority"], r["Concurrency"], r["Attenuation"], r["Bus"]),
                             (e["priority"], e["concurrency"], e["attenuation"], e["bus"]))

    def test_every_slot_sound_has_a_recipe(self):
        ids = set(T.sound_ids(SPEC))
        for r in T.default_slots(SPEC).values():
            sid = r["Sound"].rsplit(".", 1)[1][2:]
            self.assertIn(sid, ids, r["Name"])
        loops = set(T.looping_sounds(SPEC))
        self.assertIn("vehicle_engine", loops)
        self.assertIn("music_combat_fps", loops)


class Rendered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.dest = Path(cls.tmp) / "Gra"
        cls.files, cls.stats, cls.notes = T.render("Gra", "5.7", cls.dest, "V6", "Unreal5_7", genre="rpg",
                                                   effects=GENRES_DIR / "effects-events.yaml")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def read(self, rel):
        return (self.dest / rel).read_text(encoding="utf-8")

    def test_notes_clean_and_stats(self):
        self.assertEqual(self.notes, [])
        self.assertEqual(self.stats["hybrid_problems"], 0)
        self.assertEqual(self.stats["hybrid_combinations"], self.stats["hybrid_exhaustive_sets"] + self.stats["hybrid_sampled_sets"])
        self.assertEqual(self.stats["licences"], {"wlasny_PP": self.stats["slots"]})

    def test_ac_c05_one_default_genre(self):
        states = {}
        for g in T.GENRES:
            p = T.PLUGINS[g]
            states[g] = json.loads(self.read("Plugins/GameFeatures/%s/%s.uplugin" % (p, p)))["BuiltInInitialFeatureState"]
        self.assertEqual([g for g, s in states.items() if s == "Active"], ["rpg"])
        self.assertEqual(sum(1 for s in states.values() if s == "Registered"), len(T.GENRES) - 1)
        ini = self.read("Config/DefaultGame.ini")
        self.assertEqual(re.findall(r"(?m)^DefaultGenre=(\w+)", ini), ["rpg"])
        start = self.read("README_START.md")
        for s in ("DefaultGenre", "08_gatunek_genre.bat", "01_kompiluj_build.bat", "Registered", "Active"):
            self.assertIn(s, start)

    def test_genre_switch_script(self):
        py = [sys.executable, str(self.dest / "Scripts" / "ccgs_genre.py")]
        r = subprocess.run(py + ["set", "racing"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("CCGS_GENRE OK default=racing", r.stdout)
        up = json.loads(self.read("Plugins/GameFeatures/GenreRacing/GenreRacing.uplugin"))
        self.assertEqual(up["BuiltInInitialFeatureState"], "Active")
        up = json.loads(self.read("Plugins/GameFeatures/GenreRpg/GenreRpg.uplugin"))
        self.assertEqual(up["BuiltInInitialFeatureState"], "Registered")
        self.assertEqual(subprocess.run(py + ["set", "nope"], capture_output=True, text=True).returncode, 2)
        r = subprocess.run(py + ["set", "rpg"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn('"BuiltInInitialFeatureState": "Active"', self.read("Plugins/GameFeatures/GenreRpg/GenreRpg.uplugin"))

    def test_configs(self):
        ini = self.read("Config/DefaultGame.ini")
        self.assertEqual(len(re.findall(r"(?m)^\+GenreOrder=", ini)), len(SPEC["genre_order"]))
        self.assertEqual(len(re.findall(r"(?m)^\+ModifierOrder=", ini)), len(SPEC["modifier_order"]))
        self.assertEqual(len(re.findall(r"(?m)^\+Genres=", ini)), len(T.GENRES))
        self.assertEqual(len(re.findall(r"(?m)^\+Modifiers=", ini)), len(T.MODIFIERS))
        self.assertEqual(len(re.findall(r"(?m)^\+Surfaces=", ini)), len(SPEC["surfaces"]))
        self.assertEqual(len(re.findall(r"(?m)^\+Ducking=", ini)), len(SPEC["ducking"]))
        self.assertNotIn("/Game/Maps/L_fps", ini)
        eng = self.read("Config/DefaultEngine.ini")
        self.assertEqual(len(re.findall(r"(?m)^\+PhysicalSurfaces=", eng)), 17)
        self.assertIn("AudioMaxChannels=64", self.read("Config/Windows/WindowsEngine.ini"))
        up = json.loads(self.read("Gra.uproject"))
        names = {p["Name"] for p in up["Plugins"]}
        self.assertLessEqual(set(T.PLUGINS.values()) | {"ChaosVehiclesPlugin"}, names)
        bat = self.read("05_testy_tests.bat")
        self.assertIn("Automation RunTests Gra.+Genre.+Mod.", bat)
        self.assertIn("ccgs_genre.py\" sync", self.read("01_kompiluj_build.bat"))
        for b in ("01_kompiluj_build.bat", "05_testy_tests.bat", "07_przygotuj_tresc_content.bat"):
            self.assertNotIn("-nullrhi", self.read(b).lower())
        self.assertEqual(list(self.dest.rglob("*__N__*")), [])
        for rel in ("Source/Gra/Public/GraFxSubsystem.h", "Plugins/GameFeatures/GenreFps/Source/GenreFps/GenreFps.Build.cs"):
            self.assertNotIn("__N__", self.read(rel))

    def test_tables_and_sounds(self):
        ev = json.loads(self.read("Scripts/fx_events.json"))
        sl = json.loads(self.read("Scripts/fx_slots.json"))
        self.assertEqual(len(ev), len(SPEC["events"]))
        self.assertEqual(len({(r["Event"], r["Surface"], r["VariantGenre"]) for r in sl}), len(sl))
        self.assertEqual(len({r["Name"] for r in sl}), len(sl))
        wavs = {p.stem for p in (self.dest / "SourceArt" / "Audio").glob("*.wav")}
        for r in sl:
            self.assertIn(r["Sound"].rsplit(".", 1)[1], wavs, r["Name"])
        prov = self.read("Provenance/fx_provenance.csv")
        self.assertNotIn("licencja_nieznana", prov)
        self.assertEqual(prov.count("wlasny_PP"), len(wavs) + 2)
        self.assertEqual(self.read("Scripts/effects-events.yaml"), (GENRES_DIR / "effects-events.yaml").read_text(encoding="utf-8"))
        cfg = json.loads(self.read("Scripts/ccgs_aaa_config.json"))
        self.assertEqual(sorted(cfg["concurrency_classes"]), sorted(SPEC["concurrency_classes"]))
        self.assertEqual(len(cfg["surfaces"]), 17)

    def test_licence_gate(self):
        gate = [sys.executable, str(self.dest / "Scripts" / "ccgs_licence_check.py"), "--project", str(self.dest)]
        self.assertEqual(subprocess.run(gate + ["--config", "Shipping"], capture_output=True, text=True).returncode, 0)

    def test_car(self):
        doc = json.loads(self.read("SourceArt/Vehicle/SK_GenreRacingCar.gltf"))
        names = [n["name"] for n in doc["nodes"]]
        for b in ("root", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"):
            self.assertIn(b, names)
        tr = {n["name"]: n.get("translation") for n in doc["nodes"]}
        # Interchange maps glTF (x, y, z) to UE (X, Z, Y): measured in the 5.7.4 editor, a wheel at glTF (-0.85, y, 1.35)
        # ended up at UE (-85, 135); Chaos vehicles drive along UE +X, so front = glTF +X
        self.assertGreater(tr["wheel_fl"][0], 0)
        self.assertLess(tr["wheel_rl"][0], 0)
        self.assertLess(tr["wheel_fl"][2], 0)      # left = -z (UE -Y)
        self.assertEqual(len(doc["skins"][0]["joints"]), 5)
        import base64
        blob = base64.b64decode(doc["buffers"][0]["uri"].split(",", 1)[1])
        self.assertEqual(len(blob), doc["buffers"][0]["byteLength"])
        for v in doc["bufferViews"]:
            self.assertLessEqual(v["byteOffset"] + v["byteLength"], len(blob))

    def test_localisation(self):
        self.assertEqual(T.missing_translations(), [])
        pl = self.read("Content/Localization/Game/pl/Game.po")
        self.assertIn('msgstr "Wybierz rodzaj gry"', pl)
        self.assertIn('msgctxt "CcgsGenres,racing"', pl)
        self.assertIn('msgstr "Wyścigi"', pl)
        en = self.read("Content/Localization/Game/en/Game.po")
        self.assertIn('msgstr "Choose a game type"', en)

    def test_setup_scripts_compile(self):
        for s in ("ccgs_aaa_setup.py", "ccgs_verify_content.py", "ccgs_genre.py", "ccgs_licence_check.py"):
            compile(self.read("Scripts/" + s), s, "exec")


class Presets(unittest.TestCase):
    """presets_rule: presets use existing ids only; main genre (or an alternative), other genres and modifiers map to
    plugins and the generator applies them."""

    def test_every_preset_resolves_to_plugins(self):
        if not T.PRESETS:
            self.skipTest("no presets in the catalogue yet")
        for pid, p in T.PRESETS.items():
            g, mods, others = T.resolve_full(preset=pid)
            self.assertEqual(g, p["genre"], pid)
            self.assertIn(g, T.GENRES, pid)
            for a in p["alternatives"]:
                self.assertEqual(T.resolve_full(a, preset=pid)[0], a)
            for x in [g] + others:
                self.assertTrue(x in T.PLUGINS, (pid, x))
            for m in mods:
                self.assertIn(m, T.MOD_PLUGINS, (pid, m))
            bad = next(x for x in T.GENRES if x != p["genre"] and x not in p["alternatives"])
            with self.assertRaises(ValueError):
                T.resolve_full(bad, preset=pid)

    def test_preset_generates(self):
        pid = "moba_online" if "moba_online" in T.PRESETS else next(iter(T.PRESETS), None)
        if not pid:
            self.skipTest("no presets in the catalogue yet")
        with tempfile.TemporaryDirectory() as t:
            dest = Path(t) / "Gra"
            files, stats, notes = T.render("Gra", "5.8", dest, "V7", "Unreal5_8", preset=pid,
                                           effects=GENRES_DIR / "effects-events.yaml")
            g, mods, others = T.resolve_full(preset=pid)
            ini = (dest / "Config" / "DefaultGame.ini").read_text(encoding="utf-8")
            self.assertIn("DefaultGenre=%s" % g, ini)
            for m in mods:
                self.assertIn("+ActiveModifiers=%s" % m, ini)
                p = T.MOD_PLUGINS[m]
                up = json.loads((dest / ("Plugins/GameFeatures/%s/%s.uplugin" % (p, p))).read_text(encoding="utf-8"))
                self.assertEqual(up["BuiltInInitialFeatureState"], "Active")
            p = T.PLUGINS[g]
            self.assertIn(T.catalogue_entry(g).get("readme_line", "genre_id: %s" % g),
                          (dest / ("Plugins/GameFeatures/%s/README.md" % p)).read_text(encoding="utf-8"))
            self.assertEqual(stats["hybrid_problems"], 0)
            self.assertEqual(stats["preset"], pid)


class CatalogueNaming(unittest.TestCase):
    def test_hand_written_plugins_carry_catalogue_naming(self):
        for g in HAND:
            e = T.catalogue_entry(g)
            p = T.PLUGINS[g]
            if e.get("readme_line"):
                self.assertIn(e["readme_line"], (GF / p / "README.md").read_text(encoding="utf-8"), g)
            if e.get("automation_test_prefix"):
                tests = "".join(x.read_text(encoding="utf-8") for x in (GF / p).rglob("*Tests.cpp"))
                self.assertIn('"%s' % e["automation_test_prefix"], tests, g)


class RacingCar(unittest.TestCase):
    """The procedural car must drive along UE +X (Chaos forward) and its collision must leave the tyres on the road."""

    def test_wheels_face_forward(self):
        doc = json.loads(T.car_gltf())
        nodes = {n["name"]: n for n in doc["nodes"]}
        fl, fr = nodes["wheel_fl"]["translation"], nodes["wheel_fr"]["translation"]
        rl, rr = nodes["wheel_rl"]["translation"], nodes["wheel_rr"]["translation"]
        self.assertGreater(fl[0], rl[0])  # glTF +X = UE +X (forward)
        self.assertGreater(fr[0], rr[0])
        self.assertLess(fl[2], fr[2])  # glTF z = UE Y, left is negative
        self.assertEqual(fl[1], T.CAR_WHEEL_RADIUS)

    def test_collision_box_above_wheel_centres(self):
        box = T.car_collision_box()
        bottom = box["center"][2] - box["size"][2] / 2
        self.assertGreater(bottom, T.CAR_WHEEL_RADIUS * 100)  # suspension, not the chassis, carries the car
        self.assertGreater(box["size"][0], box["size"][1])  # long along X
        self.assertEqual(T.setup_config("Gra", T.parse_effects(T.EFFECTS_SPEC.read_text(encoding="utf-8")), T.GENRES[0])["car"]["collision_box"], box)


if __name__ == "__main__":
    unittest.main()
