#!/usr/bin/env python3
"""Generator dzielnicy kamienic (offline, czysty Python, bez zaleznosci).

Generuje DOKLADNIE 240 parametrycznych definicji budynkow (kamienice + oficyny,
klasy A/B/C/D) do pozniejszego osadzenia na dzialkach z mapy dostarczonej przez
wlasciciela projektu. NIE generuje ulic ani ukladu ulic.

Spec: .claude/docs/templates/dzielnica-kamienic-spec.md

Uzycie:
  python tools/district_gen.py --seed 1990 --out production/dzielnica_out
  python tools/district_gen.py --plots tools/district_plots_example.json --out <dir>
  python tools/district_gen.py --profile opis_2026_10_23 ...

Profile wymiarow:
  kanon            (domyslny) - matryca LOCK z kanonu (Generator_Dzielnicy.md 1a + kamienica_d_spec.md)
  opis_2026_10_23  - tabela z opisu z 2026-10-23 (ZALOZENIE - do potwierdzenia)
Deterministyczny: ten sam seed + profil + dzialki => identyczne pliki.
"""
import argparse, csv, hashlib, io, json, os, random, sys

TOTAL = 240
# Rozklad klas (kanon G:11-15: A~25% B~35% C~30% D~10%) -> dokladne liczby na 240
CLASS_COUNTS = {"A": 60, "B": 84, "C": 72, "D": 24}
PLACEMENT = {"A": "main", "B": "side", "C": "courtyard", "D": "corner"}

PROFILES = {
    "kanon": {
        "A": dict(front=(11.0, 14.0), depth=(16.0, 18.0), ground=3.4, storey=3.4, upper_floors=4, slab=0.40,
                  attic=2.2, cellar_levels=[2.0], suterena=0.0, raised_ground=0.0, wall=0.40,
                  win_h=2.20, win_w=1.15, win_per_floor=(7, 8), flats_per_floor=2, roof="pulpitowy"),
        "B": dict(front=(12.0, 12.0), depth=(14.0, 16.0), ground=3.2, storey=3.2, upper_floors=3, slab=0.40,
                  attic=2.2, cellar_levels=[2.0], suterena=2.2, raised_ground=2.0, wall=0.40,
                  win_h=2.03, win_w=1.08, win_per_floor=(7, 7), flats_per_floor=2, roof="pulpitowy"),
        "C": dict(front=(10.0, 10.0), depth=(12.0, 14.0), ground=3.0, storey=3.0, upper_floors=2, slab=0.40,
                  attic=2.2, cellar_levels=[2.0], suterena=0.0, raised_ground=0.0, wall=0.40,
                  win_h=1.85, win_w=1.00, win_per_floor=(4, 5), flats_per_floor=4, roof="pulpitowy"),
        "D": dict(wing_main=(16.1, 16.1), wing_side=(20.7, 20.7), axis=1.60, ground=3.4, storey=3.4, upper_floors=3,
                  slab=0.45, attic=2.6, cellar_levels=[2.0], suterena=0.0, raised_ground=0.0, wall=0.55,
                  win_h=None, win_w=None, flats_per_floor=3, roof="plaski",
                  wall_back=0.45),
    },
    "opis_2026_10_23": {
        "A": dict(front=(14.0, 20.0), depth=(16.0, 18.0), ground=3.4, storey=3.4, upper_floors=3, slab=0.50,
                  attic=2.2, cellar_levels=[2.2, 2.2], suterena=0.0, raised_ground=0.0, wall=0.40,
                  win_h=2.20, win_w=1.15, win_per_floor=(7, 8), flats_per_floor=2, roof="pulpitowy"),
        "B": dict(front=(12.0, 14.0), depth=(14.0, 16.0), ground=3.2, storey=3.2, upper_floors=3, slab=0.50,
                  attic=2.2, cellar_levels=[2.2], suterena=2.2, raised_ground=2.0, wall=0.40,
                  win_h=2.03, win_w=1.08, win_per_floor=(7, 8), flats_per_floor=2, roof="pulpitowy"),
        "C": dict(front=(10.0, 10.0), depth=(12.0, 14.0), ground=3.0, storey=3.0, upper_floors=3, slab=0.50,
                  attic=2.2, cellar_levels=[2.2], suterena=0.0, raised_ground=0.0, wall=0.40,
                  win_h=1.85, win_w=1.00, win_per_floor=(4, 5), flats_per_floor=4, roof="pulpitowy"),
        "D": dict(wing_main=(12.0, 20.0), wing_side=(12.0, 20.0), axis=1.60, ground=3.4, storey=3.4, upper_floors=3,
                  slab=0.50, attic=2.2, cellar_levels=[2.2], suterena=0.0, raised_ground=0.0, wall=0.55,
                  win_h=None, win_w=None, flats_per_floor=5, roof="plaski",
                  wall_back=0.45),
    },
}
# Dach nad strychem (wysokosc kalenicy/attyki ponad strop strychu). PYTANIE OTWARTE (A "kalenica 5 m").
ROOF_EXTRA = {"pulpitowy": 0.0, "plaski": 0.0}
GATE = dict(pass_w=3.5, pass_h=4.0, every_nth_AB=3,          # kanon G:88, G:106-107
            door_opening_max=2.8, door_leaves=2, leaf_h=2.0, leaf_w=1.0)  # LOCK 2026-10-23 G:90
TREES = {"A": ["dab", "jesion", "grab", "kasztanowiec", "klon"], "B": ["kasztanowiec", "klon", "grab"],
         "C": ["kasztanowiec", "klon"], "D": ["kasztanowiec", "klon", "jesion"]}
STYLES = {"A": ["secesja", "neobarok"], "B": ["klasycyzm", "neorenesans"], "C": ["surowa_cegla", "zniszczony_tynk"],
          "D": ["eklektyzm"]}
WEAR = ["slady_kul", "odpadajacy_tynk", "zacieki", "odsloniela_cegla", "brud"]
# Sloty budynkow specjalnych z LISTA_BUDYNKOW_SPECJALNYCH_POPRAWIONE.txt - BEZ lokalizacji (mapa wlasciciela).
SPECIAL = [
    ("LOK.1", "Dom Ludzi Ulicy (forteca LU)", "OSOBNY"), ("LOK.1", "Warsztat samochodowy", "OSOBNY"),
    ("LOK.1", "Zielony garaz (podworko)", "OSOBNY"), ("LOK.1", "Garaz 21A (podworko)", "OSOBNY"),
    ("LOK.1", "Garaz 9 (podworko)", "OSOBNY"), ("LOK.1", "Mieszkanie Piotra", "KAMIENICA+"),
    ("LOK.2", "Podstacja transformatorowa 21/10", "OSOBNY"), ("LOK.2", "Lombard / skup zlota", "OSOBNY"),
    ("LOK.2", "Apteka Osiedlowka", "KAMIENICA+"), ("LOK.2", "Warsztat napraw RTV", "KAMIENICA+"),
    ("LOK.2", "Kiosk Ruchu (blaszak)", "OSOBNY"),
    ("LOK.3", "Posterunek policji", "OSOBNY"), ("LOK.3", "Przepompownia wody pitnej", "OSOBNY"),
    ("LOK.3", "Kotlownia osiedlowa / piwnice (siec)", "WNETRZE"), ("LOK.3", "Mieszkanie Beaty i Babci", "KAMIENICA+"),
    ("LOK.4", "Remiza strazacka nr 3", "OSOBNY"), ("LOK.4", "Rzeznia", "OSOBNY"),
    ("LOK.4", "Podstacja transformatorowa 26/10", "OSOBNY"), ("LOK.4", "Urzad pocztowy", "OSOBNY"),
    ("LOK.5", "Przychodnia lekarska", "OSOBNY"), ("LOK.5", "Wieza cisnien", "OSOBNY"),
    ("LOK.5", "Stacja benzynowa", "OSOBNY"),
    ("LOK.6", "Opuszczony magazyn", "OSOBNY"), ("LOK.6", "Skup zlomu", "OSOBNY"),
    ("LOK.6", "Apteka (gang)", "KAMIENICA+"), ("LOK.6", "Serwis naprawy komputerow", "KAMIENICA+"),
    ("LOK.7", "Stara fabryka", "OSOBNY"), ("LOK.7", "Maszt nadawczy", "OSOBNY"),
    ("LOK.7", "Serwerownia", "WNETRZE"), ("LOK.7", "Zaklad gazowniczy", "OSOBNY"),
    ("LOK.7", "SuperSam", "OSOBNY"), ("LOK.7", "Garaz karetek pogotowia", "OSOBNY"),
    ("LOK.8", "Willa / dworek", "OSOBNY"), ("LOK.8", "Pracownia piwniczna", "WNETRZE"),
    ("-", "Kino dzielnicowe", "OSOBNY"), ("-", "Szpital", "OSOBNY"),
]
# Rytm okien (regula 2026-10-23, rewizja 2, oba profile, wszystkie elewacje): otwor ~1,00 m, os NIE jest stala -
# 1,40-1,80 m, dobierana tak, by okna rowno wypelnily szerokosc dzialki/skrzydla (bez duzych pol naroznych).
# filar = os - otwor (0,40-0,80 m); pole skrajne = filar/2 po kazdej stronie.
WINDOW_RHYTHM = dict(axis_min=1.40, axis_max=1.80, axis_pref=1.60, opening=1.00)
# Otwor okienny zalezy od klasy (bogatsza = wiekszy) [regula 2026-10-23]: A 2,20x1,15; B 2,03x1,08 (ZALOZENIE, srodek);
# C (oficyny robotnicze) 1,85x1,00; D (narozna) wg corner_class. Filar = os - szerokosc otworu >= 0,25 m.
WINDOW_SIZE = {"A": (2.20, 1.15), "B": (2.03, 1.08), "C": (1.85, 1.00)}
MIN_PIER = 0.25
# Oficyny C [regula 2026-10-23]: okna liczone na mieszkanie. Elewacja jednego segmentu klatki = mieszkanie od frontu
# (4 lub 3 okna) + mieszkanie tylne (3 okna, bo klatka). Plytka oficyna (np. ul. Traugutta): od frontu tylko 3.
# Udzial mieszkan 4-okiennych rosnie z zamoznoscia kamienicy frontowej wlasciciela (parent_class).
C_REAR_WINDOWS = 3
C_FRONT_WINDOWS = (3, 4)
C_P4_BY_PARENT = {"A": 0.75, "B": 0.35}   # ZALOZENIE
C_SHALLOW_P = 0.30                         # ZALOZENIE
C_PARENT_WEIGHTS = {"A": 60, "B": 84}      # proporcja kamienic frontowych A:B
MAX_PIER = round(WINDOW_RHYTHM["axis_max"] - min(w for _, w in WINDOW_SIZE.values()), 2)
# Kamienica narozna: okna na skrzydlo 6-12 (potwierdzone 2026-10-23); dlugosc skrzydla = liczba okien x os 1,40-1,80.
MIN_WIN_PER_WING = 6
MAX_WIN_PER_WING = 12
# Kamienica narozna: uklad mieszkania w przekroju skrzydla (podworze -> ulica), w swietle.
CORNER_FLAT_LAYOUT = (("pokoj_podworzowy", 5.0), ("korytarz", 3.0), ("pokoj_uliczny", 5.0))
# Narozniki: wiekszosc w standardzie A (~80%), reszta B; A do 5 kondygnacji, czesto wyzsze od sasiadow.
CORNER_A_SHARE = 0.80
CORNER_FLOORS = {"A": (4, 5), "B": (4, 4)}
CORNER_ACCENT_P = {"A": 0.70, "B": 0.20}
CORNER_ACCENTS = ["wiezyczka_z_helmem", "kopula", "attyka_podwyzszona", "wykusz_narozny_z_helmem"]
CORNER_ACCENT_H = (2.5, 6.0)


def windows_span(n, axis, ow=1.0):
    """Szerokosc pasma n okien (otwor ow) z filarami (axis - ow) miedzy nimi (bez pol skrajnych)."""
    return r2(n * ow + (n - 1) * (axis - ow)) if n > 0 else 0.0


def max_windows(length):
    """Najwiecej okien przy najkrotszej osi 1,40 m."""
    return int((length + 1e-6) // WINDOW_RHYTHM["axis_min"])


def rhythm_counts(length, ow=1.0):
    """Liczby okien, dla ktorych os = dlugosc / n miesci sie w 1,40-1,80 m."""
    r = WINDOW_RHYTHM
    return [n for n in range(1, max_windows(length) + 1) if r["axis_min"] - 1e-6 <= length / n <= r["axis_max"] + 1e-6
            and length / n - ow >= MIN_PIER - 1e-6]  # za waski filar -> mniej okien


def choose_windows(length, lo=1, hi=999, ow=1.0):
    """Dobierz liczbe okien: rowne wypelnienie (os 1,40-1,80); preferencja zakresu [lo, hi], potem os ~1,60."""
    c = rhythm_counts(length, ow)
    if not c:
        return max(1, int(round(length / WINDOW_RHYTHM["axis_pref"])))
    inside = [n for n in c if lo <= n <= hi]
    pool = inside or [min(c, key=lambda n: (max(lo - n, n - hi, 0), abs(length / n - WINDOW_RHYTHM["axis_pref"])))]
    return min(pool, key=lambda n: abs(length / n - WINDOW_RHYTHM["axis_pref"]))


def facade(length, n, ow=1.0, oh=None):
    """Rytm elewacji: os = dlugosc / n (1,40-1,80), otwor 1,00, filar = os - otwor, pole skrajne = filar / 2."""
    r = WINDOW_RHYTHM
    axis = r2(min(r["axis_max"], max(r["axis_min"], length / n)))
    return {"axis": axis, "opening": ow, "opening_w": ow, "opening_h": oh, "pier": r2(axis - ow), "windows": n,
            "edge": r2((length - windows_span(n, axis, ow)) / 2.0)}


def rhythm_ok(f, length):
    r = WINDOW_RHYTHM
    ow = f.get("opening_w", f["opening"])
    return (r["axis_min"] - 1e-6 <= f["axis"] <= r["axis_max"] + 1e-6 and abs(f["pier"] - (f["axis"] - ow)) < 0.011
            and f["pier"] >= MIN_PIER - 1e-6 and windows_span(f["windows"], f["axis"], ow) <= length + 0.02 and abs(f["edge"] - f["pier"] / 2) <= 0.06)


def corner_depth(p):
    """Minimalna glebokosc skrzydla D = 5 + 3 + 5 m w swietle + sciana frontowa + tylna."""
    return r2(sum(w for _, w in CORNER_FLAT_LAYOUT) + p["wall"] + p["wall_back"])


def depth_draw(rng, rng_range):
    lo, hi = rng_range
    return lo if lo == hi else round(rng.uniform(lo, hi), 1)
ERAS = ["1990", "1995-2000"]


def r2(x):
    return round(x + 1e-9, 2)


def heights(p, floors_above):
    """Wysokosc nadziemna: kondygnacje + stropy + strych + dach; piwnice wylaczone."""
    storeys = p["ground"] + p["storey"] * (floors_above - 1)
    slabs = p["slab"] * floors_above  # strop nad kazda kondygnacja (pod strychem tez)
    return r2(p["raised_ground"] + storeys + slabs + p["attic"] + ROOF_EXTRA[p["roof"]])


def make_building(idx, cls, rng, prof, plot=None, max_win_per_wing=MAX_WIN_PER_WING, corner_class=None):
    p = prof[cls]
    floors = 1 + p["upper_floors"]
    if cls == "D":
        floors = rng.randint(*CORNER_FLOORS[corner_class])
    b = {"id": "BLD_%03d" % (idx + 1), "class": cls, "placement": PLACEMENT[cls], "floors_above": floors,
         "storey_h": {"ground": p["ground"], "upper": p["storey"]}, "slab": p["slab"], "attic_h": p["attic"],
         "roof": p["roof"], "cellar_levels": list(p["cellar_levels"]), "suterena_h": p["suterena"],
         "raised_ground": p["raised_ground"], "wall": p["wall"], "sill_internal": 1.0,
         "window": {"h": WINDOW_SIZE[corner_class or cls][0], "w": WINDOW_SIZE[corner_class or cls][1]}, "plot_id": plot["id"] if plot else None}
    if cls == "D":
        wm = r2(p["wing_main"][0] if p["wing_main"][0] == p["wing_main"][1] else rng.uniform(*p["wing_main"]))
        ws = r2(p["wing_side"][0] if p["wing_side"][0] == p["wing_side"][1] else rng.uniform(*p["wing_side"]))
        # skrzydlo nie moze przekroczyc limitu okien przy najdluzszej osi -> skracamy
        lim = r2(max_win_per_wing * WINDOW_RHYTHM["axis_max"]); wm = min(wm, lim); ws = min(ws, lim)
        oh, ow = WINDOW_SIZE[corner_class]
        nm = choose_windows(wm, MIN_WIN_PER_WING, max_win_per_wing, ow); ns = choose_windows(ws, MIN_WIN_PER_WING, max_win_per_wing, ow)
        accent = None
        if rng.random() < CORNER_ACCENT_P[corner_class]:
            accent = {"type": rng.choice(CORNER_ACCENTS), "extra_h": round(rng.uniform(*CORNER_ACCENT_H), 1)}
        b.update(wing_main=wm, wing_side=ws, depth=max(corner_depth(p), depth_draw(rng, prof[corner_class]["depth"])),
                 depth_min=corner_depth(p), front=r2(wm + p["axis"] + ws), corner_class=corner_class,
                 raised_corner=accent is not None, corner_accent=accent,
                 wall_back=p["wall_back"],
                 flat_layout=[{"room": k, "w": w} for k, w in CORNER_FLAT_LAYOUT],
                 facade={"main": facade(wm, nm, ow, oh), "side": facade(ws, ns, ow, oh)},
                 windows_per_floor=nm + 1 + ns, windows_layout="%d+1+%d" % (nm, ns), corner_window=True,
                 mirror=rng.choice(["NE", "NW", "SE", "SW"]),
                 flats_per_floor=p["flats_per_floor"], ground_floor="sklep+mieszkanie")
    else:
        lo, hi = p["front"]
        if plot:
            front = r2(min(hi, max(lo, float(plot["frontage_m"]))))
        else:
            front = r2(rng.choice([lo, hi]) if cls == "A" else rng.uniform(lo, hi))
        wlo, whi = p["win_per_floor"]
        oh, ow = WINDOW_SIZE[cls]
        if cls == "C":
            parent = rng.choices(list(C_PARENT_WEIGHTS), weights=list(C_PARENT_WEIGHTS.values()))[0]
            shallow = rng.random() < C_SHALLOW_P
            fw = 3 if shallow else (4 if rng.random() < C_P4_BY_PARENT[parent] else 3)
            n = fw + C_REAR_WINDOWS
            if not rhythm_counts(front, ow) or n not in rhythm_counts(front, ow):
                n = choose_windows(front, n, n, ow); fw = n - C_REAR_WINDOWS
            b.update(parent_class=parent, shallow=shallow,
                     flat_windows=[{"flat": "frontowe", "windows": fw}, {"flat": "tylne", "windows": C_REAR_WINDOWS}])
        else:
            n = choose_windows(front, wlo, whi, ow)
        b.update(front=front, depth=p["depth"][0] if b.get("shallow") else depth_draw(rng, p["depth"]), windows_per_floor=n, facade=facade(front, n, ow, oh),
                 smaller_flat=(n % 2 == 1), flats_per_floor=p["flats_per_floor"],
                 ground_floor={"A": "sklep (witryny)", "B": "wysoki parter + suterena",
                               "C": "mieszkania (wejscie z podworza, 1-2 stopnie granitowe)"}[cls])
    b["height_above_ground"] = heights(p, floors)
    if cls == "D":
        b["height_with_accent"] = r2(b["height_above_ground"] + (b["corner_accent"]["extra_h"] if b["corner_accent"] else 0))
    b["style"] = rng.choice(STYLES[cls] + (STYLES[corner_class] if cls == "D" else []))
    b["balconies"] = {"A": 2, "B": rng.choice([0, 1]), "C": 0, "D": 1}[cls]
    b["skylight_pyramid"] = cls == "A"
    b["stair"] = {"A": "szeroka reprezentacyjna, piwnica-strych", "B": "standard", "C": "waska, piwnica-strych",
                  "D": "zabiegowa po luku, prawoskretna, bieg 110 cm"}[cls]
    b["handrail_wall_max_cm"] = 120 if cls == "A" else (150 if cls == "D" else None)
    b["courtyard_trees"] = sorted(rng.sample(TREES[cls], k=min(2, len(TREES[cls]))))
    b["wear"] = sorted(rng.sample(WEAR, k=rng.randint(2, 4)))
    b["era_variant"] = rng.choice(ERAS)
    return b


def assign_gates(buildings):
    k = 0
    for b in buildings:
        b["gate_passage"] = None
        if b["class"] in "AB":
            k += 1
            if k % GATE["every_nth_AB"] == 0:
                b["gate_passage"] = {"w": GATE["pass_w"], "h": GATE["pass_h"]}
        b["front_door"] = {"opening_max": GATE["door_opening_max"], "leaves": GATE["door_leaves"],
                           "leaf_h": GATE["leaf_h"], "leaf_w": GATE["leaf_w"]} if b["class"] in "ABD" else None


def classify_plot(pl):
    if pl.get("corner"):
        return "D"
    if pl.get("courtyard"):
        return "C"
    return "A" if pl.get("street_type") == "main" else "B"


def corner_classes(n, rng):
    """~80% naroznikow w standardzie A, reszta B (deterministycznie, rozrzucone)."""
    k = int(round(n * CORNER_A_SHARE))
    cc = ["A"] * k + ["B"] * (n - k)
    rng.shuffle(cc)
    return cc


def generate(seed=1990, profile="kanon", plots=None, max_win_per_wing=MAX_WIN_PER_WING):
    prof = PROFILES[profile]
    rng = random.Random("%s|%s" % (seed, profile))
    out = []
    ncorner = sum(1 for pl in plots if classify_plot(pl) == "D") if plots and len(plots) == TOTAL else CLASS_COUNTS["D"]
    cc = iter(corner_classes(ncorner, rng))
    if plots:
        if len(plots) != TOTAL:
            raise ValueError("lista dzialek musi miec dokladnie %d pozycji (jest %d)" % (TOTAL, len(plots)))
        for i, pl in enumerate(plots):
            k = classify_plot(pl)
            out.append(make_building(i, k, rng, prof, pl, max_win_per_wing, next(cc) if k == "D" else None))
    else:
        order = [c for c in "ABCD" for _ in range(CLASS_COUNTS[c])]
        for i, c in enumerate(order):
            out.append(make_building(i, c, rng, prof, None, max_win_per_wing, next(cc) if c == "D" else None))
    assign_gates(out)
    slots = [{"slot": "POI_%02d" % (i + 1), "lok": l, "name": n, "type": t,
              "location": "NIEPRZYPISANA - z mapy wlasciciela"} for i, (l, n, t) in enumerate(SPECIAL)]
    return {"generator": "district_gen", "version": 1, "seed": seed, "profile": profile,
            "max_win_per_wing": max_win_per_wing,
            "corner_classes": {c: sum(1 for b in out if b.get("corner_class") == c) for c in "AB"},
            "counts": {c: sum(1 for b in out if b["class"] == c) for c in "ABCD"},
            "buildings": out, "special_slots": slots}


def validate(data):
    """Zwraca liste bledow (pusta = OK)."""
    err = []
    prof = PROFILES[data["profile"]]
    cap = data.get("max_win_per_wing", MAX_WIN_PER_WING)
    bs = data["buildings"]
    if len(bs) != TOTAL:
        err.append("liczba budynkow %d != %d" % (len(bs), TOTAL))
    if len({b["id"] for b in bs}) != len(bs):
        err.append("zdublowane id")
    for b in bs:
        p = prof[b["class"]]
        if b["placement"] != PLACEMENT[b["class"]]:
            err.append("%s: zla lokalizacja klasy" % b["id"])
        if b["class"] == "D":
            for k, w in (("main", b["wing_main"]), ("side", b["wing_side"])):
                lo, hi = p["wing_" + k]
                if not (w <= hi + 1e-6 and (w >= lo - 1e-6 or abs(w - cap * WINDOW_RHYTHM["axis_max"]) < 0.011)):
                    err.append("%s: skrzydlo %s" % (b["id"], k))
                f = b["facade"][k]
                if f["windows"] > cap: err.append("%s: >%d okien w skrzydle %s" % (b["id"], cap, k))
                if f["windows"] < MIN_WIN_PER_WING: err.append("%s: <%d okien w skrzydle %s" % (b["id"], MIN_WIN_PER_WING, k))
                if w > cap * WINDOW_RHYTHM["axis_max"] + 1e-6: err.append("%s: skrzydlo %s dluzsze niz rytm" % (b["id"], k))
                if not rhythm_ok(f, w): err.append("%s: okna/rytm w skrzydle %s" % (b["id"], k))
            if b["depth"] < corner_depth(p) - 1e-6: err.append("%s: glebokosc D" % b["id"])
            if b["corner_class"] not in CORNER_FLOORS or not (
                    CORNER_FLOORS[b["corner_class"]][0] <= b["floors_above"] <= CORNER_FLOORS[b["corner_class"]][1]):
                err.append("%s: kondygnacje naroznika" % b["id"])
            if b["floors_above"] > 5: err.append("%s: > 5 kondygnacji" % b["id"])
        else:
            if not (p["front"][0] <= b["front"] <= p["front"][1]): err.append("%s: front" % b["id"])
            if not (p["depth"][0] <= b["depth"] <= p["depth"][1]): err.append("%s: glebokosc" % b["id"])
            if b["windows_per_floor"] != b["facade"]["windows"] or not rhythm_ok(b["facade"], b["front"]):
                err.append("%s: okna/rytm nie wypelniaja frontu" % b["id"])
        if b["class"] == "C":
            fl = b.get("flat_windows") or []
            if (len(fl) != 2 or fl[1]["windows"] != C_REAR_WINDOWS or fl[0]["windows"] not in C_FRONT_WINDOWS
                    or (b.get("shallow") and fl[0]["windows"] != 3) or sum(x["windows"] for x in fl) != b["windows_per_floor"]
                    or b.get("parent_class") not in C_P4_BY_PARENT):
                err.append("%s: okna mieszkan oficyny" % b["id"])
        oh, ow = WINDOW_SIZE[b.get("corner_class") or b["class"]]
        if (b["window"]["h"], b["window"]["w"]) != (oh, ow): err.append("%s: rozmiar okna klasy" % b["id"])
        for f in (b["facade"].values() if b["class"] == "D" else [b["facade"]]):
            if f["opening_w"] != ow or f["opening_h"] != oh: err.append("%s: otwor elewacji" % b["id"])
            if f["pier"] < MIN_PIER - 1e-6: err.append("%s: filar < 0.25" % b["id"])
        if b["height_above_ground"] != heights(p, b["floors_above"]):
            err.append("%s: wysokosc" % b["id"])
        if b["class"] == "C" and (b["front_door"] or b["gate_passage"]):
            err.append("%s: oficyna C nie ma bramy od ulicy" % b["id"])
        if any(s["name"].lower().startswith(("basen", "plywal")) for s in data["special_slots"]):
            err.append("basen w slotach (nie jest kanonem)")
    return err


def to_csv(data):
    cols = ["id", "class", "placement", "plot_id", "front", "depth", "wing_main", "wing_side", "floors_above",
            "height_above_ground", "windows_per_floor", "flats_per_floor", "style", "balconies", "era_variant",
            "corner_class", "raised_corner", "parent_class", "shallow"]
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(cols + ["gate_passage", "courtyard_trees", "wear"])
    for b in data["buildings"]:
        w.writerow([b.get(c, "") if b.get(c) is not None else "" for c in cols] +
                   ["tak" if b["gate_passage"] else "", ";".join(b["courtyard_trees"]), ";".join(b["wear"])])
    return s.getvalue()


def to_svg(data):
    """Katalog obrysow (NIE plan ulic): kazdy budynek w siatce, skala 2 px/m (D: 1 px/m)."""
    col = {"A": "#b9a77c", "B": "#9c9a8f", "C": "#7d6b5d", "D": "#c2b38a"}
    cell, per_row, sc = 110, 16, 2.0
    rows = (len(data["buildings"]) + per_row - 1) // per_row
    W, H = per_row * cell + 20, rows * cell + 60
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         '<text x="10" y="22" font-family="sans-serif" font-size="14">Katalog obrysow 240 budynkow (profil %s, seed %s) - A %d / B %d / C %d / D %d. To NIE jest plan ulic.</text>'
         % (data["profile"], data["seed"], *[data["counts"][c] for c in "ABCD"])]
    for i, b in enumerate(data["buildings"]):
        x0, y0 = 10 + (i % per_row) * cell, 40 + (i // per_row) * cell
        c = col[b["class"]]
        if b["class"] == "D":
            t = b["depth"] * sc
            o.append('<path d="M%.1f %.1f h%.1f v%.1f h-%.1f v%.1f h-%.1f z" fill="%s" stroke="#333"/>' % (
                x0, y0, b["wing_main"] * sc * 0.5, t * 0.5, b["wing_main"] * sc * 0.5 - t * 0.5,
                b["wing_side"] * sc * 0.5 - t * 0.5, t * 0.5, c))
        else:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#333"/>' % (
                x0, y0, b["front"] * sc, b["depth"] * sc, c))
        o.append('<text x="%.1f" y="%.1f" font-family="sans-serif" font-size="9">%s %s</text>' % (
            x0, y0 + cell - 14, b["id"][4:], b["class"]))
    o.append("</svg>")
    return "\n".join(o) + "\n"


def write(data, out):
    os.makedirs(out, exist_ok=True)
    files = {"district_buildings.json": json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
             "district_buildings.csv": to_csv(data), "district_catalog.svg": to_svg(data)}
    for n, t in files.items():
        with open(os.path.join(out, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    return {n: hashlib.sha256(t.encode("utf-8")).hexdigest() for n, t in files.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=1990)
    ap.add_argument("--profile", choices=sorted(PROFILES), default="kanon")
    ap.add_argument("--plots", help="JSON: lista 240 dzialek {id, frontage_m, street_type main|side, corner, courtyard}")
    ap.add_argument("--out", default=os.path.join("production", "dzielnica_out"))
    ap.add_argument("--max-win-per-wing", type=int, default=MAX_WIN_PER_WING,
                    help="naroznik: maks. okien na skrzydlo (domyslnie 12; min 6)")
    a = ap.parse_args(argv)
    plots = None
    if a.plots:
        with open(a.plots, encoding="utf-8") as f:
            plots = json.load(f)["plots"]
    data = generate(a.seed, a.profile, plots, a.max_win_per_wing)
    errs = validate(data)
    if errs:
        print("BLEDY WALIDACJI:\n" + "\n".join(errs[:50]), file=sys.stderr)
        return 2
    h = write(data, a.out)
    print(json.dumps({"ok": True, "counts": data["counts"], "corner_classes": data["corner_classes"], "out": a.out, "sha256": h}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
