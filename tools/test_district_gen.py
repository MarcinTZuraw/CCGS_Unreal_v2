"""Testy generatora budynkow dzielnicy (tools/district_gen.py). Offline, bez zaleznosci."""
import json, os, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import district_gen as dg  # noqa: E402


class DistrictGen(unittest.TestCase):
    def setUp(self):
        self.d = dg.generate(1990)

    def test_exactly_240_buildings_and_class_counts(self):
        self.assertEqual(len(self.d["buildings"]), 240)
        self.assertEqual(self.d["counts"], {"A": 60, "B": 84, "C": 72, "D": 24})

    def test_deterministic_same_seed(self):
        a = json.dumps(dg.generate(1990), sort_keys=True)
        self.assertEqual(a, json.dumps(dg.generate(1990), sort_keys=True))
        self.assertNotEqual(a, json.dumps(dg.generate(1991), sort_keys=True))

    def test_validates_all_profiles(self):
        for prof in dg.PROFILES:
            self.assertEqual(dg.validate(dg.generate(7, prof)), [], prof)

    def test_dims_in_range(self):
        for b in self.d["buildings"]:
            p = dg.PROFILES["kanon"][b["class"]]
            if b["class"] == "D":
                self.assertEqual(b["windows_layout"], "10+1+12")
                self.assertTrue(b["corner_window"])
            else:
                self.assertTrue(p["front"][0] <= b["front"] <= p["front"][1])
            self.assertEqual(b["sill_internal"], 1.0)
            self.assertGreater(b["height_above_ground"], 0)

    def test_window_rhythm_axis_range_constants(self):
        r = dg.WINDOW_RHYTHM
        self.assertEqual((r["axis_min"], r["axis_max"], r["opening"]), (1.40, 1.80, 1.00))
        self.assertEqual((dg.MIN_PIER, dg.MAX_PIER), (0.25, 0.80))

    def test_window_size_by_class_and_corner_class(self):
        self.assertEqual(dg.WINDOW_SIZE, {"A": (2.20, 1.15), "B": (2.03, 1.08), "C": (1.85, 1.00)})
        for prof in dg.PROFILES:
            for b in dg.generate(1990, prof)["buildings"]:
                k = b["corner_class"] if b["class"] == "D" else b["class"]
                h, w = dg.WINDOW_SIZE[k]
                self.assertEqual((b["window"]["h"], b["window"]["w"]), (h, w), b["id"])
                for f in (b["facade"].values() if b["class"] == "D" else [b["facade"]]):
                    self.assertEqual((f["opening_h"], f["opening_w"]), (h, w))
                    self.assertGreaterEqual(f["pier"], 0.25 - 1e-6)
        for b in dg.generate(1990)["buildings"]:
            if b["class"] == "D":  # D = najbogatsza klasa: okna tylko A/B, nigdy C
                self.assertIn(b["corner_class"], ("A", "B")); self.assertNotEqual(b["window"]["w"], 1.00)
        d = dg.generate(1990); a = next(b for b in d["buildings"] if b["class"] == "A"); a["window"]["w"] = 1.0
        self.assertTrue(any("rozmiar okna" in e for e in dg.validate(d)))

    def test_narrow_pier_gives_fewer_windows(self):
        self.assertIn(10, dg.rhythm_counts(14.0, 1.15))      # os 1,40 -> filar 0,25 OK
        self.assertNotIn(10, dg.rhythm_counts(14.0, 1.20))   # filar 0,20 < 0,25 -> odpada
        self.assertEqual(dg.choose_windows(14.0, 10, 10, 1.20), 9)
        d = dg.generate(1990); a = next(b for b in d["buildings"] if b["class"] == "A")
        a["facade"]["pier"] = 0.20
        self.assertTrue(any("filar" in e or "okna" in e for e in dg.validate(d)))

    def test_window_rhythm_fills_front_evenly_all_facades_both_profiles(self):
        for prof in dg.PROFILES:
            for b in dg.generate(3, prof)["buildings"]:
                fs = [(b["facade"]["main"], b["wing_main"]), (b["facade"]["side"], b["wing_side"])] \
                    if b["class"] == "D" else [(b["facade"], b["front"])]
                for f, L in fs:
                    self.assertTrue(1.40 - 1e-6 <= f["axis"] <= 1.80 + 1e-6, b["id"])
                    self.assertIn(f["opening_w"], (1.15, 1.08, 1.00))
                    self.assertTrue(0.25 - 1e-6 <= f["pier"] <= 0.80 + 1e-6, b["id"])
                    self.assertAlmostEqual(f["pier"], f["axis"] - f["opening_w"], places=2)
                    self.assertLessEqual(abs(f["windows"] * f["axis"] - L), 0.06 * f["windows"], b["id"])
                    self.assertLessEqual(abs(f["edge"] - f["pier"] / 2), 0.06, b["id"])  # brak duzych pol skrajnych

    def test_choose_windows_examples(self):
        self.assertEqual(dg.choose_windows(11.0, 7, 8), 7)   # os 1,571
        self.assertEqual(dg.choose_windows(14.0, 7, 8), 8)   # os 1,75
        self.assertEqual(dg.choose_windows(12.0, 7, 7), 7)   # os 1,714
        self.assertEqual(dg.choose_windows(10.0, 4, 5), 6)   # 4-5 nie miesci sie w 1,40-1,80 -> 6 (os 1,667)
        self.assertEqual(dg.choose_windows(20.0, 7, 8), 12)  # os 1,667
        f = dg.facade(11.0, 7)
        self.assertAlmostEqual(f["axis"], 1.57, places=2); self.assertAlmostEqual(f["pier"], 0.57, places=2)
        self.assertTrue(dg.rhythm_ok(f, 11.0))
        self.assertFalse(dg.rhythm_ok(dg.facade(10.0, 4), 10.0))

    def test_depth_ranges_C12_to_A18(self):
        for prof in dg.PROFILES:
            P = dg.PROFILES[prof]
            self.assertEqual(P["C"]["depth"][0], 12.0); self.assertEqual(P["A"]["depth"][1], 18.0)
            self.assertTrue(P["C"]["depth"][1] <= P["B"]["depth"][0] and P["B"]["depth"][1] <= P["A"]["depth"][0])
            ds = {}
            for b in dg.generate(5, prof)["buildings"]:
                ds.setdefault(b["class"], set()).add(b["depth"])
                if b["class"] == "D":
                    self.assertGreaterEqual(b["depth"], 14.0)
                    self.assertLessEqual(b["depth"], 18.0)
            self.assertGreater(len(ds["A"]), 1)

    def test_corner_flat_layout_and_min_depth(self):
        self.assertEqual([w for _, w in dg.CORNER_FLAT_LAYOUT], [5.0, 3.0, 5.0])
        for prof in dg.PROFILES:
            p = dg.PROFILES[prof]["D"]
            self.assertEqual(dg.corner_depth(p), 14.0)
            for b in dg.generate(11, prof)["buildings"]:
                if b["class"] == "D":
                    self.assertGreaterEqual(b["depth"], round(13.0 + p["wall"] + p["wall_back"], 2))
                    self.assertEqual([x["w"] for x in b["flat_layout"]], [5.0, 3.0, 5.0])
                    self.assertEqual(b["windows_per_floor"],
                                     b["facade"]["main"]["windows"] + 1 + b["facade"]["side"]["windows"])

    def test_corners_mostly_class_A_taller_with_accent(self):
        for prof in dg.PROFILES:
            d = dg.generate(1990, prof)
            self.assertEqual(d["corner_classes"], {"A": 19, "B": 5})
            ds = [b for b in d["buildings"] if b["class"] == "D"]
            self.assertTrue(all(b["floors_above"] <= 5 for b in ds))
            self.assertTrue(any(b["floors_above"] == 5 for b in ds))
            self.assertTrue(all(b["floors_above"] == 4 for b in ds if b["corner_class"] == "B"))
            nbr = max(b["floors_above"] for b in d["buildings"] if b["class"] in "BC")
            self.assertTrue(any(b["floors_above"] > nbr for b in ds))  # czesto wyzsze od sasiadow
            acc = [b for b in ds if b["raised_corner"]]
            self.assertTrue(acc)
            for b in ds:
                self.assertEqual(b["raised_corner"], b["corner_accent"] is not None)
                if b["corner_accent"]:
                    self.assertIn(b["corner_accent"]["type"], dg.CORNER_ACCENTS)
                    self.assertGreater(b["height_with_accent"], b["height_above_ground"])
        d = dg.generate(1990); x = next(b for b in d["buildings"] if b["class"] == "D"); x["floors_above"] = 6
        self.assertTrue(any("kondygnacje naroznika" in e for e in dg.validate(d)))

    def test_corner_max_windows_per_wing_is_parameter(self):
        self.assertEqual((dg.MIN_WIN_PER_WING, dg.MAX_WIN_PER_WING), (6, 12))
        for prof in dg.PROFILES:
            for seed in (1, 1990):
                for b in dg.generate(seed, prof)["buildings"]:
                    if b["class"] != "D":
                        continue
                    self.assertTrue(6 <= b["facade"]["main"]["windows"] <= 12)
                    self.assertTrue(6 <= b["facade"]["side"]["windows"] <= 12)
                    self.assertLessEqual(b["wing_main"], 21.6 + 1e-6); self.assertLessEqual(b["wing_side"], 21.6 + 1e-6)
        d = dg.generate(1990)
        x = next(b for b in d["buildings"] if b["class"] == "D")
        self.assertEqual((x["wing_main"], x["wing_side"], x["front"], x["windows_layout"]), (16.1, 20.7, 38.4, "10+1+12"))
        x["facade"]["side"]["windows"] = 13
        self.assertTrue(any(">12 okien" in e for e in dg.validate(d)))
        x["facade"]["side"]["windows"] = 5
        self.assertTrue(any("<6 okien" in e for e in dg.validate(d)))
        for cap in (8, 10, 12):
            dc = dg.generate(1990, max_win_per_wing=cap)
            self.assertEqual(dc["max_win_per_wing"], cap); self.assertEqual(dg.validate(dc), [], cap)
            for b in dc["buildings"]:
                if b["class"] == "D":
                    self.assertLessEqual(max(b["facade"]["main"]["windows"], b["facade"]["side"]["windows"]), cap)
        out = tempfile.mkdtemp(prefix="dzgen-cap-")
        self.assertEqual(dg.main(["--seed", "5", "--max-win-per-wing", "8", "--out", out]), 0)
        with open(os.path.join(out, "district_buildings.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["max_win_per_wing"], 8)

    def test_validator_rejects_shallow_corner_and_uneven_windows(self):
        d = dg.generate(1990)
        dd = next(b for b in d["buildings"] if b["class"] == "D"); dd["depth"] = 12.0
        a = next(b for b in d["buildings"] if b["class"] == "A")
        a["front"] = 14.0; a["facade"] = dg.facade(14.0, 6); a["windows_per_floor"] = 6  # os 2,33 > 1,80
        e = dg.validate(d)
        self.assertTrue(any("glebokosc D" in x for x in e)); self.assertTrue(any("okna" in x for x in e))

    def test_oficyna_C_windows_per_flat(self):
        for prof in dg.PROFILES:
            cs = [b for b in dg.generate(1990, prof)["buildings"] if b["class"] == "C"]
            self.assertTrue(any(b["shallow"] for b in cs)); self.assertTrue(any(not b["shallow"] for b in cs))
            for b in cs:
                fw, rw = [x["windows"] for x in b["flat_windows"]]
                self.assertEqual(rw, 3); self.assertIn(fw, (3, 4))
                if b["shallow"]:
                    self.assertEqual(fw, 3); self.assertEqual(b["depth"], 12.0)
                self.assertEqual(b["windows_per_floor"], fw + rw)
                self.assertEqual((b["facade"]["opening_h"], b["facade"]["opening_w"]), (1.85, 1.00))
                self.assertTrue(1.40 - 1e-6 <= b["facade"]["axis"] <= 1.80 + 1e-6)
            share = {k: [x["flat_windows"][0]["windows"] == 4 for x in cs if x["parent_class"] == k and not x["shallow"]]
                     for k in "AB"}
            self.assertGreater(sum(share["A"]) / len(share["A"]), sum(share["B"]) / len(share["B"]))  # bogatszy front -> wiecej 4-okiennych
        d = dg.generate(1990); c = next(b for b in d["buildings"] if b["class"] == "C" and b["shallow"])
        c["flat_windows"][0]["windows"] = 4; c["windows_per_floor"] = 7
        self.assertTrue(any("oficyny" in e for e in dg.validate(d)))

    def test_class_placement_rules(self):
        for b in self.d["buildings"]:
            self.assertEqual(b["placement"], {"A": "main", "B": "side", "C": "courtyard", "D": "corner"}[b["class"]])
            if b["class"] == "C":
                self.assertIsNone(b["gate_passage"]); self.assertIsNone(b["front_door"])
            if b["class"] == "A":
                self.assertTrue(b["skylight_pyramid"]); self.assertEqual(b["handrail_wall_max_cm"], 120)

    def test_height_excludes_cellars(self):
        b = next(x for x in self.d["buildings"] if x["class"] == "C")
        self.assertAlmostEqual(b["height_above_ground"], 3 * 3.0 + 3 * 0.40 + 2.2, places=2)

    def test_gate_every_third_AB(self):
        ab = [b for b in self.d["buildings"] if b["class"] in "AB"]
        self.assertTrue(all((b["gate_passage"] is not None) == ((i + 1) % 3 == 0) for i, b in enumerate(ab)))

    def test_odd_windows_mark_smaller_flat(self):
        for b in self.d["buildings"]:
            if b["class"] != "D":
                self.assertEqual(b["smaller_flat"], b["windows_per_floor"] % 2 == 1)

    def test_special_slots_unassigned_no_pool(self):
        s = self.d["special_slots"]
        self.assertEqual(len(s), len(dg.SPECIAL))
        self.assertTrue(all(x["location"].startswith("NIEPRZYPISANA") for x in s))
        self.assertFalse(any("basen" in x["name"].lower() or "plywal" in x["name"].lower() for x in s))

    def test_example_plots_map_classes(self):
        with open(os.path.join(HERE, "district_plots_example.json"), encoding="utf-8") as f:
            plots = json.load(f)["plots"]
        d = dg.generate(1, plots=plots)
        self.assertEqual(dg.validate(d), [])
        for pl, b in zip(plots, d["buildings"]):
            self.assertEqual(b["class"], dg.classify_plot(pl)); self.assertEqual(b["plot_id"], pl["id"])
        with self.assertRaises(ValueError):
            dg.generate(1, plots=plots[:10])

    def test_cli_writes_outputs(self):
        out = tempfile.mkdtemp(prefix="dzgen-")
        self.assertEqual(dg.main(["--seed", "5", "--out", out]), 0)
        for n in ("district_buildings.json", "district_buildings.csv", "district_catalog.svg"):
            self.assertTrue(os.path.getsize(os.path.join(out, n)) > 0)
        with open(os.path.join(out, "district_buildings.csv"), encoding="utf-8") as f:
            self.assertEqual(len(f.read().strip().splitlines()), 241)


if __name__ == "__main__":
    unittest.main(verbosity=1)
