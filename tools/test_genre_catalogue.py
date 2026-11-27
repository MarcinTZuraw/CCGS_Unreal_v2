"""Genre and modifier catalogue consistency (design side of the AAA template; wlasny_PP).

20 genre ids and 3 modifier ids must agree across the catalogue, the GDD genre template, the routing skills, the
acceptance criteria for the technical template and the effects event spec; every entry carries kind genre or
modifier; every referenced skill, agent, team and event must exist; hybrid resolution is checked on every set of
one to three ids (with every genre as primary), on a seeded sample of larger sets and by structural properties,
instead of enumerating all 2^23 sets. Presets must be built only from existing ids with a genre as main."""
import csv
import itertools
import json
import os
import random
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GDIR = os.path.join(ROOT, ".claude", "docs", "genres")
IDS = ["fps", "tpp_action", "rpg", "strategy", "racing", "platformer", "survival_horror", "action_adventure",
       "fighting", "sports", "puzzle", "sim_management", "stealth", "roguelike", "metroidvania", "narrative_adventure", "rhythm",
       "sandbox_building", "card_deckbuilder", "moba"]
MOD_IDS = ["open_world", "multiplayer_online", "coop"]
BASE = ["footstep", "jump", "land", "hit", "shot", "explosion", "pickup", "death", "ui_click", "ui_confirm", "ui_error", "ambient",
        "music_state_explore", "music_state_combat", "music_state_tension", "music_state_victory", "music_state_defeat"]
AREAS = {"input", "pawn", "camera", "component", "hud", "map", "test", "effects"}
MOD_AREAS = {"input", "component", "hud", "map", "test", "effects", "compat"}
CELE = {"repo_szablonu_LFS", "tylko_projekt_gry", "tylko_testy"}
STUDIO = {"M0": "pre_production", "M1": "vertical_slice", "M2": "alpha", "M3": "beta", "M4": "release_candidate"}


def rd(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def load_json(name):
    return json.loads(rd(".claude", "docs", "genres", name))


def load_events():
    text = rd(".claude", "docs", "genres", "effects-events.yaml")
    return json.loads("".join(l for l in text.splitlines(True) if not l.startswith("#")))


def skill_exists(n):
    return os.path.isfile(os.path.join(ROOT, ".claude", "skills", n, "SKILL.md"))


def agent_exists(n):
    return os.path.isfile(os.path.join(ROOT, ".claude", "agents", n + ".md"))


def pascal(i):
    return "".join(p.capitalize() for p in i.split("_"))


def resolve(active, primary, events):
    """Reference implementation of hybrid_rules: {event_id: slot owner} for one active set (genres + modifiers)."""
    genres = [g for g in IDS if g in active]
    mods = [m for m in MOD_IDS if m in active]
    if not genres:
        raise ValueError("a set without a genre is invalid")
    prim = primary if primary in genres else genres[0]
    prec = [prim] + [g for g in genres if g != prim]
    out = {}
    for e in events:
        users = [g for g in prec if g in e["genres"]]
        if not (e.get("base") or users or set(e["modifiers"]) & set(mods)):
            continue
        out[e["id"]] = ("%s@%s" % (e["id"], users[0])) if (e["genre_override_allowed"] and users) else e["id"]
    return out


class GenreIds(unittest.TestCase):
    def test_same_ids_everywhere(self):
        cat, acc, ev = load_json("genres.json"), load_json("genre-acceptance.json"), load_events()
        self.assertEqual([g["id"] for g in cat["genres"]], IDS)
        self.assertEqual([g["id"] for g in cat["modifiers"]], MOD_IDS)
        self.assertEqual(cat["genre_order"], IDS)
        self.assertEqual(cat["modifier_order"], MOD_IDS)
        self.assertEqual(ev["genre_order"], IDS)
        self.assertEqual(ev["modifier_order"], MOD_IDS)
        self.assertEqual(sorted(acc["genres"]), sorted(IDS))
        self.assertEqual(sorted(acc["modifiers"]), sorted(MOD_IDS))

    def test_kind_on_every_entry(self):
        cat, acc = load_json("genres.json"), load_json("genre-acceptance.json")
        for g in cat["genres"]:
            self.assertEqual(g["kind"], "genre", g["id"])
            self.assertEqual(g["game_feature_plugin_proposal"], "Genre" + pascal(g["id"]))
            self.assertEqual(g["readme_line"], "genre_id: " + g["id"])
            self.assertEqual(g["automation_test_prefix"], "Genre.%s." % g["id"])
        for m in cat["modifiers"]:
            self.assertEqual(m["kind"], "modifier", m["id"])
            self.assertEqual(m["game_feature_plugin_proposal"], "Mod" + pascal(m["id"]))
            self.assertEqual(m["readme_line"], "modifier_id: " + m["id"])
            self.assertEqual(m["automation_test_prefix"], "Mod.%s." % m["id"])
        self.assertEqual({acc["genres"][g]["kind"] for g in acc["genres"]}, {"genre"})
        self.assertEqual({acc["modifiers"][m]["kind"] for m in acc["modifiers"]}, {"modifier"})
        self.assertEqual([cat["modifiers"][i]["game_feature_plugin_proposal"] for i in range(3)], ["ModOpenWorld", "ModMultiplayerOnline", "ModCoop"])

    def test_gdd_template_has_one_chapter_per_genre_and_modifier(self):
        t = rd(".claude", "docs", "templates", "game-design-document-genre.md")
        self.assertEqual(re.findall(r"<!-- genre:([a-z_]+) -->", t), IDS)
        self.assertEqual(re.findall(r"<!-- modifier:([a-z_]+) -->", t), MOD_IDS)
        row = next(l for l in t.splitlines() if l.startswith("| genre_id |"))
        for g in IDS:
            self.assertIn(g, row)
        row = next(l for l in t.splitlines() if l.startswith("| Modifiers"))
        for m in MOD_IDS:
            self.assertIn(m, row)
        self.assertIn(".claude/docs/templates/narrative-canon.md", t)
        self.assertIn("design/narrative/canon.md", t)
        self.assertIn("design/scenario/scenario.md", t)

    def test_catalogue_page_has_one_section_per_entry(self):
        t = rd(".claude", "docs", "genres", "GENRE_CATALOGUE.md")
        self.assertEqual(re.findall(r"^## ([a-z_]+) - ", t, re.M), IDS + MOD_IDS)
        self.assertIn("# Market coverage", t)

    def test_routing_skills_ask_for_the_genre_and_modifiers(self):
        for s in ("start", "brainstorm", "create-epics", "map-systems"):
            t = rd(".claude", "skills", s, "SKILL.md")
            self.assertIn(".claude/docs/genres/genres.json", t, s)
        for s in ("start", "brainstorm"):
            t = rd(".claude", "skills", s, "SKILL.md")
            for g in IDS + MOD_IDS:
                self.assertIn("`%s`" % g, t, "%s does not offer %s" % (s, g))
        self.assertIn("starter_backlog", rd(".claude", "skills", "create-epics", "SKILL.md"))
        self.assertIn("genres.json", rd(".claude", "agents", "game-designer.md"))


class CatalogueReferences(unittest.TestCase):
    def entries(self):
        cat = load_json("genres.json")
        return cat["genres"] + cat["modifiers"]

    def test_skills_agents_teams_exist(self):
        miss = []
        for g in self.entries():
            names = list(g["common_skills"]) + [k for s in g["systems"] for k in s["skills"]] + list(g["teams"])
            if g["genre_skill"]:
                names.append(g["genre_skill"])
            miss += ["%s: skill %s" % (g["id"], n) for n in names if not skill_exists(n)]
            agents = [a for o in g["owners"] for a in o["agents"]] + [s["owner"] for e in g["starter_backlog"] for s in e["stories"]]
            miss += ["%s: agent %s" % (g["id"], a) for a in agents if not agent_exists(a)]
        self.assertEqual(miss, [])

    def test_every_entry_is_complete(self):
        for g in self.entries():
            for k in ("core_loop", "systems", "typical_assets", "owners", "teams", "milestones", "risks", "starter_backlog", "events"):
                self.assertTrue(g[k], "%s.%s empty" % (g["id"], k))
            self.assertGreaterEqual(len(g["systems"]), 6, g["id"])
            self.assertGreaterEqual(len(g["starter_backlog"]), 5, g["id"])
            self.assertEqual([m["id"] for m in g["milestones"]], ["M0", "M1", "M2", "M3", "M4"])
            self.assertEqual({m["id"]: m["studio_milestone"] for m in g["milestones"]}, STUDIO)
            self.assertEqual(g["gdd_chapter"], ("modifier:" if g["kind"] == "modifier" else "genre:") + g["id"])

    def test_market_coverage(self):
        cov = load_json("genres.json")["market_coverage"]
        known = set(IDS + MOD_IDS)
        used = set()
        for c in cov["covered"] + cov["partial"]:
            self.assertTrue(set(c["ids"]) <= known, c)
            used |= set(c["ids"])
        self.assertEqual(used, known)
        outside = " ".join(c["steam_tags"] for c in cov["outside"])
        for word in ("VR", "MMO"):
            self.assertIn(word, outside)
        self.assertNotIn("MOBA", outside)
        self.assertTrue(any("moba" in c["ids"] for c in cov["covered"]))
        self.assertTrue(all(c["gap"] for c in cov["partial"]) and all(c["reason"] for c in cov["outside"]))


class Acceptance(unittest.TestCase):
    def test_criteria_cover_the_required_areas_and_events_exist(self):
        acc, ev = load_json("genre-acceptance.json"), load_events()
        evs = {e["id"]: e for e in ev["events"]}
        self.assertIn("ue_run.py new --template aaa", acc["template_command"])
        self.assertEqual(acc["pins"], ["5.7.4", "5.8.4"])
        common = " ".join(c["check"] for c in acc["common"])
        for word in ("5.7.4", "5.8.4", "ue_run.py build", "ue_run.py package", "ue_run.py launch", "Error:", "modifier_id: <id>", "Mod.<id>.Smoke"):
            self.assertIn(word, common)
        for kind, block, areas, prefix in (("genre", acc["genres"], AREAS, "Genre"), ("modifier", acc["modifiers"], MOD_AREAS, "Mod")):
            for gid, g in block.items():
                self.assertEqual({c["area"] for c in g["criteria"]}, areas, gid)
                self.assertEqual(g["automation_test_prefix"], "%s.%s." % (prefix, gid))
                self.assertEqual(g["plugin_name_proposal"], prefix + pascal(gid))
                self.assertEqual(g["readme_line"], "%s: %s" % ("genre_id" if kind == "genre" else "modifier_id", gid))
                self.assertEqual(g["test_map"], "/{0}/Maps/L_{0}_Test".format(prefix + pascal(gid)))
                self.assertTrue(g["input_actions"] and all(a.startswith("IA_") for a in g["input_actions"]), gid)
                tests = next(c["check"] for c in g["criteria"] if c["area"] == "test")
                self.assertIn("%s.%s.Smoke" % (prefix, gid), tests)
                for e in g["events"]:
                    self.assertIn(e, evs, "%s names unknown event %s" % (gid, e))
                    marked = evs[e]["base"] or (gid in evs[e]["genres"] if kind == "genre" else gid in evs[e]["modifiers"])
                    self.assertTrue(marked, "%s uses %s but the event is not marked for it" % (gid, e))


class EffectsEvents(unittest.TestCase):
    def setUp(self):
        self.ev = load_events()

    def test_ids_classes_and_base_events(self):
        ids = [e["id"] for e in self.ev["events"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(re.match(r"^[a-z][a-z0-9_]*$", i) for i in ids))
        for b in BASE:
            self.assertIn(b, ids)
        surf = [s["id"] for s in self.ev["surfaces"]]
        self.assertEqual(len(surf), len(set(surf)))
        for s in ("concrete", "metal", "wood", "dirt", "grass", "water", "sand", "snow", "glass", "flesh", "asphalt", "default"):
            self.assertIn(s, surf)
        for e in self.ev["events"]:
            self.assertIn(e["sync"], self.ev["sync_rules"], e["id"])
            self.assertIn(e["concurrency"], self.ev["concurrency_classes"], e["id"])
            self.assertIn(e["attenuation"], self.ev["attenuation_classes"], e["id"])
            self.assertIn(e["bus"], self.ev["buses"], e["id"])
            self.assertTrue(0 <= e["priority"] <= 100)
            self.assertTrue(set(e["genres"]) <= set(IDS), e["id"])
            self.assertTrue(set(e["modifiers"]) <= set(MOD_IDS), e["id"])
            self.assertTrue(e["genres"] or e["modifiers"], e["id"])
            self.assertEqual(e["genres"], [g for g in IDS if g in e["genres"]], e["id"])
            self.assertTrue(e["vfx_intent"] and e["sfx_intent"], e["id"])
            if e["id"] in BASE:
                self.assertEqual(e["genres"], IDS, e["id"])
                self.assertTrue(e["base"])
        for gid in IDS + MOD_IDS:
            own = [e for e in self.ev["events"] if not e["base"] and (gid in e["genres"] or gid in e["modifiers"])]
            self.assertGreaterEqual(len(own), 3, gid)

    def check(self, combo, prim, events):
        a = resolve(set(combo), prim, events)
        self.assertEqual(a, resolve(set(reversed(combo)), prim, list(reversed(events))))
        want = {e["id"] for e in events if e["base"] or set(e["genres"]) & set(combo) or set(e["modifiers"]) & set(combo)}
        self.assertEqual(set(a), want)
        for b in BASE:
            self.assertIn(b, a)
        return a

    def test_all_sets_of_one_to_three_ids(self):
        events = self.ev["events"]
        allids = IDS + MOD_IDS
        n = 0
        for k in (1, 2, 3):
            for combo in itertools.combinations(allids, k):
                genres = [g for g in combo if g in IDS]
                if not genres:
                    with self.assertRaises(ValueError):
                        resolve(set(combo), None, events)
                    continue
                for prim in genres:
                    self.check(list(combo), prim, events)
                    n += 1
        self.assertGreater(n, 2000)

    def test_sampled_large_sets_and_locality(self):
        events = self.ev["events"]
        rnd = random.Random(20261127)
        allids = IDS + MOD_IDS
        for _ in range(1500):
            k = rnd.randint(4, len(allids))
            combo = rnd.sample(allids, k)
            genres = [g for g in combo if g in IDS]
            if not genres:
                continue
            prim = rnd.choice(genres)
            a = self.check(combo, prim, events)
            # locality: adding a genre that an event does not list (and that is not primary) never changes that event's slot
            extra = [g for g in IDS if g not in combo]
            if extra:
                g = rnd.choice(extra)
                b = resolve(set(combo) | {g}, prim, events)
                for e in events:
                    if e["id"] in a and g not in e["genres"]:
                        self.assertEqual(a[e["id"]], b[e["id"]], (e["id"], g))
            # modifiers never own a variant slot
            for slot in a.values():
                self.assertFalse(any(slot.endswith("@" + m) for m in MOD_IDS))

    def test_hybrid_rules_name_modifiers_and_verification(self):
        h = self.ev["hybrid_rules"]
        self.assertIn("modifier_order", h["precedence"])
        self.assertIn("without a genre", h["active_set"])
        self.assertIn("never enumerate", h["verification"])


class WglManifest(unittest.TestCase):
    def test_manifest_columns_targets_and_slots(self):
        p = os.path.join(GDIR, "effects-asset-manifest.csv")
        with open(p, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        ev = load_events()
        evs = {e["id"] for e in ev["events"]}
        surf = {s["id"] for s in ev["surfaces"]}
        self.assertEqual(list(rows[0].keys()) if rows else [], ["sciezka", "silnik", "wtyczka", "typ", "wykrycie", "rozmiar_B", "tag_licencji",
                                                             "zrodlo_licencji", "cel", "slot", "zdarzenie", "powierzchnia", "uwagi"])
        for r in rows:
            self.assertIn(r["cel"], CELE)
            self.assertTrue(r["sciezka"].startswith("<UE_ROOT_5_"), r["sciezka"])
            if r["tag_licencji"] == "licencja_nieznana":
                self.assertEqual(r["cel"], "tylko_testy")
            if r["tag_licencji"] in ("producent_1_1", "pochodny_od_producenta"):
                self.assertNotEqual(r["cel"], "repo_szablonu_LFS")
            if r["zdarzenie"]:
                self.assertIn(r["zdarzenie"], evs)
            if r["powierzchnia"]:
                self.assertIn(r["powierzchnia"], surf)
            head = r["slot"].split(".")[0]
            self.assertTrue(head in evs or head in ("surface", "do_oceny"), r["slot"])




class MobaAndPresets(unittest.TestCase):
    def test_moba_everywhere(self):
        cat, acc, ev = load_json("genres.json"), load_json("genre-acceptance.json"), load_events()
        g = {x["id"]: x for x in cat["genres"]}["moba"]
        self.assertEqual((g["kind"], g["game_feature_plugin_proposal"], g["automation_test_prefix"], g["readme_line"]),
                         ("genre", "GenreMoba", "Genre.moba.", "genre_id: moba"))
        self.assertIn("moba", cat["genre_order"])
        self.assertEqual(acc["genres"]["moba"]["plugin_name_proposal"], "GenreMoba")
        self.assertIn("moba", ev["genre_order"])
        own = [e["id"] for e in ev["events"] if not e.get("base") and "moba" in e["genres"]]
        self.assertGreaterEqual(len(own), 6, own)
        self.assertIn("## moba", rd(".claude", "docs", "genres", "GENRE_CATALOGUE.md").replace("## `moba`", "## moba"))
        self.assertIn("<!-- genre:moba -->", rd(".claude", "docs", "templates", "game-design-document-genre.md"))
        for s in ("start", "brainstorm"):
            t = rd(".claude", "skills", s, "SKILL.md")
            self.assertIn("`moba`", t, s)
            self.assertIn("presets", t, s)

    def test_presets_reference_existing_ids(self):
        cat = load_json("genres.json")
        presets = cat["presets"]
        self.assertIsInstance(presets, list)
        ids = [p["id"] for p in presets]
        self.assertEqual(len(ids), len(set(ids)))
        for need in ("online_shooter", "battle_royale"):
            self.assertIn(need, ids)
        genres, mods = set(cat["genre_order"]), set(cat["modifier_order"])
        for p in presets:
            self.assertTrue(re.fullmatch(r"[a-z][a-z0-9_]*", p["id"]), p["id"])
            self.assertTrue(p["label_pl"].strip(), p["id"])
            self.assertIn(p["main_genre"], genres, p["id"])
            self.assertTrue(set(p.get("main_genre_alternatives", [])) <= genres, p["id"])
            self.assertTrue(set(p.get("other_genres", [])) <= genres, p["id"])
            self.assertTrue(set(p["modifiers"]) <= mods, p["id"])
            self.assertNotIn(p["main_genre"], p.get("other_genres", []), p["id"])
            self.assertNotIn(p["id"], genres | mods, "preset id must not shadow a catalogue id")
        by = {p["id"]: p for p in presets}
        self.assertEqual(by["online_shooter"]["main_genre"], "fps")
        self.assertIn("tpp_action", by["online_shooter"]["main_genre_alternatives"])
        self.assertEqual(by["online_shooter"]["modifiers"], ["multiplayer_online"])
        self.assertEqual({by["battle_royale"]["main_genre"]} | set(by["battle_royale"]["main_genre_alternatives"]), {"fps", "tpp_action"})
        self.assertEqual(set(by["battle_royale"]["modifiers"]), {"multiplayer_online", "open_world"})
        self.assertNotIn("mmo", ids)

if __name__ == "__main__":
    unittest.main()
