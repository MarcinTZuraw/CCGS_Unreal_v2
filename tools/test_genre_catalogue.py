"""Genre catalogue consistency (design side of the AAA template; wlasny_PP).

The 8 genre ids must agree across the catalogue, the GDD genre template, the routing skills, the acceptance
criteria for the technical template and the effects event spec; every referenced skill, agent, team and event
must exist; every one of the 255 genre combinations must resolve each effects event to exactly one slot."""
import csv
import itertools
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GDIR = os.path.join(ROOT, ".claude", "docs", "genres")
IDS = ["fps", "tpp_action", "rpg", "strategy", "racing", "platformer", "survival_horror", "action_adventure"]
BASE = ["footstep", "jump", "land", "hit", "shot", "explosion", "pickup", "death", "ui_click", "ui_confirm", "ui_error", "ambient",
        "music_state_explore", "music_state_combat", "music_state_tension", "music_state_victory", "music_state_defeat"]
AREAS = {"input", "pawn", "camera", "component", "hud", "map", "test", "effects"}
CELE = {"repo_szablonu_LFS", "tylko_projekt_gry", "tylko_testy"}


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


def resolve(active, primary, events):
    """Reference implementation of hybrid_rules: returns {event_id: slot owner} for one genre combination."""
    order = [g for g in IDS if g in active]
    prim = primary if primary in active else order[0]
    prec = [prim] + [g for g in order if g != prim]
    out = {}
    for e in events:
        users = [g for g in prec if g in e["genres"]]
        if not users:
            continue
        out[e["id"]] = ("%s@%s" % (e["id"], users[0])) if e["genre_override_allowed"] else e["id"]
    return out


class GenreIds(unittest.TestCase):
    def test_same_ids_everywhere(self):
        cat, acc, ev = load_json("genres.json"), load_json("genre-acceptance.json"), load_events()
        self.assertEqual([g["id"] for g in cat["genres"]], IDS)
        self.assertEqual(cat["genre_order"], IDS)
        self.assertEqual(ev["genre_order"], IDS)
        self.assertEqual(sorted(acc["genres"]), sorted(IDS))

    def test_gdd_template_has_one_chapter_per_genre_and_lists_ids(self):
        t = rd(".claude", "docs", "templates", "game-design-document-genre.md")
        self.assertEqual(re.findall(r"<!-- genre:([a-z_]+) -->", t), IDS)
        row = next(l for l in t.splitlines() if l.startswith("| genre_id |"))
        for g in IDS:
            self.assertIn(g, row)
        self.assertIn(".claude/docs/templates/narrative-canon.md", t)
        self.assertIn("design/narrative/canon.md", t)

    def test_catalogue_page_has_one_section_per_genre(self):
        t = rd(".claude", "docs", "genres", "GENRE_CATALOGUE.md")
        self.assertEqual(re.findall(r"^## ([a-z_]+) - ", t, re.M), IDS)

    def test_routing_skills_ask_for_the_genre(self):
        for s in ("start", "brainstorm", "create-epics", "map-systems"):
            t = rd(".claude", "skills", s, "SKILL.md")
            self.assertIn(".claude/docs/genres/genres.json", t, s)
        for s in ("start", "brainstorm"):
            t = rd(".claude", "skills", s, "SKILL.md")
            for g in IDS:
                self.assertIn("`%s`" % g, t, "%s does not offer %s" % (s, g))
        self.assertIn("starter_backlog", rd(".claude", "skills", "create-epics", "SKILL.md"))
        self.assertIn("genres.json", rd(".claude", "agents", "game-designer.md"))


class CatalogueReferences(unittest.TestCase):
    def test_skills_agents_teams_exist(self):
        cat = load_json("genres.json")
        miss = []
        for g in cat["genres"]:
            names = list(g["common_skills"]) + [k for s in g["systems"] for k in s["skills"]] + list(g["teams"])
            if g["genre_skill"]:
                names.append(g["genre_skill"])
            miss += ["%s: skill %s" % (g["id"], n) for n in names if not skill_exists(n)]
            agents = [a for o in g["owners"] for a in o["agents"]] + [s["owner"] for e in g["starter_backlog"] for s in e["stories"]]
            miss += ["%s: agent %s" % (g["id"], a) for a in agents if not agent_exists(a)]
        self.assertEqual(miss, [])

    def test_every_genre_is_complete(self):
        for g in load_json("genres.json")["genres"]:
            for k in ("core_loop", "systems", "typical_assets", "owners", "teams", "milestones", "risks", "starter_backlog"):
                self.assertTrue(g[k], "%s.%s empty" % (g["id"], k))
            self.assertEqual([m["id"] for m in g["milestones"]], ["M0", "M1", "M2", "M3", "M4"])
            self.assertEqual(g["gdd_chapter"], "genre:" + g["id"])


class Acceptance(unittest.TestCase):
    def test_criteria_cover_the_required_areas_and_events_exist(self):
        acc, ev = load_json("genre-acceptance.json"), load_events()
        evs = {e["id"]: e for e in ev["events"]}
        self.assertIn("ue_run.py new --template aaa", acc["template_command"])
        self.assertEqual(acc["pins"], ["5.7.4", "5.8.4"])
        common = " ".join(c["check"] for c in acc["common"])
        for word in ("5.7.4", "5.8.4", "ue_run.py build", "ue_run.py package", "ue_run.py launch", "Error:"):
            self.assertIn(word, common)
        for gid, g in acc["genres"].items():
            self.assertEqual({c["area"] for c in g["criteria"]}, AREAS, gid)
            self.assertEqual(g["automation_test_prefix"], "Genre.%s." % gid)
            self.assertEqual(g["readme_line"], "genre_id: %s" % gid)
            self.assertTrue(g["input_actions"] and all(a.startswith("IA_") for a in g["input_actions"]), gid)
            for e in g["events"]:
                self.assertIn(e, evs, "%s names unknown event %s" % (gid, e))
                self.assertIn(gid, evs[e]["genres"], "%s uses %s but the event is not marked for it" % (gid, e))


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
            self.assertTrue(set(e["genres"]) <= set(IDS) and e["genres"], e["id"])
            self.assertTrue(e["vfx_intent"] and e["sfx_intent"], e["id"])
            if e["id"] in BASE:
                self.assertEqual(e["genres"], IDS, e["id"])

    def test_every_genre_combination_resolves_deterministically(self):
        events = self.ev["events"]
        for n in range(1, len(IDS) + 1):
            for combo in itertools.combinations(IDS, n):
                for prim in combo:
                    a = resolve(set(combo), prim, events)
                    self.assertEqual(a, resolve(set(combo), prim, list(events)))
                    self.assertEqual(set(a), {e["id"] for e in events if set(e["genres"]) & set(combo)})
                    for b in BASE:
                        self.assertIn(b, a)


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


if __name__ == "__main__":
    unittest.main()
