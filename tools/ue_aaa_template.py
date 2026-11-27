#!/usr/bin/env python3
"""ue_aaa_template.py - the CCGS AAA game skeleton (UE 5.7.4 / 5.8.4), stdlib only.

Used by `python tools/ue_run.py new --template aaa --name <Gra> --engine 5.7|5.8 --dir <folder> [--genre <id>]`.

  render(name, engine, dest, ...)   copy tools/templates/ue_aaa with tokens replaced; write configs, the effects tables
                                    (DT_FxEvents / DT_FxSlots JSON from effects-events.yaml), procedural sounds,
                                    the procedural racing car (glTF), the icon and the pl/en translation
  load_effects(path=None)           the effects spec of the genre catalog owner (.claude/docs/genres/effects-events.yaml)
  default_slots(spec)               default effect slots: every event x surface, genre variants; all wlasny_PP
  resolve(spec, slots, active, primary, event, surface)
                                    Python mirror of U<Name>FxSubsystem::ResolveFor (hybrid rules of the spec)

Tokens in template paths and files: __N__ project/module name, __NU__ upper-case name (API macro),
__BS__ / __IO__ Target.cs settings, __ENGINE__ 5.7|5.8, __ENGINEU__ 5_7|5_8.
Nothing here copies third-party content: every generated asset is wlasny_PP (made by this script). Assets from an
inventory are copied into a generated game project only by tools/fx_import.py (ue_run fx-import), with provenance.
"""
import base64
import csv
import json
import math
import random
import re
import struct
import uuid
import wave
import zlib
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
TEMPLATE = HERE / "templates" / "ue_aaa"
EFFECTS_SPEC = KIT / ".claude" / "docs" / "genres" / "effects-events.yaml"
GENRE_CATALOG = KIT / ".claude" / "docs" / "genres" / "genres.json"

# ------------------------------------------------------------------ genre catalogue (owned by the genre catalog owner)
# Hand-written genre plugins shipped in tools/templates/ue_aaa (deeper gameplay than the generated scaffold).
BUILTIN_GENRES = ["fps", "tpp_action", "rpg", "strategy", "racing", "platformer", "survival_horror", "action_adventure"]
BUILTIN_PAWN = {"fps": "GenreFpsCharacter", "tpp_action": "GenreTppActionCharacter", "rpg": "GenreRpgCharacter",
                "strategy": "GenreStrategyCameraPawn", "racing": "GenreRacingVehicle", "platformer": "GenrePlatformerCharacter",
                "survival_horror": "GenreSurvivalHorrorCharacter", "action_adventure": "GenreActionAdventureCharacter"}
BUILTIN_NAMES = {
    "fps": ("First-person shooter", "Strzelanka FPP"),
    "tpp_action": ("Third-person action", "Akcja TPP"),
    "rpg": ("Role-playing game", "RPG"),
    "strategy": ("Strategy", "Strategia"),
    "racing": ("Racing", "Wyścigi"),
    "platformer": ("Platformer", "Platformówka"),
    "survival_horror": ("Survival horror", "Survival horror"),
    "action_adventure": ("Action-adventure", "Przygodowa akcji"),
}
BUILTIN_MUSIC = {"fps": "combat", "tpp_action": "combat", "rpg": "explore", "strategy": "explore", "racing": "combat",
                 "platformer": "explore", "survival_horror": "tension", "action_adventure": "explore"}
ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def pascal(gid):
    return "".join(p[:1].upper() + p[1:] for p in gid.split("_") if p)


def _items(v):
    """list of dicts or {id: dict} -> list of dicts with 'id'."""
    if isinstance(v, dict):
        return [dict(d, id=d.get("id", k)) if isinstance(d, dict) else {"id": k} for k, d in v.items()]
    return [d if isinstance(d, dict) else {"id": str(d)} for d in (v or [])]


def _key_like(data, word):
    """Top-level keys of data whose name contains word (tolerant of the catalogue owner's final key names)."""
    return [k for k in data if word in k.lower()] if isinstance(data, dict) else []


def load_catalog(root=None):
    """The genre catalogue: genres.json + genre-acceptance.json of the genre catalog owner.

    Tolerant of the schema while it grows: entries may carry "kind": "genre" | "modifier" (default genre); modifiers may
    also sit under any top-level key containing "modif"; presets under any key containing "preset" (each with an id, a
    genre and a list of modifiers under a key containing "mod"). Returns a dict with genres (ordered ids), modifiers,
    meta {id: entry}, acceptance {id: entry}, presets {id: {"genre", "modifiers", ...}}, source paths and problems."""
    d = (Path(root) / ".claude" / "docs" / "genres") if root else GENRE_CATALOG.parent
    cat = {"genres": [], "modifiers": [], "meta": {}, "acceptance": {}, "presets": {}, "problems": [], "dir": str(d),
           "found": False}
    gj, aj = d / "genres.json", d / "genre-acceptance.json"
    data = json.loads(gj.read_text(encoding="utf-8")) if gj.is_file() else {}
    acc = json.loads(aj.read_text(encoding="utf-8")) if aj.is_file() else {}
    cat["found"] = bool(data)
    entries = _items(data.get("genres") if isinstance(data, dict) else data)
    for k in _key_like(data, "modif"):
        entries += [dict(e, kind=e.get("kind", "modifier")) for e in _items(data[k])]
    order = data.get("genre_order") if isinstance(data, dict) else None
    seen = set()
    for e in entries:
        gid = e.get("id")
        if not gid or gid in seen:
            continue
        if not ID_RE.match(gid):
            cat["problems"].append("catalogue id %r is not snake_case" % gid)
            continue
        seen.add(gid)
        kind = (e.get("kind") or "genre").lower()
        cat["meta"][gid] = dict(e, kind=kind)
        (cat["modifiers"] if kind == "modifier" else cat["genres"]).append(gid)
    if order:
        known = [g for g in order if g in cat["genres"]]
        cat["genres"] = known + [g for g in cat["genres"] if g not in known]
    morder = data.get("modifier_order") if isinstance(data, dict) else None
    if morder:
        known = [m for m in morder if m in cat["modifiers"]]
        cat["modifiers"] = known + [m for m in cat["modifiers"] if m not in known]
    ag = _items(acc.get("genres")) if isinstance(acc, dict) else []
    for k in _key_like(acc, "modif"):
        ag += _items(acc[k])
    cat["acceptance"] = {a["id"]: a for a in ag if a.get("id")}
    for k in _key_like(data, "preset") + _key_like(acc, "preset"):
        for p in _items((data if k in data else acc)[k]):
            mods = p.get("modifiers") if isinstance(p.get("modifiers"), list) else \
                next((p[m] for m in p if "mod" in m.lower() and isinstance(p[m], list)), [])
            genre = p.get("main_genre") or p.get("genre") or p.get("genre_id") or p.get("base")
            others = p.get("other_genres") or []
            alts = p.get("main_genre_alternatives") or []
            if p.get("id") and genre:
                cat["presets"][p["id"]] = dict(p, genre=genre, modifiers=list(mods), other_genres=list(others),
                                               alternatives=list(alts))
    if not cat["genres"]:
        cat["genres"] = list(BUILTIN_GENRES)
        cat["problems"].append("genre catalogue not found or empty; using the built-in 8 genres")
    return cat


def _plugin_name(cat, gid, kind="genre"):
    a = cat["acceptance"].get(gid, {})
    m = cat["meta"].get(gid, {})
    prop = a.get("plugin_name_proposal") or a.get("plugin") or m.get("game_feature_plugin_proposal")
    want = ("Mod" if kind == "modifier" else "Genre") + pascal(gid)
    return prop if prop and prop.startswith(("Genre", "Mod")) else want


def _label(cat, gid):
    m = cat["meta"].get(gid, {})
    en = BUILTIN_NAMES.get(gid, (None,))[0] or m.get("label_en") or gid.replace("_", " ").capitalize()
    pl = BUILTIN_NAMES.get(gid, (None, None))[1] or m.get("label_pl") or en
    return en, pl


def use_catalog(root=None):
    """(Re)bind the genre model of this module to the catalogue under root (default: this kit). Returns the catalogue."""
    global CATALOG, GENRES, MODIFIERS, PRESETS, PLUGINS, MOD_PLUGINS, SCAFFOLD_GENRES, PAWN_CLASS, PAWNS, FEATURE_CLASS
    global MOD_COMPONENT, GENRE_NAMES, MUSIC
    CATALOG = load_catalog(root)
    GENRES, MODIFIERS, PRESETS = CATALOG["genres"], CATALOG["modifiers"], CATALOG["presets"]
    PLUGINS = {g: _plugin_name(CATALOG, g) for g in GENRES}
    MOD_PLUGINS = {m: _plugin_name(CATALOG, m, "modifier") for m in MODIFIERS}
    SCAFFOLD_GENRES = [g for g in GENRES if not (TEMPLATE / "Plugins" / "GameFeatures" / PLUGINS[g]).is_dir()]
    PAWN_CLASS = {g: BUILTIN_PAWN.get(g, PLUGINS[g] + "Character") for g in GENRES}
    PAWNS = {g: "/Script/%s.%s" % (PLUGINS[g], PAWN_CLASS[g]) for g in GENRES}
    FEATURE_CLASS = {g: "/Script/%s.%sFeature" % (PLUGINS[g], PLUGINS[g]) for g in GENRES}
    MOD_COMPONENT = {m: "/Script/%s.%sComponent" % (MOD_PLUGINS[m], MOD_PLUGINS[m]) for m in MODIFIERS}
    GENRE_NAMES = {g: _label(CATALOG, g) for g in GENRES + MODIFIERS}
    MUSIC = {g: BUILTIN_MUSIC.get(g, "explore") for g in GENRES}
    return CATALOG


use_catalog()
CURSOR = {"strategy"}
DEFAULT_GENRE = "fps"


def plugin_map(g):
    p = PLUGINS[g]
    return "/%s/Maps/L_%s_Test" % (p, p)


def plugin_experience(g):
    p = PLUGINS[g]
    return "/%s/Experiences/DA_Exp_%s" % (p, g)


LICENCES = ["wlasny_PP", "producent_1_1", "pochodny_od_producenta", "licencja_nieznana", "cc0", "mit"]
SHIPPING_LICENCES = ["wlasny_PP", "producent_1_1", "pochodny_od_producenta", "cc0", "mit"]
# Only these may be committed to the CCGS template (through LFS); everything else lives in game projects only.
REPO_LICENCES = {"wlasny_PP", "cc0", "mit"}
SYNC_ENUM = {"same_trigger": "SameTrigger", "anim_notify": "AnimNotify", "distance_delay": "DistanceDelay",
             "sfx_lead": "SfxLead", "loop_bound": "LoopBound", "state_change": "StateChange",
             "beat_quantised": "BeatQuantised"}


# ------------------------------------------------------------------ effects spec (owned by the genre catalog owner)
def find_effects(root=None):
    p = Path(root) / ".claude" / "docs" / "genres" / "effects-events.yaml" if root else EFFECTS_SPEC
    return p if p.is_file() else None


def parse_effects(text):
    """JSON-compatible YAML: drop the leading # comment lines, then json.loads (format_note of the spec)."""
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
    spec = json.loads(body)
    for k in ("genre_order", "surfaces", "concurrency_classes", "attenuation_classes", "buses", "ducking", "events"):
        if k not in spec:
            raise ValueError("effects spec has no %r" % k)
    spec.setdefault("modifier_order", [])
    for e in spec["events"]:
        e.setdefault("genres", [])
        e.setdefault("modifiers", [])
    return spec


def load_effects(path=None):
    p = Path(path) if path else find_effects()
    if not p or not p.is_file():
        raise FileNotFoundError("effects-events.yaml not found (expected .claude/docs/genres/effects-events.yaml of the kit)")
    return parse_effects(p.read_text(encoding="utf-8"))


def surfaces(spec):
    return [s["id"] for s in spec["surfaces"]]


def events_by_id(spec):
    return {e["id"]: e for e in spec["events"]}


def load_catalog_ids(root=None):
    """Genre and modifier ids of genres.json of the genre catalog owner, genres first (None when missing)."""
    p = Path(root) / ".claude" / "docs" / "genres" / "genres.json" if root else GENRE_CATALOG
    if not p.is_file():
        return None
    cat = load_catalog(root) if root else load_catalog()
    return (cat["genres"] + cat["modifiers"]) or None


# ------------------------------------------------------------------ hybrid resolution (mirror of the C++ subsystem)
def precedence(active, primary, order):
    act = [g for g in order if g in active]
    prim = primary if primary in act else (act[0] if act else None)
    return ([prim] if prim else []) + [g for g in act if g != prim]


def event_set(spec, active):
    """Base events plus the events of every active genre and modifier."""
    return [e["id"] for e in spec["events"]
            if e.get("base") or any(g in active for g in e["genres"]) or any(m in active for m in e.get("modifiers") or [])]


def slot_key(event, surface=None, genre=None):
    return event + ("." + surface if surface else "") + ("@" + genre if genre else "")


class _Ctx:
    def __init__(self, spec):
        self.events = events_by_id(spec)
        self.surfaces = set(surfaces(spec))
        self.order = spec["genre_order"]


def resolve(spec, slots, active, primary, event, surface=None, ctx=None):
    """-> (slot_key or None, fallback_level). slots: dict key -> slot row. Same rules as ResolveFor."""
    ctx = ctx or _Ctx(spec)
    ev = ctx.events.get(event)
    if not ev:
        return None, -1
    order = precedence(active, primary, ctx.order)
    surf = None
    if ev.get("surface_dependent"):
        surf = surface if surface in ctx.surfaces else "default"
    music = ev["category"] == "music"
    if ev.get("genre_override_allowed") or music:
        for i, g in enumerate(order):
            if music and i > 0:
                break
            if not music and g not in ev["genres"]:
                continue  # locality: only active genres that list the event supply its variant
            for k in ([slot_key(event, surf, g)] if surf else []) + [slot_key(event, "default" if surf else None, g)] + \
                    ([slot_key(event, None, g)] if surf else []):
                if k in slots:
                    return k, 0
    if surf:
        k = slot_key(event, surf)
        if k in slots:
            return k, 2 if surf == "default" else 1
        if slot_key(event, "default") in slots:
            return slot_key(event, "default"), 2
    k = slot_key(event)
    return (k, 2) if k in slots else (None, -1)


HYBRID_MAX_EXHAUSTIVE = 3   # every set of 1..3 ids (hybrid_rules.verification of the spec)
HYBRID_SAMPLE = 300         # plus a seeded sample of larger sets
HYBRID_SEED = 20261127


def verification_sets(spec, max_size=HYBRID_MAX_EXHAUSTIVE, sample=HYBRID_SAMPLE, seed=HYBRID_SEED):
    """Active sets checked instead of all 2^n subsets: every set of 1..max_size ids over genres + modifiers that holds at
    least one genre, then `sample` seeded random larger sets. Returns (exhaustive, sampled) lists of id lists."""
    import random
    genres, mods = list(spec["genre_order"]), list(spec.get("modifier_order") or [])
    ids = genres + mods
    exhaustive = [list(c) for n in range(1, min(max_size, len(ids)) + 1) for c in combinations(ids, n)
                  if any(i in genres for i in c)]
    rnd = random.Random(seed)
    sampled, seen = [], set(tuple(c) for c in exhaustive)
    lo = max_size + 1
    tries = 0
    while len(sampled) < sample and lo <= len(ids) and tries < sample * 20:
        tries += 1
        n = rnd.randint(lo, len(ids))
        c = [i for i in ids if i in set(rnd.sample(ids, n))]
        if not any(i in genres for i in c) or tuple(c) in seen:
            continue
        seen.add(tuple(c))
        sampled.append(c)
    return exhaustive, sampled


def _slot_ok(row):
    return bool(row) and bool(row.get("Sound")) and (row.get("BurstCount", 0) > 0 or bool(row.get("bScreenVfx")) or bool(row.get("Niagara")))


def check_hybrids(spec, slots, primary=None):
    """hybrid_rules.verification: every set of 1-3 ids with every genre of the set as primary, a seeded sample of
    larger sets, plus order independence and locality. Every event of the event set x every surface must resolve to a
    slot with VFX and SFX. Returns (problems, resolutions checked, stats)."""
    problems, checked = [], 0
    surfs = surfaces(spec)
    ctx = _Ctx(spec)
    genres = set(spec["genre_order"])
    cache = {}

    def res(active, prim, e, s):
        ev = ctx.events[e]
        if ev["category"] == "music":
            key = (e, s, prim if prim in active else next(g for g in ctx.order if g in active))
        elif ev.get("genre_override_allowed"):
            key = (e, s, tuple(precedence(active, prim, ctx.order)))
        else:
            key = (e, s)
        if key not in cache:
            cache[key] = resolve(spec, slots, active, prim, e, s, ctx)[0]
        return cache[key]

    exhaustive, sampled = verification_sets(spec)
    runs = 0
    for i, active in enumerate(exhaustive + sampled):
        prims = [g for g in active if g in genres]
        if i >= len(exhaustive):
            prims = [prims[i % len(prims)]]
        for prim in prims:
            runs += 1
            for e in event_set(spec, active):
                for s in (surfs if ctx.events[e].get("surface_dependent") else [None]):
                    k = res(active, prim, e, s)
                    checked += 1
                    if not _slot_ok(slots.get(k) if k else None):
                        problems.append("%s (primary %s) %s %s -> %s" % ("+".join(active), prim, e, s, k))
    # structural properties on the sample: order independence and locality
    for i, active in enumerate(sampled):
        prim = [g for g in active if g in genres][i % len([g for g in active if g in genres])]
        rev = list(reversed(active))
        for e in event_set(spec, active):
            ev = ctx.events[e]
            s = surfs[i % len(surfs)] if ev.get("surface_dependent") else None
            a = resolve(spec, slots, active, prim, e, s, ctx)[0]
            if resolve(spec, slots, rev, prim, e, s, ctx)[0] != a:
                problems.append("order dependence: %s %s" % ("+".join(active), e))
            local = [prim] + [g for g in active if g != prim and g in ev["genres"]]
            if resolve(spec, slots, local, prim, e, s, ctx)[0] != a:
                problems.append("locality: %s %s" % ("+".join(active), e))
    stats = {"exhaustive_sets": len(exhaustive), "sampled_sets": len(sampled), "primary_runs": runs,
             "max_exhaustive_size": HYBRID_MAX_EXHAUSTIVE, "seed": HYBRID_SEED}
    return problems, checked, stats


# ------------------------------------------------------------------ sounds (wlasny_PP, synthesised)
RATE = 22050


def _env(i, n, attack=0.005, release=None):
    t = i / RATE
    a = min(1.0, t / attack) if attack > 0 else 1.0
    r = 1.0 - i / n if release is None else math.exp(-t / release)
    return a * r


def _noise_burst(dur, cutoff, decay, seed, gain=0.8, pitch_sweep=0.0, tone=0.0):
    rnd = random.Random(seed)
    n = int(dur * RATE)
    out, lp, phase = [], 0.0, 0.0
    alpha = min(1.0, 2 * math.pi * cutoff / RATE)
    for i in range(n):
        lp += alpha * (rnd.uniform(-1, 1) - lp)
        s = lp
        if tone:
            f = tone * (1 + pitch_sweep * i / n)
            phase += 2 * math.pi * f / RATE
            s = 0.6 * s + 0.4 * math.sin(phase)
        out.append(s * gain * _env(i, n, release=decay))
    return out


def _tones(freqs, note, gain=0.5, shape="sine", decay=0.12):
    out = []
    for f in freqs:
        n = int(note * RATE)
        ph = 0.0
        for i in range(n):
            ph += 2 * math.pi * f / RATE
            s = math.sin(ph) if shape == "sine" else (1.0 if math.sin(ph) > 0 else -1.0) * 0.5
            out.append(s * gain * _env(i, n, release=decay))
    return out


def _loop(dur, chords, bpm, seed, dark=False, pad_gain=0.25, beat=True):
    """Seamless music loop: pad chords + optional soft kick; length is a whole number of bars."""
    rnd = random.Random(seed)
    n = int(dur * RATE)
    beat_len = 60.0 / bpm
    out = [0.0] * n
    bar = int(beat_len * 4 * RATE)
    for i in range(n):
        chord = chords[(i // bar) % len(chords)]
        t = i / RATE
        s = sum(math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t) for f in chord) / (len(chord) * 1.3)
        out[i] = s * pad_gain * (0.8 + 0.2 * math.sin(2 * math.pi * t / (beat_len * 8)))
        if beat:
            bt = (t % beat_len)
            out[i] += 0.35 * math.sin(2 * math.pi * (55 + 90 * math.exp(-bt * 30)) * bt) * math.exp(-bt * 9)
        if dark:
            out[i] += 0.04 * rnd.uniform(-1, 1)
    return out


def _wind(dur, seed, rain=False):
    rnd = random.Random(seed)
    n = int(dur * RATE)
    out, lp = [], 0.0
    for i in range(n):
        t = i / RATE
        cutoff = 300 + 250 * math.sin(2 * math.pi * t / dur * 2)
        alpha = 2 * math.pi * cutoff / RATE
        lp += alpha * (rnd.uniform(-1, 1) - lp)
        s = lp * 1.6
        if rain:
            s = 0.5 * s + (0.25 * rnd.uniform(-1, 1) if rnd.random() < 0.02 else 0.03 * rnd.uniform(-1, 1))
        # cross-fade the ends so the loop is seamless
        edge = min(i, n - i) / (0.25 * RATE)
        out.append(s * min(1.0, edge) * 0.6)
    return out



# Surface character: low-pass cutoff (Hz), decay (s), tonal ring (Hz, 0 = none).
SURFACE_SOUND = {"concrete": (2500, 0.05, 0), "metal": (5000, 0.12, 900), "wood": (1400, 0.07, 300), "dirt": (900, 0.06, 0),
                 "grass": (3500, 0.04, 0), "water": (1800, 0.10, 0), "sand": (1100, 0.05, 0), "snow": (700, 0.06, 0),
                 "glass": (7000, 0.10, 2400), "flesh": (700, 0.08, 120), "asphalt": (2200, 0.045, 0), "stone": (3000, 0.06, 180),
                 "mud": (600, 0.09, 0), "gravel": (4200, 0.07, 0), "ice": (6000, 0.08, 1500), "fabric": (1200, 0.035, 0),
                 "plastic": (3200, 0.05, 600), "default": (2000, 0.05, 0)}
SURFACE_RGB = {"concrete": (0.6, 0.6, 0.6), "metal": (1.0, 0.85, 0.4), "wood": (0.55, 0.35, 0.15), "dirt": (0.4, 0.28, 0.15),
               "grass": (0.3, 0.7, 0.2), "water": (0.3, 0.5, 1.0), "sand": (0.85, 0.75, 0.5), "snow": (0.95, 0.95, 1.0),
               "glass": (0.7, 0.9, 1.0), "flesh": (0.6, 0.1, 0.1), "asphalt": (0.2, 0.2, 0.22), "stone": (0.5, 0.48, 0.45),
               "mud": (0.3, 0.22, 0.12), "gravel": (0.55, 0.52, 0.48), "ice": (0.75, 0.9, 1.0), "fabric": (0.6, 0.3, 0.5),
               "plastic": (0.9, 0.4, 0.2), "default": (0.7, 0.7, 0.7)}
GENRE_RGB = {"fps": (1.0, 0.7, 0.2), "tpp_action": (1.0, 0.3, 0.2), "rpg": (0.6, 0.4, 1.0), "strategy": (0.3, 0.8, 1.0),
             "racing": (1.0, 0.9, 0.3), "platformer": (1.0, 0.85, 0.1), "survival_horror": (0.6, 0.05, 0.05),
             "action_adventure": (0.3, 1.0, 0.5)}
# Surface-dependent events -> sound family per surface (step_<surface> | impact_<surface>) or one own sound.
SURFACE_FAMILY = {"footstep": "step", "jump": "step", "land": "step", "dodge": "step", "mantle": "step", "climb_grab": "step",
                  "build_place": "impact", "hit": "impact", "death": "impact", "ability_impact": "impact",
                  "vehicle_collision": "impact", "shell_casing": "impact", "door_open": "impact"}
SURFACE_PITCH = {"jump": 1.2, "land": 0.8, "dodge": 1.1, "mantle": 0.9, "climb_grab": 1.05, "death": 0.7, "shell_casing": 1.8,
                 "ability_impact": 0.85, "vehicle_collision": 0.6, "build_place": 0.9, "door_open": 0.75}
MUSIC_CHORDS = {"explore": ([[262, 330, 392], [220, 262, 330], [175, 220, 262], [196, 247, 294]], 120, True, False),
                "combat": ([[147, 175, 220], [131, 165, 196]], 120, True, False),
                "tension": ([[110, 117, 165], [104, 110, 156]], 60, False, True),
                "victory": ([[262, 330, 392], [349, 440, 523], [392, 494, 587], [523, 659, 784]], 120, True, False),
                "defeat": ([[220, 262, 330], [196, 233, 294], [175, 208, 262], [165, 196, 247]], 60, False, True)}
GENRE_TRANSPOSE = {"fps": -2, "tpp_action": 0, "rpg": 3, "strategy": 5, "racing": 2, "platformer": 7, "survival_horror": -5,
                   "action_adventure": 4}
FAST_GENRES = {"racing", "platformer"}
SHOT_VARIANT = {"fps": (6000, 0.06, 110), "tpp_action": (4500, 0.08, 140), "rpg": (1600, 0.15, 400), "strategy": (3000, 0.1, 90),
                "racing": (2500, 0.1, 70), "platformer": (0, 0, 0), "survival_horror": (5000, 0.09, 100),
                "action_adventure": (2000, 0.12, 300)}
PICKUP_VARIANT = ["platformer", "rpg", "survival_horror"]
MUSIC_LOOP_SECONDS = 4.0


def shot_variant(g):
    """(cutoff Hz, decay s, tone Hz) of the genre's shot sound; genres without a hand-tuned value get a stable one."""
    if g in SHOT_VARIANT:
        return SHOT_VARIANT[g]
    h = zlib.crc32(g.encode())
    return (1500 + h % 4500, 0.06 + (h >> 8) % 10 / 100.0, 80 + (h >> 16) % 300)


def _music(state, genre=None):
    chords, bpm, beat, dark = MUSIC_CHORDS[state]
    k = 2 ** (GENRE_TRANSPOSE.get(genre, 0) / 12.0)
    if beat and genre in FAST_GENRES:
        bpm = 240  # loop length stays a whole number of bars (4 s = 4 bars at 240, 2 at 120, 1 at 60)
    seed = zlib.crc32(("%s|%s" % (state, genre)).encode()) & 0xFFFF
    return _loop(MUSIC_LOOP_SECONDS, [[f * k for f in c] for c in chords], bpm, seed, dark=dark, beat=beat)


def _event_sounds():
    """Own sounds of events that do not depend on the surface (lazily evaluated recipes)."""
    nb, tn = _noise_burst, _tones
    return {
        "shot": lambda: nb(0.3, 6000, 0.06, 3, 1.0, -0.6, tone=110),
        "explosion": lambda: nb(1.6, 400, 0.45, 5, 1.0, -0.8, tone=50),
        "pickup": lambda: tn([660, 880, 1320], 0.08, 0.4, "sine", 0.1),
        "ui_click": lambda: tn([1400], 0.04, 0.35, "sine", 0.015),
        "ui_confirm": lambda: tn([700, 1050], 0.07, 0.35, "sine", 0.05),
        "ui_error": lambda: tn([300, 220], 0.09, 0.35, "square", 0.05),
        "ambient": lambda: _wind(8.0, 7),
        "damage_taken": lambda: nb(0.3, 900, 0.1, 6, 0.8, -0.5, tone=160),
        "heal": lambda: tn([523, 659, 784], 0.1, 0.3, "sine", 0.2),
        "weather_rain": lambda: _wind(8.0, 8, rain=True),
        "weather_wind": lambda: _wind(8.0, 9),
        "weather_thunder": lambda: nb(2.5, 250, 0.8, 10, 1.0, -0.3, tone=40),
        "reload": lambda: tn([1800, 1400], 0.06, 0.35, "square", 0.02) + [0.0] * 3000 + tn([2200], 0.05, 0.4, "square", 0.02),
        "dry_fire": lambda: tn([2600], 0.03, 0.3, "square", 0.01),
        "bullet_whiz": lambda: nb(0.25, 3000, 0.1, 11, 0.5, 1.2, tone=900),
        "melee_swing": lambda: nb(0.25, 1200, 0.12, 4, 0.5, 1.5),
        "block_parry": lambda: nb(0.3, 6000, 0.15, 12, 0.8, 0.0, tone=1200),
        "lock_on": lambda: tn([1200, 1600], 0.05, 0.3, "sine", 0.03),
        "ability_cast": lambda: nb(0.6, 2000, 0.3, 13, 0.6, 1.0, tone=330),
        "level_up": lambda: tn([523, 659, 784, 1047], 0.12, 0.4, "sine", 0.15),
        "quest_update": lambda: tn([784, 988], 0.1, 0.35, "sine", 0.1),
        "item_equip": lambda: nb(0.15, 3000, 0.05, 14, 0.6, 0.0, tone=700),
        "unit_select": lambda: tn([880], 0.05, 0.3, "sine", 0.03),
        "unit_order": lambda: tn([660, 990], 0.05, 0.3, "sine", 0.03),
        "build_complete": lambda: tn([392, 523, 659], 0.1, 0.35, "sine", 0.1),
        "resource_gather": lambda: nb(0.2, 2500, 0.06, 15, 0.6, 0.0, tone=500),
        "alert_under_attack": lambda: tn([880, 660, 880, 660], 0.12, 0.4, "square", 0.08),
        "vehicle_engine": lambda: _engine(4.0),
        "vehicle_skid": lambda: _wind(4.0, 16, rain=True),
        "vehicle_boost": lambda: nb(0.8, 1500, 0.4, 17, 0.8, 1.0, tone=120),
        "countdown": lambda: tn([880], 0.15, 0.4, "sine", 0.1),
        "lap_complete": lambda: tn([659, 784, 1047], 0.1, 0.4, "sine", 0.1),
        "double_jump": lambda: tn([784, 1175], 0.06, 0.35, "square", 0.04),
        "collectible": lambda: tn([988, 1319], 0.07, 0.45, "square", 0.06),
        "checkpoint": lambda: tn([523, 784, 1047], 0.09, 0.4, "sine", 0.08),
        "spring_bounce": lambda: nb(0.3, 1500, 0.1, 18, 0.6, 2.0, tone=200),
        "hazard_kill": lambda: tn([392, 262, 196], 0.12, 0.4, "square", 0.08),
        "horror_stinger": lambda: nb(1.2, 3000, 0.6, 19, 1.0, -0.5, tone=233),
        "heartbeat": lambda: _heartbeat(4.0),
        "flashlight_toggle": lambda: tn([2200], 0.03, 0.35, "square", 0.01),
        "threat_detect": lambda: nb(0.9, 2000, 0.4, 20, 0.9, 0.6, tone=311),
        "craft": lambda: nb(0.4, 2500, 0.1, 21, 0.6, 0.0, tone=600),
        "door_creak": lambda: nb(0.9, 900, 0.5, 22, 0.6, 0.5, tone=180),
        "puzzle_solve": lambda: tn([523, 659, 784, 1047, 1319], 0.08, 0.35, "sine", 0.1),
        "secret_found": lambda: tn([784, 988, 1175, 1568], 0.1, 0.35, "sine", 0.12),
        "swim_splash": lambda: nb(0.5, 1800, 0.2, 23, 0.8),
    }


# Data-driven recipes for every event without a hand-tuned sound: one recipe per event category, varied per event id
# by a stable hash (wlasny_PP, synthesised). "tones" = short motif, "noise" = filtered burst, "loop" = bed for loop events.
CATEGORY_SOUND = {
    "combat": ("noise", 0.35, 4000, 0.12), "movement": ("noise", 0.2, 1800, 0.06), "interaction": ("noise", 0.3, 2500, 0.08),
    "environment": ("noise", 0.9, 900, 0.4), "construction": ("noise", 0.35, 2200, 0.1), "vehicle": ("noise", 0.6, 1500, 0.3),
    "ability": ("noise", 0.6, 2500, 0.3), "tension": ("noise", 1.0, 1200, 0.5), "sport": ("noise", 0.3, 3500, 0.08),
    "ui": ("tones", 0.05, "sine", 2), "feedback": ("tones", 0.08, "sine", 3), "progression": ("tones", 0.1, "sine", 4),
    "economy": ("tones", 0.07, "sine", 3), "command": ("tones", 0.05, "sine", 2), "cards": ("tones", 0.06, "square", 2),
    "puzzle": ("tones", 0.08, "sine", 3), "exploration": ("tones", 0.12, "sine", 4), "match": ("tones", 0.14, "square", 4),
    "race": ("tones", 0.1, "sine", 3), "network": ("tones", 0.06, "sine", 2), "rhythm": ("tones", 0.05, "square", 1),
}
CATEGORY_SOUND_DEFAULT = ("tones", 0.08, "sine", 2)
MAJOR = [0, 4, 7, 12, 16, 19]


def sound_recipe(ev):
    """(kind, params) of the synthesised sound of an event: hand-tuned ids use _event_sounds, the rest this recipe."""
    h = zlib.crc32(ev["id"].encode())
    if ev.get("sync") in ("loop_bound", "state_change"):
        return ("loop", {"seed": h & 0xFFFF, "rain": bool(h & 1)})
    kind = CATEGORY_SOUND.get(ev.get("category"), CATEGORY_SOUND_DEFAULT)
    if kind[0] == "noise":
        _, dur, cut, dec = kind
        return ("noise", {"dur": dur, "cutoff": cut * (0.7 + (h % 60) / 100.0), "decay": dec * (0.8 + ((h >> 6) % 40) / 100.0),
                          "seed": 400 + h % 1000, "sweep": ((h >> 12) % 21 - 10) / 10.0, "tone": 80 + (h >> 16) % 700})
    _, note, shape, n = kind
    root = 330.0 * 2 ** (((h >> 4) % 12) / 12.0)
    up = (h >> 9) & 1
    steps = MAJOR[:n] if up else list(reversed(MAJOR[:n]))
    return ("tones", {"freqs": [round(root * 2 ** (st / 12.0), 1) for st in steps], "note": note, "shape": shape})


def _render_recipe(r):
    kind, p = r
    if kind == "loop":
        return _wind(4.0, p["seed"], rain=p["rain"])
    if kind == "noise":
        return _noise_burst(p["dur"], p["cutoff"], p["decay"], p["seed"], 0.8, p["sweep"], tone=p["tone"])
    return _tones(p["freqs"], p["note"], 0.4, p["shape"], max(0.02, p["note"]))


def surface_family(ev):
    """Surface sound family (step_<surface> | impact_<surface>) of a surface-dependent event; None when the event keeps
    one own sound on every surface (hand-tuned sound or a loop such as a skid)."""
    if ev["id"] in SURFACE_FAMILY:
        return SURFACE_FAMILY[ev["id"]]
    if ev["id"] in _event_sounds() or ev.get("sync") in ("loop_bound", "state_change"):
        return None
    return "step" if ev.get("category") == "movement" else "impact"


def _engine(dur):
    n = int(dur * RATE)
    out, ph = [], 0.0
    for i in range(n):
        ph += 2 * math.pi * 55 / RATE
        out.append(0.4 * math.sin(ph) + 0.2 * math.sin(2 * ph) + 0.1 * math.sin(3 * ph + math.sin(ph * 0.5)))
    return out


def _heartbeat(dur):
    n = int(dur * RATE)
    out = [0.0] * n
    beat = int(RATE * 1.0)
    for start in range(0, n, beat):
        for off, amp in ((0, 0.9), (int(0.25 * RATE), 0.6)):
            for i in range(int(0.12 * RATE)):
                j = start + off + i
                if j < n:
                    t = i / RATE
                    out[j] += amp * math.sin(2 * math.pi * 50 * t) * math.exp(-t * 30)
    return out


def event_sound_ids(spec):
    """Own sound id per non-music, non-surface event of the spec: hand-tuned or data-driven recipe."""
    return sorted(e["id"] for e in spec["events"]
                  if e["category"] != "music" and (not e.get("surface_dependent") or surface_family(e) is None))


def variant_genres(spec, event, candidates):
    ev = events_by_id(spec).get(event)
    return [g for g in spec["genre_order"] if ev and g in ev["genres"] and g in candidates]


def sound_ids(spec):
    """Every sound id the default slots use (sound_specs builds exactly these)."""
    ids = ["step_" + s for s in surfaces(spec)] + ["impact_" + s for s in surfaces(spec)]
    ids += event_sound_ids(spec)
    ids += ["shot_" + g for g in variant_genres(spec, "shot", [g for g in spec["genre_order"] if shot_variant(g)[0]])]
    ids += ["pickup_" + g for g in variant_genres(spec, "pickup", PICKUP_VARIANT)]
    ids += ["music_" + st for st in MUSIC_CHORDS] + ["music_%s_%s" % (st, g) for st in MUSIC_CHORDS for g in spec["genre_order"]]
    return ids


def sound_specs(spec):
    """id -> sample list (wlasny_PP)."""
    s = {}
    for i, sf in enumerate(surfaces(spec)):
        cut, dec, tone = SURFACE_SOUND.get(sf, SURFACE_SOUND["default"])
        s["step_" + sf] = _noise_burst(0.18, cut, dec, 100 + i, 0.7, tone=tone)
        s["impact_" + sf] = _noise_burst(0.35, cut * 1.5, dec * 1.6, 200 + i, 0.9, -0.4, tone=tone * 1.5)
    hand = _event_sounds()
    evs = events_by_id(spec)
    for k in event_sound_ids(spec):
        s[k] = hand[k]() if k in hand else _render_recipe(sound_recipe(evs[k]))
    for g in variant_genres(spec, "shot", [g for g in spec["genre_order"] if shot_variant(g)[0]]):
        cut, dec, tone = shot_variant(g)
        s["shot_" + g] = _noise_burst(0.3, cut, dec, 300 + spec["genre_order"].index(g), 1.0, -0.6, tone=tone)
    pick = {"platformer": lambda: _tones([988, 1319], 0.07, 0.45, "square", 0.06),
            "rpg": lambda: _tones([523, 784, 1047], 0.09, 0.4, "sine", 0.12),
            "survival_horror": lambda: _noise_burst(0.2, 1500, 0.08, 24, 0.6, 0.0, tone=300)}
    for g in variant_genres(spec, "pickup", PICKUP_VARIANT):
        s["pickup_" + g] = pick[g]()
    for st in MUSIC_CHORDS:
        s["music_" + st] = _music(st)
        for g in spec["genre_order"]:
            s["music_%s_%s" % (st, g)] = _music(st, g)
    return s


def looping_sounds(spec):
    ev = events_by_id(spec)
    loop_events = {e for e, d in ev.items() if d["sync"] in ("loop_bound", "state_change")}
    return sorted(i for i in sound_ids(spec) if i.startswith("music_") or i in loop_events)


def write_wav(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(1e-6, max(abs(x) for x in samples))
    scale = 0.89 / peak if peak > 0.89 else 1.0
    frames = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * scale)) * 32767)) for x in samples)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(frames)



# ------------------------------------------------------------------ effects tables
def _rgb(rgb):
    return {"R": round(rgb[0], 3), "G": round(rgb[1], 3), "B": round(rgb[2], 3), "A": 1.0}


def snd(sid):
    return "/Game/FX/Audio/S_%s.S_%s" % (sid, sid)


def event_rows(spec):
    """DT_FxEvents rows (F<Name>FxEventDef), one per event id of the spec."""
    rows = []
    for e in spec["events"]:
        rows.append({"Name": e["id"], "Category": e["category"], "Genres": list(e["genres"]),
                     "Modifiers": list(e.get("modifiers") or []), "bBase": bool(e.get("base")),
                     "bSurfaceDependent": bool(e.get("surface_dependent")),
                     "bGenreOverrideAllowed": bool(e.get("genre_override_allowed")),
                     "Sync": SYNC_ENUM[e["sync"]], "OffsetMs": float(e.get("offset_ms", 0)), "Priority": int(e["priority"]),
                     "Concurrency": e["concurrency"], "Attenuation": e["attenuation"], "Bus": e["bus"]})
    return rows


# VFX recipe per event category: procedural burst (count, size, speed cm/s, lifetime s); att_2d events use screen VFX.
BURST = {"combat": (10, 1.0, 450, 0.5), "movement": (6, 0.6, 200, 0.5), "interaction": (8, 0.6, 250, 0.6),
         "environment": (30, 0.4, 120, 2.0), "vehicle": (8, 0.8, 300, 0.7), "ability": (16, 1.0, 400, 0.8),
         "construction": (12, 0.8, 250, 0.8), "economy": (6, 0.5, 200, 0.6), "feedback": (8, 0.6, 200, 0.6),
         "progression": (20, 0.8, 300, 1.0), "ui": (6, 0.4, 150, 0.4), "music": (4, 0.5, 60, 1.5),
         "tension": (12, 0.9, 80, 1.5), "sport": (10, 0.7, 350, 0.6), "rhythm": (8, 0.5, 250, 0.3),
         "cards": (10, 0.5, 200, 0.6), "network": (6, 0.5, 150, 0.8), "command": (6, 0.5, 200, 0.5),
         "race": (16, 0.8, 300, 0.8), "puzzle": (12, 0.6, 220, 0.7), "exploration": (18, 0.9, 150, 1.2),
         "match": (24, 1.0, 300, 1.2)}
BURST_DEFAULT = (8, 0.7, 250, 0.6)


def vfx_recipe(ev):
    """VFX of an event: ('screen', None) for 2D events, else ('burst', (count, size, speed, lifetime))."""
    if ev.get("attenuation") == "att_2d":
        return ("screen", None)
    b = BURST.get(ev.get("category"), BURST_DEFAULT)
    if ev["id"] == "explosion":
        b = (40, 1.6, 900, 1.2)
    elif ev["id"] == "weather_thunder":
        b = (4, 3.0, 50, 0.2)
    return ("burst", b)


def genre_rgb(g):
    if g in GENRE_RGB:
        return GENRE_RGB[g]
    h = zlib.crc32(g.encode())
    return (0.3 + (h % 70) / 100.0, 0.3 + ((h >> 8) % 70) / 100.0, 0.3 + ((h >> 16) % 70) / 100.0)


def _slot(ev, surface, genre, sound, pitch=1.0):
    loop = ev["sync"] in ("loop_bound", "state_change")
    kind, b = vfx_recipe(ev)
    screen = kind == "screen"
    count, size, speed, life = b or BURST_DEFAULT
    rgb = SURFACE_RGB.get(surface, SURFACE_RGB["default"]) if surface else (genre_rgb(genre) if genre else (0.9, 0.9, 0.9))
    vol = 0.6 if ev["category"] == "music" else 0.5 if ev["bus"] == "ambient" else 0.7 if ev["bus"] == "ui" else 1.0
    jitter = 0.0 if (loop or ev["bus"] in ("ui", "music")) else 0.03 if ev["id"] == "footstep" else 0.05
    key = slot_key(ev["id"], surface, genre)
    return key, {"Name": key.replace(".", "__").replace("@", "___"), "Event": ev["id"], "Surface": surface or "None",
                 "VariantGenre": genre or "None", "Niagara": "", "BurstColor": _rgb(rgb), "BurstCount": 0 if screen else count,
                 "BurstSize": size, "BurstSpeed": speed, "BurstLifetime": life, "bScreenVfx": screen, "Sound": snd(sound),
                 "Volume": vol, "Pitch": pitch, "PitchJitter": jitter, "CameraShake": "", "ShakeRadius": 0.0, "Decal": "",
                 "DecalSize": {"X": 8.0, "Y": 24.0, "Z": 24.0}, "Licence": "wlasny_PP",
                 "Source": "ccgs procedural (tools/ue_aaa_template.py)"}


def default_slots(spec):
    """slot key -> DT_FxSlots row. Every event x surface has VFX + SFX; variants: shot@genre, pickup@genre,
    music_state_*@genre (music set of the primary genre). All wlasny_PP."""
    slots = {}
    for ev in spec["events"]:
        e = ev["id"]
        if ev["category"] == "music":
            st = e.replace("music_state_", "")
            k, r = _slot(ev, None, None, "music_" + st)
            slots[k] = r
            for g in spec["genre_order"]:
                k, r = _slot(ev, None, g, "music_%s_%s" % (st, g))
                slots[k] = r
            continue
        if ev.get("surface_dependent"):
            fam = surface_family(ev)
            pitch = SURFACE_PITCH.get(e, 0.8 + (zlib.crc32(e.encode()) % 50) / 100.0)
            for i, sf in enumerate(surfaces(spec)):
                if fam:
                    k, r = _slot(ev, sf, None, "%s_%s" % (fam, sf), pitch)
                else:  # one own sound, pitch varied per surface
                    k, r = _slot(ev, sf, None, e, 0.85 + 0.3 * i / max(1, len(surfaces(spec)) - 1))
                slots[k] = r
            continue
        k, r = _slot(ev, None, None, e)
        slots[k] = r
        if e == "shot":
            for g in variant_genres(spec, "shot", [g for g in spec["genre_order"] if shot_variant(g)[0]]):
                k, r = _slot(ev, None, g, "shot_" + g)
                slots[k] = r
        if e == "pickup":
            for g in variant_genres(spec, "pickup", PICKUP_VARIANT):
                k, r = _slot(ev, None, g, "pickup_" + g)
                slots[k] = r
    return slots


def matrix_stats(spec, slots, hybrids=None):
    lic = {}
    for r in slots.values():
        lic[r["Licence"]] = lic.get(r["Licence"], 0) + 1
    st = {"events": len(spec["events"]), "surfaces": len(spec["surfaces"]), "slots": len(slots),
          "variant_slots": sum(1 for r in slots.values() if r["VariantGenre"] != "None"),
          "surface_slots": sum(1 for r in slots.values() if r["Surface"] != "None"),
          "concurrency_classes": len(spec["concurrency_classes"]), "buses": len(spec["buses"]),
          "ducking_rules": len(spec["ducking"]), "licences": lic, "rows": len(slots)}
    if hybrids is not None:
        hs = hybrids[2] if len(hybrids) > 2 else {}
        st["hybrid_combinations"] = hs.get("exhaustive_sets", 0) + hs.get("sampled_sets", 0)
        st["hybrid_exhaustive_sets"] = hs.get("exhaustive_sets", 0)
        st["hybrid_sampled_sets"] = hs.get("sampled_sets", 0)
        st["hybrid_primary_runs"] = hs.get("primary_runs", 0)
        st["hybrid_resolutions"] = hybrids[1]
        st["hybrid_problems"] = len(hybrids[0])
    st["genre_count"] = len(spec["genre_order"])
    st["modifier_count"] = len(spec.get("modifier_order") or [])
    return st


# ------------------------------------------------------------------ racing car (wlasny_PP, procedural glTF)
# (bone, forward x, lateral z) in glTF metres. Interchange maps glTF (x, y, z) to UE (X, Z, Y): glTF +X is the vehicle
# forward axis (UE +X, which Chaos vehicles drive along), glTF +Y is up, glTF z is lateral (UE Y, negative = left).
CAR_WHEELS = [("wheel_fl", 1.35, -0.85), ("wheel_fr", 1.35, 0.85), ("wheel_rl", -1.35, -0.85), ("wheel_rr", -1.35, 0.85)]
CAR_WHEEL_RADIUS = 0.35
# chassis (cx, cy, cz, sx, sy, sz) in glTF metres; the body starts above the wheel centres so only the wheels touch the road
CAR_BODY = [(0.0, 0.65, 0.0, 4.0, 0.5, 1.8), (-0.2, 1.1, 0.0, 1.8, 0.4, 1.5)]


def car_collision_box():
    """Single chassis box for the car physics asset in UE component space (cm): center and full size. The imported
    physics asset uses the engine default capsule fitted around body and wheels, which sticks out below the tyres and
    leaves the wheels in the air; Scripts/ccgs_aaa_setup.py replaces it with this box (U<Name>EditorSetup::SetBoxCollision)."""
    lo = [min(c[i] - s / 2 for c in CAR_BODY for s in [c[3 + i]]) for i in range(3)]
    hi = [max(c[i] + s / 2 for c in CAR_BODY for s in [c[3 + i]]) for i in range(3)]
    g2u = (0, 2, 1)  # UE axis k takes glTF axis g2u[k]
    center = [round((lo[g] + hi[g]) / 2 * 100, 2) for g in g2u]
    size = [round((hi[g] - lo[g]) * 100, 2) for g in g2u]
    return {"center": center, "size": size}


def _box(cx, cy, cz, sx, sy, sz):
    """24 vertices (flat normals), 36 indices."""
    pos, nrm, idx = [], [], []
    faces = [((1, 0, 0), (0, 1, 2)), ((-1, 0, 0), (0, 1, 2)), ((0, 1, 0), (1, 0, 2)), ((0, -1, 0), (1, 0, 2)),
             ((0, 0, 1), (2, 0, 1)), ((0, 0, -1), (2, 0, 1))]
    for n, (a, b, c) in faces:
        base = len(pos)
        sgn = n[a]
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for u, v in corners:
            p = [0.0, 0.0, 0.0]
            p[a] = sgn
            p[b] = u
            p[c] = v
            pos.append((cx + p[0] * sx / 2, cy + p[1] * sy / 2, cz + p[2] * sz / 2))
            nrm.append(n)
        # counter-clockwise seen from outside (glTF front faces)
        cross = [0, 0, 0]
        e1 = [0, 0, 0]; e1[b] = 1
        e2 = [0, 0, 0]; e2[c] = 1
        cross = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        same = sum(cross[i] * n[i] for i in range(3)) > 0
        quad = [0, 1, 2, 0, 2, 3] if same else [0, 2, 1, 0, 3, 2]
        idx += [base + q for q in quad]
    return pos, nrm, idx


def car_gltf():
    """Skeletal car: joints root + wheel_fl/fr/rl/rr (Chaos vehicle wheel bones), every vertex skinned to root so the
    generated physics asset gets one chassis body. glTF: +X forward, +Y up, z lateral, metres (see CAR_WHEELS)."""
    parts = list(CAR_BODY)
    parts += [(x, CAR_WHEEL_RADIUS, z, CAR_WHEEL_RADIUS * 2, CAR_WHEEL_RADIUS * 2, 0.25) for _, x, z in CAR_WHEELS]
    pos, nrm, idx = [], [], []
    for p in parts:
        a, b, c = _box(*p)
        idx += [i + len(pos) for i in c]
        pos += a
        nrm += b
    n = len(pos)
    joints = [("root", (0.0, 0.0, 0.0))] + [(w, (x, CAR_WHEEL_RADIUS, z)) for w, x, z in CAR_WHEELS]
    blob = bytearray()

    def add(data, align=4):
        while len(blob) % align:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        return off, len(data)
    views, accessors = [], []

    def acc(data, ctype, count, typ, target=None, mn=None, mx=None):
        off, ln = add(data)
        v = {"buffer": 0, "byteOffset": off, "byteLength": ln}
        if target:
            v["target"] = target
        views.append(v)
        a = {"bufferView": len(views) - 1, "componentType": ctype, "count": count, "type": typ}
        if mn is not None:
            a["min"], a["max"] = mn, mx
        accessors.append(a)
        return len(accessors) - 1
    a_pos = acc(b"".join(struct.pack("<3f", *p) for p in pos), 5126, n, "VEC3", 34962,
                [min(p[i] for p in pos) for i in range(3)], [max(p[i] for p in pos) for i in range(3)])
    a_nrm = acc(b"".join(struct.pack("<3f", *v) for v in nrm), 5126, n, "VEC3", 34962)
    a_jnt = acc(struct.pack("<4H", 0, 0, 0, 0) * n, 5123, n, "VEC4", 34962)
    a_wgt = acc(struct.pack("<4f", 1.0, 0.0, 0.0, 0.0) * n, 5126, n, "VEC4", 34962)
    a_idx = acc(b"".join(struct.pack("<H", i) for i in idx), 5123, len(idx), "SCALAR", 34963)
    ibm = b""
    for _, (x, y, z) in joints:
        ibm += struct.pack("<16f", 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1)
    a_ibm = acc(ibm, 5126, len(joints), "MAT4")
    nodes = [{"name": "SK_GenreRacingCar", "mesh": 0, "skin": 0}, {"name": "root", "children": [2, 3, 4, 5]}]
    nodes += [{"name": w, "translation": [x, y, z]} for w, (x, y, z) in joints[1:]]
    doc = {"asset": {"version": "2.0", "generator": "CCGS ue_aaa_template.py (wlasny_PP)"},
           "scene": 0, "scenes": [{"nodes": [0, 1]}], "nodes": nodes,
           "meshes": [{"name": "SK_GenreRacingCar", "primitives": [{"attributes": {"POSITION": a_pos, "NORMAL": a_nrm,
                       "JOINTS_0": a_jnt, "WEIGHTS_0": a_wgt}, "indices": a_idx, "material": 0}]}],
           "materials": [{"name": "M_GenreRacingCar", "pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.1, 0.05, 1.0],
                          "metallicFactor": 0.3, "roughnessFactor": 0.5}}],
           "skins": [{"name": "SK_GenreRacingCar_Skeleton", "joints": [1, 2, 3, 4, 5], "skeleton": 1, "inverseBindMatrices": a_ibm}],
           "accessors": accessors, "bufferViews": views,
           "buffers": [{"byteLength": len(blob), "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(blob)).decode()}]}
    return json.dumps(doc, indent=1) + "\n"


def icon_bytes():
    """A 256x256 PNG-in-ICO: dark disc with an orange ring (generated, no third-party art)."""
    size = 256
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            dx, dy = x - 127.5, y - 127.5
            d = math.hypot(dx, dy)
            if d > 124:
                raw += bytes((0, 0, 0, 0))
            elif d > 100:
                raw += bytes((240, 120, 30, 255))
            elif abs(dx) < 14 or abs(dy + 30) < 12 and abs(dx) < 60:
                raw += bytes((240, 240, 240, 255))
            else:
                raw += bytes((25, 28, 36, 255))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    header = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22)
    return header + png


# ------------------------------------------------------------------ localisation (source en, translation pl)
# Polish for every LOCTEXT / NSLOCTEXT / string-table text of the template (keyed by the English source text).
PL_TEXT = {
    "Esc: main menu": "Esc: menu główne", "Choose a game type": "Wybierz rodzaj gry", "{0} (default)": "{0} (domyślny)",
    "Language: English (switch to Polish)": "Język: angielski (przełącz na polski)", "Quit": "Wyjdź",
    "Door": "Drzwi", "Sealed gate": "Zapieczętowana brama", "Health": "Zdrowie", "-": "-", "Action": "Akcja",
    "[E] {0}": "[E] {0}", "Shrine: receive ability": "Kapliczka: otrzymaj zdolność", "Lever": "Dźwignia",
    "Ammo": "Amunicja", "Hit": "Trafienie", "Coins": "Monety", "Lives": "Życia", "Lap": "Okrążenie", "Time": "Czas",
    "Race": "Wyścig", "km/h": "km/h", "active": "aktywne", "completed": "ukończone", "Quest": "Zadanie",
    "{0} ({1})": "{0} ({1})", "XP": "PD", "Lv {0}  {1} / {2}": "Poz. {0}  {1} / {2}", "Minimap": "Minimapa",
    "Resources": "Surowce", "Selected": "Zaznaczone", "Battery": "Bateria", "Caution": "Uwaga", "Danger": "Zagrożenie",
    "Fine": "Dobrze", "Items": "Przedmioty", "Condition": "Stan", "Target": "Cel", "Stamina": "Kondycja",
    "Welcome, traveller. Bring me the old blade and the road east is yours.":
        "Witaj, wędrowcze. Przynieś mi stare ostrze, a droga na wschód będzie twoja.",
    "You found it. The road east is open.": "Znalazłeś je. Droga na wschód jest otwarta.",
}
for _g, (_en, _pl) in GENRE_NAMES.items():
    PL_TEXT.setdefault(_en, _pl)

_LOC_NS = re.compile(r'#define LOCTEXT_NAMESPACE "([^"]+)"')
_LOC = re.compile(r'\bLOCTEXT\("([^"]+)",\s*"((?:[^"\\]|\\.)*)"\)')
_NSLOC = re.compile(r'\bNSLOCTEXT\("([^"]+)",\s*"([^"]+)",\s*"((?:[^"\\]|\\.)*)"\)')
_TABLE = re.compile(r'LOCTABLE_SETSTRING\("([^"]+)",\s*"([^"]+)",\s*"((?:[^"\\]|\\.)*)"\)')


def loc_entries(root=TEMPLATE):
    """(namespace, key, english) of every localised text in the template sources and the genre display names."""
    out = {}
    for p in sorted(Path(root).rglob("*")):
        if p.suffix not in (".cpp", ".h"):
            continue
        t = p.read_text(encoding="utf-8")
        ns = _LOC_NS.findall(t)
        for m in _LOC.finditer(t):
            out[(ns[0] if ns else "", m.group(1))] = m.group(2)
        for m in _NSLOC.finditer(t):
            out[(m.group(1), m.group(2))] = m.group(3)
        for m in _TABLE.finditer(t):
            out[(m.group(1), m.group(2))] = m.group(3)
    for g, (en, _) in GENRE_NAMES.items():
        out[("CcgsGenres", g)] = en
    return out


def missing_translations(root=TEMPLATE):
    return sorted({en for en in loc_entries(root).values() if en not in PL_TEXT})


def po_file(lang, root=TEMPLATE):
    out = ['# CCGS AAA skeleton - %s translation (wlasny_PP). Import: 06_lokalizacja_localization.bat' % lang,
           'msgid ""', 'msgstr ""', '"Content-Type: text/plain; charset=UTF-8\\n"', '"Language: %s\\n"' % lang, ""]
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')  # noqa: E731
    for (ns, key), en in sorted(loc_entries(root).items()):
        tr = PL_TEXT.get(en, en) if lang == "pl" else en
        out += ['#. Key:\t%s' % key, 'msgctxt "%s,%s"' % (ns, key), 'msgid "%s"' % esc(en), 'msgstr "%s"' % esc(tr), ""]
    return "\n".join(out)


# ------------------------------------------------------------------ render
def _tokens(name, engine, bs, io_):
    return {"__NU__": name.upper(), "__N__": name, "__BS__": bs, "__IO__": io_, "__ENGINEU__": engine.replace(".", "_"),
            "__ENGINE__": engine}


def _sub(text, tok):
    for k in ("__NU__", "__N__", "__BS__", "__IO__", "__ENGINEU__", "__ENGINE__"):
        text = text.replace(k, tok[k])
    return text


def genre_ini(name, spec, default_genre, mods=(), others=()):
    lines = ["", "[/Script/%s.%sSettings]" % (name, name), "DefaultGenre=%s" % default_genre,
             "MainMenuMap=/Game/Maps/L_MainMenu.L_MainMenu",
             "FxEvents=/Game/FX/DT_FxEvents.DT_FxEvents", "FxSlots=/Game/FX/DT_FxSlots.DT_FxSlots",
             "MixFolder=/Game/FX/Mix", "MusicQuantumSeconds=1.0", "MaxImpactBursts=24"]
    lines += ["+GenreOrder=%s" % g for g in spec["genre_order"]]
    lines += ["+ModifierOrder=%s" % m for m in spec.get("modifier_order") or []]
    for g in GENRES:
        m, x = plugin_map(g), plugin_experience(g)
        lines.append('+Genres=(Id="%s",DisplayName=NSLOCTEXT("CcgsGenres", "%s", "%s"),Plugin="%s",Map="%s.%s",Experience="%s.%s")'
                     % (g, g, GENRE_NAMES[g][0], PLUGINS[g], m, m.rsplit("/", 1)[1], x, x.rsplit("/", 1)[1]))
    for m in MODIFIERS:
        lines.append('+Modifiers=(Id="%s",DisplayName=NSLOCTEXT("CcgsModifiers", "%s", "%s"),Plugin="%s")'
                     % (m, m, GENRE_NAMES[m][0], MOD_PLUGINS[m]))
    lines += ["+ActiveModifiers=%s" % m for m in mods]
    lines += ["+OtherGenres=%s" % g for g in others]
    lines += ["+Surfaces=%s" % s for s in surfaces(spec)]
    for d in spec["ducking"]:
        lines.append('+Ducking=(Trigger="%s",Ducked="%s",Db=%.1f,HoldSeconds=1.5)' % (d["trigger_bus"], d["ducked_bus"], d["db"]))
    lines += ["+ShippingLicences=%s" % l for l in SHIPPING_LICENCES]
    lines += ["", "[/Script/GenrePlatformer.GenrePlatformerSettings]", "bSideView=True",
              "", "[/Script/GenreSurvivalHorror.GenreSurvivalHorrorSettings]", "bFirstPerson=True"]
    return "\n".join(lines) + "\n"


def cook_ini():
    lines = ["", "[/Script/UnrealEd.ProjectPackagingSettings]", "+MapsToCook=(FilePath=\"/Game/Maps/L_MainMenu\")"]
    lines += ['+MapsToCook=(FilePath="%s")' % plugin_map(g) for g in GENRES]
    lines += ['+DirectoriesToAlwaysCook=(Path="/%s")' % PLUGINS[g] for g in GENRES]
    lines += ['+DirectoriesToAlwaysCook=(Path="/%s")' % MOD_PLUGINS[m] for m in MODIFIERS]
    lines += ["", "[/Script/Engine.AssetManagerSettings]"]
    lines += ['+PrimaryAssetTypesToScan=(PrimaryAssetType="CcgsExperience",AssetBaseClass="/Script/%s.%sExperienceDefinition",'
              'bHasBlueprintClasses=False,bIsEditorOnly=False,Directories=((Path="/Game/Experiences")%s),SpecificAssets=,'
              'Rules=(Priority=-1,ChunkId=-1,bApplyRecursively=True,CookRule=AlwaysCook))'
              % ("__N__", "__N__", "".join(',(Path="/%s/Experiences")' % PLUGINS[g] for g in GENRES))]
    return "\n".join(lines) + "\n"


def surfaces_ini(spec):
    lines = ["", "[/Script/Engine.PhysicsSettings]"]
    i = 0
    for s in spec["surfaces"]:
        if s["id"] == "default":
            continue
        i += 1
        lines.append('+PhysicalSurfaces=(Type=SurfaceType%d,Name="%s")' % (i, s["id"].capitalize()))
    return "\n".join(lines) + "\n"


def setup_config(name, spec, default_genre, mods=()):
    return {"name": name, "genres": GENRES, "plugins": PLUGINS, "pawns": PAWNS, "features": FEATURE_CLASS,
            "maps": {g: plugin_map(g) for g in GENRES}, "experiences": {g: plugin_experience(g) for g in GENRES},
            "music": MUSIC, "cursor": sorted(CURSOR), "default_genre": default_genre,
            "modifiers": MODIFIERS, "mod_plugins": MOD_PLUGINS, "mod_components": MOD_COMPONENT, "active_modifiers": list(mods),
            "scaffold_genres": SCAFFOLD_GENRES,
            "surfaces": [s for s in surfaces(spec) if s != "default"],
            "concurrency_classes": spec["concurrency_classes"], "attenuation_classes": sorted(spec["attenuation_classes"]),
            "buses": spec["buses"], "looping_sounds": looping_sounds(spec),
            "car": {"gltf": "SourceArt/Vehicle/SK_GenreRacingCar.gltf", "dest": "/GenreRacing/Vehicle",
                    "asset": "SK_GenreRacingCar", "collision_box": car_collision_box()}}


def set_plugin_states(files, default_genre, mods=(), others=()):
    """BuiltInInitialFeatureState: Active for the main genre, the other genres of the preset and the active modifiers,
    Registered for the rest."""
    for g, p, on in [(g, PLUGINS[g], g == default_genre or g in others) for g in GENRES] + [(m, MOD_PLUGINS[m], m in mods) for m in MODIFIERS]:
        rel = "Plugins/GameFeatures/%s/%s.uplugin" % (p, p)
        if rel in files:
            up = json.loads(files[rel])
            up["BuiltInInitialFeatureState"] = "Active" if on else "Registered"
            files[rel] = json.dumps(up, indent="\t") + "\n"


def resolve_full(genre=None, mods=None, preset=None, others=None):
    """(main genre, [modifier ids], [other genre ids]) from --preset / --genre / --mod (presets_rule of the catalogue:
    main_genre or one of main_genre_alternatives, the other genres and the modifiers). ValueError names the valid ids."""
    mods, others = list(mods or []), list(others or [])
    if preset:
        if preset not in PRESETS:
            raise ValueError("unknown preset %r (one of %s)" % (preset, ", ".join(sorted(PRESETS)) or "none in the catalogue yet"))
        p = PRESETS[preset]
        if genre and genre != p["genre"] and genre not in p["alternatives"]:
            raise ValueError("preset %s: --genre must be %s%s" % (preset, p["genre"], (" or one of " + ", ".join(p["alternatives"]))
                                                                   if p["alternatives"] else ""))
        genre = genre or p["genre"]
        mods = list(p["modifiers"]) + [m for m in mods if m not in p["modifiers"]]
        others = list(p["other_genres"]) + [g for g in others if g not in p["other_genres"]]
    genre = genre or (DEFAULT_GENRE if DEFAULT_GENRE in GENRES else GENRES[0])
    if genre not in GENRES:
        raise ValueError("unknown genre %r (one of %s)" % (genre, ", ".join(GENRES)))
    bad = [g for g in others if g not in GENRES]
    if bad:
        raise ValueError("unknown other genre %s (one of %s)" % (", ".join(bad), ", ".join(GENRES)))
    bad = [m for m in mods if m not in MODIFIERS]
    if bad:
        raise ValueError("unknown modifier %s (one of %s)" % (", ".join(bad), ", ".join(MODIFIERS) or "none in the catalogue yet"))
    return genre, list(dict.fromkeys(mods)), [g for g in dict.fromkeys(others) if g != genre]


def resolve_selection(genre=None, mods=None, preset=None):
    """(main genre, [modifier ids]) from --preset / --genre / --mod (see resolve_full for the other genres)."""
    g, m, _ = resolve_full(genre, mods, preset)
    return g, m


def catalogue_entry(gid):
    """Acceptance entry of a genre/modifier plus readme_line / automation_test_prefix / test_map from either catalogue file."""
    entry = dict(CATALOG["acceptance"].get(gid, {}))
    meta = CATALOG["meta"].get(gid, {})
    for k in ("readme_line", "automation_test_prefix"):
        if not entry.get(k) and meta.get(k):
            entry[k] = meta[k]
    if gid in GENRES:
        entry.setdefault("test_map", plugin_map(gid))
    return entry


def scaffold_files(spec=None):
    """Generated plugins: every catalogue genre without a hand-written plugin, and every modifier."""
    import ue_aaa_scaffold as S
    files = {}
    for g in SCAFFOLD_GENRES:
        files.update(S.genre_plugin(g, PLUGINS[g], catalogue_entry(g), GENRE_NAMES[g][0]))
    for m in MODIFIERS:
        files.update(S.modifier_plugin(m, MOD_PLUGINS[m], catalogue_entry(m), GENRE_NAMES[m][0], GENRES))
    return files


def readme_catalogue(text, default_genre, mods):
    """Project README: genre/modifier counts and one table row per generated genre, plus the modifier table."""
    text = text.replace("__GENRE_COUNT__", str(len(GENRES))).replace("__MOD_COUNT__", str(len(MODIFIERS)))
    rows = ["| `%s` | `%s` | `%s` | szkielet techniczny (wejście, HUD, pionek, testy); mechaniki według kryteriów w README wtyczki |"
            % (g, PLUGINS[g], plugin_map(g)) for g in SCAFFOLD_GENRES]
    lines = text.split("\n")
    last = max((i for i, l in enumerate(lines) if l.startswith("| `") and "/Maps/L_Genre" in l), default=None)
    if last is not None and rows:
        lines[last + 1:last + 1] = rows
    if MODIFIERS and last is not None:
        end = last + 1 + len(rows)
        mod = ["", "## Modyfikatory", "", "Łączą się z każdym gatunkiem; aktywne: `+ActiveModifiers=<id>` w `Config/DefaultGame.ini` "
               "(`python Scripts/ccgs_genre.py mod add|remove <id>`, potem krok 1).", "",
               "| modifier_id | Wtyczka | Aktywny |", "|---|---|---|"]
        mod += ["| `%s` | `%s` | %s |" % (m, MOD_PLUGINS[m], "tak" if m in mods else "nie") for m in MODIFIERS]
        lines[end:end] = mod
    return "\n".join(lines)


def catalogue_report():
    """Catalogue vs plugins: what is hand-written, generated, missing criteria."""
    rows = []
    for g in GENRES + MODIFIERS:
        kind = "modifier" if g in MODIFIERS else "genre"
        a = CATALOG["acceptance"].get(g, {})
        rows.append({"id": g, "kind": kind, "plugin": MOD_PLUGINS[g] if kind == "modifier" else PLUGINS[g],
                     "source": "generated" if (kind == "modifier" or g in SCAFFOLD_GENRES) else "hand-written",
                     "criteria": len(a.get("criteria") or []), "input_actions": len(a.get("input_actions") or []),
                     "in_effects_spec": None})
    return rows


def render(name, engine, dest, bs, io_, ue_root=None, fx_table=None, write=True, genre=None, effects=None, mods=None,
           preset=None, others=None):
    """Write the project. Returns (files, stats, notes). fx_table is accepted for compatibility and ignored (the pairing
    lives in the effects spec now; inventory assets go through `ue_run fx-import`)."""
    default_genre, mods, others = resolve_full(genre, mods, preset, others)
    spec_path = Path(effects) if effects else find_effects()
    spec = load_effects(spec_path)
    notes = ["catalogue: " + p for p in CATALOG["problems"]]
    missing_fx = [g for g in GENRES if g not in spec["genre_order"]]
    if missing_fx:
        notes.append("genres without events in effects-events.yaml (base events only until the spec lists them): %s"
                     % ", ".join(missing_fx))
    if fx_table:
        notes.append("--fx-table ignored: pairing comes from effects-events.yaml; use `ue_run fx-import` for inventory assets")
    tok = _tokens(name, engine, bs, io_)
    dest = Path(dest)
    files = {}
    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_dir() or "__pycache__" in src.parts or src.suffix == ".pyc":
            continue
        rel = _sub(src.relative_to(TEMPLATE).as_posix(), tok)
        if rel.endswith(".tmpl"):
            rel = rel[:-5]
        files[rel] = _sub(src.read_text(encoding="utf-8"), tok)
    for rel, txt in scaffold_files(spec).items():
        files[_sub(rel, tok)] = _sub(txt, tok)
    if "README.md" in files:
        files["README.md"] = readme_catalogue(files["README.md"], default_genre, mods)
    up = json.loads(files.pop("Project.uproject"))
    up["Plugins"] += [{"Name": PLUGINS[g], "Enabled": True} for g in GENRES]
    up["Plugins"] += [{"Name": MOD_PLUGINS[m], "Enabled": True} for m in MODIFIERS]
    up["Plugins"].append({"Name": "ChaosVehiclesPlugin", "Enabled": True})
    files[name + ".uproject"] = json.dumps(up, indent="\t") + "\n"
    set_plugin_states(files, default_genre, mods, others)
    files["Config/DefaultGame.ini"] = files["Config/DefaultGame.ini"].replace("ProjectID=__GUID__", "ProjectID=" + uuid.uuid4().hex.upper()) \
        + genre_ini(name, spec, default_genre, mods, others) + _sub(cook_ini(), tok)
    files["Config/DefaultEngine.ini"] = files["Config/DefaultEngine.ini"] + surfaces_ini(spec)
    slots = default_slots(spec)
    hyb = check_hybrids(spec, slots, default_genre)
    files["Scripts/fx_events.json"] = json.dumps(event_rows(spec), indent=1) + "\n"
    files["Scripts/fx_slots.json"] = json.dumps(list(slots.values()), indent=1) + "\n"
    files["Scripts/effects-events.yaml"] = spec_path.read_text(encoding="utf-8")
    files["Scripts/ccgs_aaa_config.json"] = json.dumps(setup_config(name, spec, default_genre, mods), indent=1) + "\n"
    files["Content/Localization/Game/pl/Game.po"] = po_file("pl")
    files["Content/Localization/Game/en/Game.po"] = po_file("en")
    files["SourceArt/Vehicle/SK_GenreRacingCar.gltf"] = car_gltf()
    if ue_root:
        files["ue_root.local.bat"] = "@rem written by ccgs ue_run new (gitignored)\r\nset \"UE_ROOT=%s\"\r\n" % ue_root
    stats = matrix_stats(spec, slots, hyb)
    stats["default_genre"] = default_genre
    stats["modifiers"] = mods
    stats["other_genres"] = others
    stats["preset"] = preset
    stats["genres"] = len(GENRES)
    stats["generated_plugins"] = len(SCAFFOLD_GENRES) + len(MODIFIERS)
    if hyb[0]:
        notes.append("hybrid resolution problems: %d (first: %s)" % (len(hyb[0]), hyb[0][0]))
    miss = missing_translations()
    if miss:
        notes.append("texts without a Polish translation: %s" % ", ".join(miss))
    sounds = sound_ids(spec)
    if write:
        for rel, txt in files.items():
            f = dest / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            crlf = rel.endswith((".bat", ".ini", ".cs", ".h", ".cpp", ".uproject", ".uplugin", ".md", ".po"))
            with open(f, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as fh:
                fh.write(txt)
        ico = dest / "Build" / "Windows" / "Application.ico"
        ico.parent.mkdir(parents=True, exist_ok=True)
        ico.write_bytes(icon_bytes())
        specs = sound_specs(spec)
        for sid in sounds:
            write_wav(dest / "SourceArt" / "Audio" / ("S_%s.wav" % sid), specs[sid])
        (dest / "Provenance").mkdir(exist_ok=True)
        with open(dest / "Provenance" / "fx_provenance.csv", "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["asset", "kind", "licence", "source", "producer", "sha256", "slots", "copied_at"])
            for sid in sounds:
                w.writerow(["/Game/FX/Audio/S_%s" % sid, "sfx", "wlasny_PP", "ccgs procedural (tools/ue_aaa_template.py)", "CCGS", "", "", ""])
            w.writerow(["A%sFxBurst" % name, "vfx", "wlasny_PP", "ccgs procedural C++ burst", "CCGS", "", "*", ""])
            w.writerow(["/GenreRacing/Vehicle/SK_GenreRacingCar", "mesh", "wlasny_PP", "ccgs procedural glTF (tools/ue_aaa_template.py)", "CCGS", "", "", ""])
    out = sorted(files) + ["Build/Windows/Application.ico"] + ["SourceArt/Audio/S_%s.wav" % s for s in sounds]
    return out, stats, notes
