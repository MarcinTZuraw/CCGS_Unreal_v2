# __N__ - content check in the editor (headless), after Scripts/ccgs_aaa_setup.py:
#   python <CCGS>/tools/ue_run.py python --uproject <...>/__N__.uproject --script Scripts/ccgs_verify_content.py
# Per genre: test map exists, has a PlayerStart, a GameMode override and a DefaultExperience (AC-C07); the
# GameFeatureData adds the feature component through GameFeatureAction_AddComponents (AC-C04); DT_FxEvents and
# DT_FxSlots exist. Result: Saved/CCGS/verify_content.json and "CCGS_VERIFY OK {...}" / "CCGS_VERIFY FAILED {...}".
import json
import os
import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
CFG = json.load(open(os.path.join(PROJECT, "Scripts", "ccgs_aaa_config.json"), encoding="utf-8"))
NAME = CFG["name"]
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SETUP = getattr(unreal, NAME + "EditorSetup")
out = {"genres": {}, "errors": []}
try:
    SETUP.load_genre_modules()
except Exception as e:
    out["errors"].append("load_genre_modules: %r" % e)
for path in ("/Game/FX/DT_FxEvents", "/Game/FX/DT_FxSlots"):
    if not eal.does_asset_exist(path):
        out["errors"].append("missing " + path)
for g in CFG["genres"]:
    plugin = CFG["plugins"][g]
    r = {"map": CFG["maps"][g]}
    try:
        if not eal.does_asset_exist(r["map"]):
            raise RuntimeError("map missing")
        les.load_level(r["map"])
        actors = eas.get_all_level_actors()
        r["player_starts"] = sum(1 for a in actors if isinstance(a, unreal.PlayerStart))
        ws = unreal.EditorLevelLibrary.get_editor_world().get_world_settings()
        gm = ws.get_editor_property("default_game_mode")
        r["game_mode"] = gm.get_name() if gm else ""
        exp = ws.get_editor_property("default_experience") if hasattr(ws, "default_experience") else None
        r["experience"] = exp.get_path_name() if exp else ""
        gfd = eal.load_asset("/%s/%s" % (plugin, plugin))
        r["actions"] = [str(x) for x in SETUP.describe_game_feature_data(gfd)] if gfd else []
        if r["player_starts"] < 1:
            out["errors"].append("%s: no PlayerStart" % g)
        if not r["game_mode"]:
            out["errors"].append("%s: no GameMode override" % g)
        if not r["experience"]:
            out["errors"].append("%s: no DefaultExperience" % g)
        if not any("AddComponents" in a and plugin + "Feature" in a for a in r["actions"]):
            out["errors"].append("%s: GameFeatureData has no AddComponents action with %sFeature: %s" % (g, plugin, r["actions"]))
    except Exception as e:
        out["errors"].append("%s: %r" % (g, e))
    out["genres"][g] = r
p = os.path.join(unreal.Paths.project_saved_dir(), "CCGS", "verify_content.json")
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1)
(unreal.log_error if out["errors"] else unreal.log)(("CCGS_VERIFY FAILED " if out["errors"] else "CCGS_VERIFY OK ") + json.dumps(out))
unreal.SystemLibrary.quit_editor()
