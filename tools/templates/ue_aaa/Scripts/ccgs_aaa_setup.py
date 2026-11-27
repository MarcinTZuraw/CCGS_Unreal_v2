# __N__ - CCGS AAA skeleton content setup (wlasny_PP). Runs inside the editor, headless:
#   python <CCGS>/tools/ue_run.py python --uproject <...>/__N__.uproject --script Scripts/ccgs_aaa_setup.py
#   or 07_przygotuj_tresc_content.bat
# Creates: physical materials + surface materials, imported sounds (SourceArt/Audio, SourceArt/External/sfx), mix assets
# from the effects spec (SCON_<concurrency class>, ATT_<attenuation class>, SCL_<bus>, SMIX_Ducking), DT_FxEvents and
# DT_FxSlots (Scripts/fx_events.json, Scripts/fx_slots.json + Scripts/fx_overrides.json from `ue_run fx-import`),
# genre data tables, experiences, GameFeatureData of every Genre* plugin (AddComponents: feature component on the
# player controller), the procedural racing car, the main menu map and the test map of every genre plugin.
# Existing maps are kept (delete a map yourself to rebuild it). Result: Saved/CCGS/aaa_setup_result.json and the log
# line "CCGS_AAA_SETUP OK {...}" (or "CCGS_AAA_SETUP FAILED {...}").
import json
import os
import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
CFG = json.load(open(os.path.join(PROJECT, "Scripts", "ccgs_aaa_config.json"), encoding="utf-8"))
NAME = CFG["name"]
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
res = {"genre_modules": [], "physmats": 0, "sounds": 0, "external_sounds": 0, "mix_assets": 0, "fx_events": 0, "fx_slots": 0,
       "data_tables": 0, "experiences": 0, "game_feature_data": 0, "game_feature_actions": {}, "car": "", "maps": [],
       "maps_kept": [], "licences": {}, "errors": [], "warnings": []}
EDITOR_SETUP = getattr(unreal, NAME + "EditorSetup")

# ------------------------------------------------------------------ genre modules (explicitly loaded plugins)
try:
    res["genre_modules"] = [str(x) for x in EDITOR_SETUP.load_genre_modules()]
except Exception as e:
    res["errors"].append("load_genre_modules: %r" % e)
for g in CFG["genres"]:
    if unreal.load_class(None, CFG["pawns"][g]) is None:
        res["errors"].append("pawn class %s not loaded (plugin %s)" % (CFG["pawns"][g], CFG["plugins"][g]))

SURFACE_RGB = {"concrete": (0.45, 0.45, 0.47), "metal": (0.75, 0.7, 0.55), "wood": (0.45, 0.28, 0.12), "dirt": (0.32, 0.22, 0.12),
               "grass": (0.2, 0.45, 0.12), "water": (0.15, 0.3, 0.6), "sand": (0.8, 0.7, 0.45), "snow": (0.92, 0.92, 0.95),
               "glass": (0.6, 0.8, 0.9), "flesh": (0.6, 0.2, 0.2), "asphalt": (0.12, 0.12, 0.13), "stone": (0.42, 0.4, 0.37),
               "mud": (0.25, 0.18, 0.1), "gravel": (0.5, 0.47, 0.43), "ice": (0.7, 0.85, 0.95), "fabric": (0.5, 0.25, 0.4),
               "plastic": (0.85, 0.35, 0.15)}


def ensure(path, cls, factory):
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    return tools.create_asset(name, folder, cls, factory)


def save(asset):
    if asset:
        eal.save_loaded_asset(asset, only_if_is_dirty=False)


def cap(s):
    return s[:1].upper() + s[1:]


# ------------------------------------------------------------------ physical materials + surface materials
PM, MI = {}, {}
for i, s in enumerate(CFG["surfaces"]):
    pm = ensure("/Game/FX/PhysMats/PM_%s" % cap(s), unreal.PhysicalMaterial, unreal.PhysicalMaterialFactoryNew())
    pm.set_editor_property("surface_type", getattr(unreal.PhysicalSurface, "SURFACE_TYPE%d" % (i + 1)))
    save(pm)
    PM[s] = pm
    mi = ensure("/Game/FX/PhysMats/MI_%s" % cap(s), unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi, eal.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
    r, g, b = SURFACE_RGB.get(s, (0.5, 0.5, 0.5))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(r, g, b, 1.0))
    save(mi)
    MI[s] = mi
    res["physmats"] += 1


# ------------------------------------------------------------------ sounds
def import_files(src_dir, dest, exts):
    if not os.path.isdir(src_dir):
        return []
    tasks = []
    for fn in sorted(os.listdir(src_dir)):
        if fn.lower().endswith(exts):
            t = unreal.AssetImportTask()
            t.set_editor_property("filename", os.path.join(src_dir, fn))
            t.set_editor_property("destination_path", dest)
            t.set_editor_property("automated", True)
            t.set_editor_property("replace_existing", True)
            t.set_editor_property("save", True)
            tasks.append(t)
    if tasks:
        tools.import_asset_tasks(tasks)
    out = []
    for t in tasks:
        out += [str(p) for p in (t.get_editor_property("imported_object_paths") or [])]
    return out


def import_sounds(src_dir, dest):
    n = 0
    for p in import_files(src_dir, dest, (".wav", ".ogg", ".flac", ".aif", ".aiff")):
        n += 1
        a = eal.load_asset(p)
        base = p.rsplit("/", 1)[-1].split(".")[0]
        if isinstance(a, unreal.SoundWave) and base[2:] in CFG["looping_sounds"]:
            a.set_editor_property("looping", True)
            save(a)
    return n


res["sounds"] = import_sounds(os.path.join(PROJECT, "SourceArt", "Audio"), "/Game/FX/Audio")
res["external_sounds"] = import_sounds(os.path.join(PROJECT, "SourceArt", "External", "sfx"), "/Game/External/Audio")

# ------------------------------------------------------------------ mix assets from the effects spec
RULE = {"stop_oldest": "STOP_OLDEST", "stop_farthest": "STOP_FARTHEST_THEN_OLDEST", "stop_quietest": "STOP_QUIETEST",
        "stop_lowest_priority": "STOP_LOWEST_PRIORITY", "crossfade": "STOP_OLDEST"}
for cc, d in sorted(CFG["concurrency_classes"].items()):
    try:
        sc = ensure("/Game/FX/Mix/SCON_" + cc, unreal.SoundConcurrency, unreal.SoundConcurrencyFactory())
        c = sc.get_editor_property("concurrency")
        c.set_editor_property("max_count", int(d["max_voices"]))
        c.set_editor_property("resolution_rule", getattr(unreal.MaxConcurrentResolutionRule, RULE.get(d["steal"], "STOP_OLDEST")))
        if d["steal"] == "crossfade":
            c.set_editor_property("voice_steal_release_time", 1.0)
        sc.set_editor_property("concurrency", c)
        save(sc)
        res["mix_assets"] += 1
    except Exception as e:
        res["errors"].append("SCON_%s: %r" % (cc, e))
FALLOFF = {"att_near": 1500.0, "att_mid": 4000.0, "att_far": 15000.0, "att_huge": 50000.0}
for att, falloff in sorted(FALLOFF.items()):
    try:
        a = ensure("/Game/FX/Mix/ATT_" + att, unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
        st = a.get_editor_property("attenuation")
        st.set_editor_property("falloff_distance", falloff)
        a.set_editor_property("attenuation", st)
        save(a)
        res["mix_assets"] += 1
    except Exception as e:
        res["errors"].append("ATT_%s: %r" % (att, e))
for bus in CFG["buses"]:
    try:
        save(ensure("/Game/FX/Mix/SCL_" + bus, unreal.SoundClass, unreal.SoundClassFactory()))
        res["mix_assets"] += 1
    except Exception as e:
        res["errors"].append("SCL_%s: %r" % (bus, e))
try:
    save(ensure("/Game/FX/Mix/SMIX_Ducking", unreal.SoundMix, unreal.SoundMixFactory()))
    res["mix_assets"] += 1
except Exception as e:
    res["errors"].append("SMIX_Ducking: %r" % e)


# ------------------------------------------------------------------ effects tables
def table(path, struct_name, rows):
    st = getattr(unreal, struct_name, None)
    if st is None:
        res["errors"].append("row struct %s not found" % struct_name)
        return 0
    f = unreal.DataTableFactory()
    f.set_editor_property("struct", st.static_struct())
    dt = ensure(path, unreal.DataTable, f)
    if not unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt, json.dumps(rows)):
        res["errors"].append("fill_data_table_from_json_string failed: " + path)
    save(dt)
    return len(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))


def jload(rel):
    return json.load(open(os.path.join(PROJECT, "Scripts", rel), encoding="utf-8"))


events = jload("fx_events.json")
slots = jload("fx_slots.json")
ov_path = os.path.join(PROJECT, "Scripts", "fx_overrides.json")
if os.path.isfile(ov_path):  # written by `ue_run fx-import` (inventory assets copied into this project, with provenance)
    by_key = {(r["Event"], r["Surface"], r["VariantGenre"]): r for r in slots}
    for o in jload("fx_overrides.json").get("rows", []):
        k = (o["Event"], o.get("Surface") or "None", o.get("VariantGenre") or "None")
        base = dict(by_key.get(k) or {})
        if not base:
            res["warnings"].append("override for unknown slot %s skipped" % (k,))
            continue
        base.update({kk: v for kk, v in o.items() if kk not in ("Name", "Event", "Surface", "VariantGenre")})
        by_key[k] = base
    slots = list(by_key.values())
for r in slots:  # references to assets that did not import are reported and cleared, never silently kept
    for k in ("Sound", "Niagara"):
        p = r.get(k) or ""
        if p and not eal.does_asset_exist(p.split(".")[0]):
            res["warnings"].append("slot %s: %s %s missing, cleared" % (r["Name"], k, p))
            r[k] = ""
    res["licences"][r.get("Licence", "wlasny_PP")] = res["licences"].get(r.get("Licence", "wlasny_PP"), 0) + 1
res["fx_events"] = table("/Game/FX/DT_FxEvents", NAME + "FxEventDef", events)
res["fx_slots"] = table("/Game/FX/DT_FxSlots", NAME + "FxSlot", slots)
if res["fx_events"] != len(events):
    res["errors"].append("DT_FxEvents rows %d/%d" % (res["fx_events"], len(events)))

# genre data tables (plugin content)
res["data_tables"] += 1 if table("/GenreRpg/Data/DT_RpgLevels", "GenreRpgLevelRow", [
    {"Name": str(i), "XpToNext": 100 * i, "MaxHealth": 100.0 + 20 * (i - 1)} for i in range(1, 11)]) == 10 else 0
res["data_tables"] += 1 if table("/GenreRpg/Data/DT_RpgItems", "GenreRpgItemRow", [
    {"Name": "old_blade", "DisplayName": "NSLOCTEXT(\"GenreRpg\", \"OldBlade\", \"Old blade\")", "Slot": "weapon", "Value": 5},
    {"Name": "potion", "DisplayName": "NSLOCTEXT(\"GenreRpg\", \"Potion\", \"Potion\")", "Slot": "consumable", "Value": 1},
    {"Name": "leather_armour", "DisplayName": "NSLOCTEXT(\"GenreRpg\", \"Armour\", \"Leather armour\")", "Slot": "armour", "Value": 3}]) == 3 else 0
res["data_tables"] += 1 if table("/GenreSurvivalHorror/Data/DT_HorrorRecipes", "GenreSurvivalHorrorRecipeRow", [
    {"Name": "mixed_herb", "Inputs": {"herb_green": 2}, "Output": "mixed_herb", "OutputCount": 1},
    {"Name": "handgun_ammo", "Inputs": {"gunpowder": 2}, "Output": "ammo_handgun", "OutputCount": 15}]) == 2 else 0

# ------------------------------------------------------------------ experiences + GameFeatureData
EXP_CLASS = getattr(unreal, NAME + "ExperienceDefinition")
BEDS = {"survival_horror": ["ambient", "weather_rain"], "strategy": ["ambient", "weather_wind"], "action_adventure": ["ambient", "weather_wind"]}


def experience(path, gid, pawn, features, menu=False):
    f = unreal.DataAssetFactory()
    f.set_editor_property("data_asset_class", EXP_CLASS)
    exp = ensure(path, EXP_CLASS, f)
    exp.set_editor_property("genre_id", gid)
    exp.set_editor_property("hybrid_genres", [])
    exp.set_editor_property("game_features_to_enable", features)
    exp.set_editor_property("pawn_class", unreal.SoftClassPath(pawn))
    exp.set_editor_property("is_menu", menu)
    exp.set_editor_property("show_mouse_cursor", menu or gid in CFG["cursor"])
    exp.set_editor_property("music_state", "explore" if menu else CFG["music"].get(gid, "explore"))
    exp.set_editor_property("ambient_beds", [unreal.Name(b) for b in BEDS.get(gid, ["ambient"])])
    save(exp)
    res["experiences"] += 1
    return exp


EXP = {"menu": experience("/Game/Experiences/DA_Exp_menu", "menu", "/Script/Engine.SpectatorPawn", [], True)}
PC_CLASS = "/Script/%s.%sPlayerController" % (NAME, NAME)
for g in CFG["genres"]:
    plugin = CFG["plugins"][g]
    try:
        EXP[g] = experience(CFG["experiences"][g], g, CFG["pawns"][g], [plugin])
    except Exception as e:
        res["errors"].append("experience %s: %r" % (g, e))
    gfd_path = "/%s/%s" % (plugin, plugin)
    try:
        if eal.does_asset_exist(gfd_path):
            gfd = eal.load_asset(gfd_path)
        else:
            f = unreal.DataAssetFactory()
            f.set_editor_property("data_asset_class", unreal.GameFeatureData)
            gfd = tools.create_asset(plugin, "/" + plugin, unreal.GameFeatureData, f)
        if not EDITOR_SETUP.configure_game_feature_data(gfd, PC_CLASS, CFG["features"][g]):
            res["errors"].append("ConfigureGameFeatureData failed: %s" % gfd_path)
        save(gfd)
        res["game_feature_actions"][g] = [str(x) for x in EDITOR_SETUP.describe_game_feature_data(gfd)]
        res["game_feature_data"] += 1 if eal.does_asset_exist(gfd_path) else 0
    except Exception as e:  # plugin content not mounted
        res["errors"].append("GameFeatureData %s: %r" % (gfd_path, e))

def make_gfd(plugin, component, key):
    gfd_path = "/%s/%s" % (plugin, plugin)
    try:
        if eal.does_asset_exist(gfd_path):
            gfd = eal.load_asset(gfd_path)
        else:
            f = unreal.DataAssetFactory()
            f.set_editor_property("data_asset_class", unreal.GameFeatureData)
            gfd = tools.create_asset(plugin, "/" + plugin, unreal.GameFeatureData, f)
        if not EDITOR_SETUP.configure_game_feature_data(gfd, PC_CLASS, component):
            res["errors"].append("ConfigureGameFeatureData failed: %s" % gfd_path)
        save(gfd)
        res["game_feature_actions"][key] = [str(x) for x in EDITOR_SETUP.describe_game_feature_data(gfd)]
        res["game_feature_data"] += 1 if eal.does_asset_exist(gfd_path) else 0
    except Exception as e:  # plugin content not mounted
        res["errors"].append("GameFeatureData %s: %r" % (gfd_path, e))


# modifiers (Mod<Id>): their component joins the core player controller next to any genre feature
for m in CFG.get("modifiers", []):
    make_gfd(CFG["mod_plugins"][m], CFG["mod_components"][m], "mod:" + m)

# ------------------------------------------------------------------ racing car (procedural glTF, wlasny_PP)
car = CFG["car"]
car_path = "%s/%s" % (car["dest"], car["asset"])
try:
    if not eal.does_asset_exist(car_path):
        imported = import_files(os.path.dirname(os.path.join(PROJECT, car["gltf"])), car["dest"], (".gltf",))
        meshes = [p for p in imported if isinstance(eal.load_asset(p), unreal.SkeletalMesh)]
        if not meshes:
            meshes = [p for p in eal.list_assets(car["dest"], recursive=True) if isinstance(eal.load_asset(p), unreal.SkeletalMesh)]
        if meshes and meshes[0].split(".")[0] != car_path:
            eal.rename_asset(meshes[0].split(".")[0], car_path)
    sk = eal.load_asset(car_path) if eal.does_asset_exist(car_path) else None
    if sk is None:
        res["errors"].append("racing car not imported: %s (SourceArt/Vehicle)" % car_path)
    else:
        pa = sk.get_editor_property("physics_asset")
        if pa is None:
            pas = [p for p in eal.list_assets(car["dest"], recursive=True) if isinstance(eal.load_asset(p), unreal.PhysicsAsset)]
            if pas:
                sk.set_editor_property("physics_asset", eal.load_asset(pas[0]))
                save(sk)
                pa = sk.get_editor_property("physics_asset")
        res["car"] = "%s physics=%s" % (car_path, pa.get_path_name() if pa else "none")
        if pa is None:
            res["errors"].append("racing car has no physics asset")
        else:
            # the imported physics asset is the engine default capsule around body + wheels (it sticks out below the
            # tyres, the Chaos wheels never reach the road); replace it with the chassis box from the generator
            box = car["collision_box"]
            err = EDITOR_SETUP.set_box_collision(sk, unreal.Vector(*box["center"]), unreal.Vector(*box["size"]))
            if err:
                res["errors"].append("racing car collision: %s" % err)
            else:
                save(pa)
                res["car"] += " collision=box %s size %s" % (box["center"], box["size"])
except Exception as e:
    res["errors"].append("racing car: %r" % e)

# ------------------------------------------------------------------ maps
MESH = {k: eal.load_asset("/Engine/BasicShapes/" + k) for k in ("Cube", "Plane", "Sphere", "Cylinder")}


def block(x, y, z, sx, sy, sz, surface="concrete", mesh="Cube", label=None, movable=False, tags=()):
    a = eas.spawn_actor_from_object(MESH[mesh], unreal.Vector(x, y, z))
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    comp = a.get_editor_property("static_mesh_component")
    if surface in MI:
        comp.set_material(0, MI[surface])
        bi = comp.get_editor_property("body_instance")
        bi.set_editor_property("phys_material_override", PM[surface])
        comp.set_editor_property("body_instance", bi)
    if movable:
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    if tags:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        comp.set_collision_profile_name("OverlapAllDynamic")
    if label:
        a.set_actor_label(label)
    return a


def pickup(x, y, z, item=None):
    return block(x, y, z, 0.4, 0.4, 0.4, "metal", "Sphere", None, True, ("Pickup", item) if item else ("Pickup",))


def actor(cls_path, x, y, z, yaw=0.0, label=None, **props):
    cls = unreal.load_class(None, cls_path)
    if cls is None:
        res["errors"].append("class %s not found" % cls_path)
        return None
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
    for k, v in props.items():
        a.set_editor_property(k, v)
    if label:
        a.set_actor_label(label)
    return a


def lighting(sun=8.0, sky=1.0, fog=0.02, pitch=-40.0):
    d = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, pitch, 30))
    lc = d.get_editor_property("light_component")
    lc.set_editor_property("intensity", sun)
    lc.set_editor_property("atmosphere_sun_light", True)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    s = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 800))
    sc = s.get_editor_property("light_component")
    sc.set_editor_property("real_time_capture", True)
    sc.set_editor_property("intensity", sky)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    f = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    f.get_editor_property("component").set_editor_property("fog_density", fog)


def start(x, y, z, yaw=0.0):
    eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))


def arena(size=40.0, surface="concrete"):
    block(0, 0, -50, size, size, 1, surface, label="Floor")
    half = size * 50
    for sx, sy, x, y in ((size, 0.5, 0, half), (size, 0.5, 0, -half), (0.5, size, half, 0), (0.5, size, -half, 0)):
        block(x, y, 150, sx, sy, 4, "concrete")


def surface_patches():
    for i, s in enumerate(CFG["surfaces"]):
        block(-1600 + (i % 9) * 400, 900 + (i // 9) * 400, -45, 3.5, 3.5, 1, s, label="Patch_" + s)


def P(g, cls):
    return "/Script/%s.%s" % (CFG["plugins"][g], cls)


def layout(g):
    if g == "racing":
        block(0, 0, -50, 200, 200, 1, "asphalt", label="Track")
        for sx, sy, x, y in ((200, 1, 0, 10000), (200, 1, 0, -10000), (1, 200, 10000, 0), (1, 200, -10000, 0)):
            block(x, y, 100, sx, sy, 3, "metal")
        for i, (x, y, yaw) in enumerate(((3000, 0, 0), (7000, 4000, 90), (0, 7000, 180), (-7000, 0, 270))):
            actor(P(g, "GenreRacingCheckpoint"), x, y, 150, yaw, "Checkpoint%d" % i, index=i)
        for i in range(6):
            block(2500 + i * 1200, (i % 2) * 1500 - 750, 60, 2, 2, 2, "wood")
        block(0, -4000, -45, 30, 10, 1, "gravel", label="GravelPatch")
        start(0, 0, 120)
    elif g == "platformer":
        block(-600, 0, -50, 6, 6, 1, "grass", label="StartPad")
        for i in range(12):
            z = (i % 4) * 120
            block(i * 450, 0, z - 50, 3, 3, 1, ["concrete", "wood", "metal", "grass"][i % 4], label="Platform%02d" % i)
            actor(P(g, "GenrePlatformerCollectible"), i * 450, 0, z + 120)
        actor(P(g, "GenrePlatformerCheckpoint"), 2250, 0, 250, 0, "Checkpoint")
        actor(P(g, "GenrePlatformerSpring"), 900, 0, 40, 0, "Spring")
        actor(P(g, "GenrePlatformerHazardVolume"), 2500, 0, -600, 0, "KillZone").set_actor_scale3d(unreal.Vector(20, 2, 1))
        start(-600, 0, 120)
    elif g == "strategy":
        block(0, 0, -50, 120, 120, 1, "grass", label="Battlefield")
        for i in range(8):
            block(-3000 + i * 800, 1500 * ((-1) ** i), 100, 2, 2, 3, "stone")
        for i in range(5):
            actor(P(g, "GenreStrategyUnit"), -400 + i * 200, -300, 100, 0, "Unit%d" % i)
        nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 0))
        nav.set_actor_scale3d(unreal.Vector(60, 60, 5))
        start(-800, 0, 400)
    elif g == "survival_horror":
        arena(30, "concrete")
        for i in range(6):
            block(-1000 + i * 400, 0 if i % 2 else 600, 150, 0.4, 8, 4, "wood")
        for i in range(2):
            pickup(-1200 + i * 300, -900, 40, "herb_green")
        pickup(-300, -900, 40, "gunpowder")
        actor(P(g, "GenreSurvivalHorrorSaveRoom"), -1200, -1000, 150, 0, "SaveRoom")
        actor(P(g, "GenreSurvivalHorrorDoor"), 200, -600, 110, 0, "Door")
        actor(P(g, "GenreSurvivalHorrorThreat"), 1200, 900, 120, 180, "Threat")
        nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 0))
        nav.set_actor_scale3d(unreal.Vector(16, 16, 4))
        surface_patches()
        start(-1300, -300, 120)
    elif g == "action_adventure":
        arena(40, "stone")
        block(600, 0, 70, 1, 4, 1.4, "stone", label="LowWall")
        block(600, 1000, 300, 1, 4, 6, "stone", label="ClimbWall")
        shrine = actor(P(g, "GenreActionAdventureShrine"), -1200, -600, 30, 0, "Shrine")
        actor(P(g, "GenreActionAdventureGate"), 1500, -600, 150, 0, "Gate")
        door = actor(P(g, "GenreActionAdventureDoor"), 1500, 600, 150, 0, "PuzzleDoor")
        lever = actor(P(g, "GenreActionAdventureSwitch"), 1100, 400, 50, 0, "Lever")
        if lever and door:
            lever.set_editor_property("doors", [door])
        actor(P(g, "GenreActionAdventureSecret"), -1600, 1600, 100, 0, "Secret")
        surface_patches()
        start(-1500, 0, 120)
    else:
        arena(40, "concrete")
        surface_patches()
        for i in range(4):
            block(-800 + i * 500, -900, 100 + i * 25, 2, 2, 2 + i * 0.5, "metal" if g == "fps" else "wood", label="Ledge%d" % i)
        if g == "fps":
            for i in range(5):
                actor(P(g, "GenreFpsTargetDummy"), 1600, -800 + i * 400, 100, 180, "Target%d" % i)
            for i in range(4):
                pickup(-1000 + i * 400, -300, 40)
        elif g == "tpp_action":
            for i in range(3):
                actor(P(g, "GenreTppActionDummy"), 800, -400 + i * 400, 100, 180, "Dummy%d" % i)
        elif g == "rpg":
            actor(P(g, "GenreRpgNpc"), 400, 300, 100, 180, "QuestGiver")
            pickup(1200, -600, 40, "old_blade")
            pickup(-600, -300, 40, "potion")
        start(-1500, 0, 120)


def make_map(gid):
    path = "/Game/Maps/L_MainMenu" if gid == "MainMenu" else CFG["maps"][gid]
    if eal.does_asset_exist(path):
        res["maps_kept"].append(path)
        return
    les.new_level(path)
    world = unreal.EditorLevelLibrary.get_editor_world()
    if gid == "MainMenu":
        lighting(6.0, 1.0, 0.01)
        block(0, 0, -50, 30, 30, 1, "grass")
        for i, s in enumerate(CFG["surfaces"]):
            block(600, -2550 + i * 300, 100, 1.5, 1.5, 1.5 + (i % 3), s)
        start(-600, 0, 200)
        exp = EXP["menu"]
    else:
        dark = gid == "survival_horror"
        lighting(0.3 if dark else 8.0, 0.15 if dark else 1.0, 0.25 if dark else 0.02, -10.0 if dark else -40.0)
        layout(gid)
        exp = EXP.get(gid)
    ws = world.get_world_settings()
    gm = unreal.load_class(None, "/Script/%s.%sGameMode" % (NAME, NAME))
    if gm:
        ws.set_editor_property("default_game_mode", gm)  # GameMode override of the map (AC-C07)
    if hasattr(ws, "default_experience") and exp:
        ws.set_editor_property("default_experience", exp)
    else:
        res["errors"].append("map %s: World Settings class is not %sWorldSettings or no experience" % (gid, NAME))
    if les.save_current_level():
        res["maps"].append(path)
    else:
        res["errors"].append("save failed: " + path)


for gid in ["MainMenu"] + CFG["genres"]:
    try:
        make_map(gid)
    except Exception as e:
        res["errors"].append("map %s: %r" % (gid, e))
for gid in CFG["genres"]:
    if not eal.does_asset_exist(CFG["maps"][gid]):
        res["errors"].append("test map missing: " + CFG["maps"][gid])

if res["sounds"] == 0 and not eal.does_directory_exist("/Game/FX/Audio"):
    res["errors"].append("no sounds imported from SourceArt/Audio")
GFD_EXPECTED = len(CFG["genres"]) + len(CFG.get("modifiers", []))  # one per Genre* and one per Mod* plugin
if res["game_feature_data"] != GFD_EXPECTED:
    res["errors"].append("GameFeatureData %d/%d" % (res["game_feature_data"], GFD_EXPECTED))
for g, acts in res["game_feature_actions"].items():
    if not any("AddComponents" in a for a in acts):
        res["errors"].append("GameFeatureData of %s has no AddComponents action: %s" % (g, acts))

out = os.path.join(unreal.Paths.project_saved_dir(), "CCGS", "aaa_setup_result.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=1)
if res["errors"]:
    unreal.log_error("CCGS_AAA_SETUP FAILED " + json.dumps(res))
else:
    unreal.log("CCGS_AAA_SETUP OK " + json.dumps(res))
unreal.SystemLibrary.quit_editor()
