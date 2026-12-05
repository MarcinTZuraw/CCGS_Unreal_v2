#!/usr/bin/env python3
"""ue_run.py - one runner for the Unreal technical chain (UE 5.7.4 / 5.8.4), stdlib only.

  new      --name N --dir DIR [--engine 5.7|5.8] [--template basic|aaa] [--genre ID] [--mod ID]... [--preset ID]
           basic: C++ module, actor, Automation test, start map script
           aaa:   AAA skeleton (tools/templates/ue_aaa): core module + one GameFeature plugin per genre of the catalogue
                  (.claude/docs/genres/genres.json) + Mod* plugins per modifier, FX layer, Windows .bat files
  genres   [--scaffold-into DIR]                   genre catalogue vs AAA plugins (FAIL if an entry has no acceptance
           criteria); --scaffold-into writes the generated Genre*/Mod* plugins (never overwrites)
  build    [--target editor|game] [--config Development|DebugGame|Shipping]   UBT through Build.bat
  python   --script FILE                           run an editor Python script headless (-RenderOffScreen -muteaudio)
  test     [--filter F] [--mode automation|functional|boot]   Automation tests through ue-headless-tests/scripts/run_tests.py
  package  --out DIR [--config Development|Shipping]  RunUAT BuildCookRun Win64 (build, cook, stage, pak, iostore, archive)
  launch   --archive DIR [--seconds N] [--map M] [--selftest]   start the packaged game headless and require a LoadMap line
           (--selftest: AAA skeleton -CcgsSelfTest, also requires "CCGS_SELFTEST PASS")
  shot     [--map /Game/Maps/X] [--copy-to PNG]    open the map in -game mode off screen, HighResShot, copy the PNG
  mcp      [--port N] [--write FILE]               .mcp.json entry for the UE 5.8 Model Context Protocol server (5.8.4 only)
  chain    [--steps kit,build,test,shot,package]  same commands as a release week; stop at first non-zero
  fx-import --manifest FILE [--uproject P]         copy VFX/SFX candidates of the effects asset manifest into a GAME project
           with provenance records (tools/fx_import.py; never into the kit, never moves the source files)

Common: --engine 5.7|5.8 (default: project.yaml engine.version, else the .uproject EngineAssociation),
--uproject PATH (default: engine.project_5_7 / engine.project_5_8 in project.local.yaml), --ue-root DIR
(default: UE_ROOT_5_7 / UE_ROOT_5_8 / UE_ROOT, then engine.path_5_x in project.local.yaml; never stored in the repo),
--dry-run (print the command, run nothing), --json (one JSON object on stdout).

Rules: never -nullrhi (the 5.7.4 editor asserts "Null assigned to TNotNull" under it, and nothing renders); editor processes always get -RenderOffScreen
-muteaudio -unattended -nosplash -nop4. Logs: <project>/Saved/CCGS/<engine>-<command>-<stamp>/.
Single UBT: build and package hold the machine-wide UBT guard (tools/ue_ubt_guard.py, lock file ccgs_ubt.lock in
CCGS_UBT_LOCK_DIR / CCGS_SCRATCH_ROOT); python, test and shot first write Intermediate/TargetInfo.json with
UnrealBuildTool -Mode=QueryTargets under the guard, so the editor does not query targets at startup behind another UBT.
Timeouts: CCGS_UE_TIMEOUT (default 7200 s), CCGS_UE_SETUP_TIMEOUT for editor Python steps (2700 s), CCGS_UBT_QUERY_TIMEOUT
(900 s), CCGS_UBT_WAIT for the guard (3600 s); on timeout the process tree we started is ended and the exit is 1 (TIMEOUT).
Exit: 0 PASS | 1 FAIL | 2 usage | 3 ENV_BLOCKED / NOT READY (engine, project or SDK missing, RulesError in engine plugins).
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ue_cmd_common as common  # noqa: E402
import ue_ubt_guard as ubt_guard  # noqa: E402

PINS = {"5.7": "5.7.4", "5.8": "5.8.4"}
# Target.cs settings per pin (checked in the installed UnrealBuildTool: BuildSettingsVersion.V7 and
# EngineIncludeOrderVersion.Unreal5_8 do not exist in 5.7.4 -> CS0117; 5.7 templates emit V6 / Unreal5_7).
TARGET_SETTINGS = {"5.7": ("V6", "Unreal5_7"), "5.8": ("V7", "Unreal5_8")}
EDITOR_FLAGS = ["-unattended", "-nosplash", "-RenderOffScreen", "-muteaudio", "-nop4", "-stdout", "-FullStdOutLogOutput"]
FORBIDDEN = re.compile(r"^-nullrhi$", re.I)
TIMEOUT = int(os.environ.get("CCGS_UE_TIMEOUT") or 7200)
# editor Python steps (content setup) normally take minutes; a hang behind UnrealBuildTool must end, not wait forever
SETUP_TIMEOUT = int(os.environ.get("CCGS_UE_SETUP_TIMEOUT") or 2700)
# UnrealBuildTool -Mode=QueryTargets run before an editor start (see prewarm_targets)
QUERY_TIMEOUT = int(os.environ.get("CCGS_UBT_QUERY_TIMEOUT") or 900)
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{1,30}$")


class Stop(Exception):
    def __init__(self, code, verdict, message, **data):
        super().__init__(message)
        self.code, self.verdict, self.message, self.data = code, verdict, message, data


# ---------------------------------------------------------------- resolution
def local_value(key):
    """engine.<key> from project.local.yaml (gitignored); literal scalars only."""
    p = ROOT / "project.local.yaml"
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError:
        return None
    blk = re.search(r"(?m)^engine:[ \t]*(?:#.*)?$\n((?:^(?:[ \t]+.*|[ \t]*)$\n?)*)", text)
    if not blk:
        return None
    m = re.search(r"(?m)^  %s:[ ]*(?:'([^']*)'|\"([^\"]*)\"|([^#\s][^#]*?))[ ]*(?:#.*)?$" % re.escape(key), blk.group(1))
    if not m:
        return None
    return next(g for g in m.groups() if g is not None).strip() or None


def resolve_root(a, version):
    if a.ue_root:
        root = Path(a.ue_root)
    else:
        env = os.environ.get("UE_ROOT_" + version.replace(".", "_"))
        root = Path(env) if env else None
        if root is None and os.environ.get("UE_ROOT"):
            root = Path(os.environ["UE_ROOT"])
        if root is None:
            v = local_value("path_" + version.replace(".", "_")) or local_value("path")
            root = Path(v) if v else None
    if root is None:
        raise Stop(3, "ENV_BLOCKED", "no engine root for %s: set UE_ROOT_%s or engine.path_%s in project.local.yaml"
                   % (version, version.replace(".", "_"), version.replace(".", "_")))
    if a.dry_run:
        return root
    build = common.engine_build_version(root)
    if build is None:
        raise Stop(3, "ENV_BLOCKED", "no Engine/Build/Build.version under %s" % root)
    if build != PINS[version]:
        raise Stop(3, "ENV_BLOCKED", "engine at %s is %s, pin for %s is %s" % (root, build, version, PINS[version]))
    return root


def resolve_uproject(a, version):
    p = a.uproject or local_value("project_" + version.replace(".", "_"))
    if not p:
        raise Stop(2, "USAGE", "no project: pass --uproject or set engine.project_%s in project.local.yaml"
                   % version.replace(".", "_"))
    p = Path(p)
    if not a.dry_run and not p.is_file():
        raise Stop(3, "NOT_READY", "uproject not found: %s" % p)
    return p


def out_dir(uproject, version, cmd):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    d = Path(uproject).parent / "Saved" / "CCGS" / ("%s-%s-%s" % (PINS[version], cmd, stamp))
    return d


def bat(root, name):
    return str(Path(root) / "Engine" / "Build" / "BatchFiles" / name)


def editor_cmd(root):
    return str(Path(root) / "Engine" / "Binaries" / "Win64" / "UnrealEditor-Cmd.exe")


# ---------------------------------------------------------------- running
def kill_tree(proc):
    """End a process we started and all its children (editor -> UnrealBuildTool, Build.bat -> dotnet/cl)."""
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    else:
        proc.kill()
    try:
        proc.wait(60)
    except subprocess.TimeoutExpired:
        pass


def guarded(a, purpose):
    """Machine-wide single-UBT guard (tools/ue_ubt_guard.py); nothing to hold in a dry run."""
    if getattr(a, "dry_run", False):
        import contextlib
        return contextlib.nullcontext()
    return ubt_guard.UbtGuard(purpose)


def run(a, argv, log, cwd=None, timeout=None):
    for x in argv:
        if FORBIDDEN.match(str(x)):
            raise Stop(1, "FAIL", "refused: -nullrhi is never passed by this runner")
    if a.dry_run:
        return 0, ""
    log.parent.mkdir(parents=True, exist_ok=True)
    timeout = timeout or TIMEOUT
    try:
        with open(log, "w", encoding="utf-8", errors="replace") as fh:
            p = subprocess.Popen(argv, stdout=fh, stderr=subprocess.STDOUT, cwd=cwd, stdin=subprocess.DEVNULL)
            try:
                rc = p.wait(timeout)
            except subprocess.TimeoutExpired:
                kill_tree(p)
                msg = "CCGS_TIMEOUT %s did not finish within %ss; process tree ended (exit non-zero)" % (Path(argv[0]).name, timeout)
                fh.write("\n" + msg + "\n")
                print(msg, file=sys.stderr, flush=True)
                raise Stop(1, "TIMEOUT", msg, log=str(log), command=argv)
    except OSError as e:
        raise Stop(3, "ENV_BLOCKED", "could not start %s: %s" % (argv[0], e), log=str(log))
    return rc, log.read_text(encoding="utf-8", errors="replace")


def prewarm_targets(a, root, up, od):
    """Write <project>/Intermediate/TargetInfo.json ourselves, under the UBT guard and with a timeout, before an editor
    start. The editor otherwise runs `UnrealBuildTool -Mode=QueryTargets` at startup when that file is missing or older
    than the Target.cs files (FDesktopPlatformBase::GetTargetsForProject, DesktopPlatformBase.cpp, 5.7.4 and 5.8.4; no
    editor switch skips it), and that query is what hung behind a second UBT. Same arguments as the engine uses."""
    ubt = Path(root) / "Engine" / "Binaries" / "DotNET" / "UnrealBuildTool" / "UnrealBuildTool.exe"
    info = Path(up).parent / "Intermediate" / "TargetInfo.json"
    argv = [str(ubt), "-Mode=QueryTargets", "-Project=%s" % up, "-Output=%s" % info, "-IncludeAllTargets",
            "-DontIncludeParentAssembly", "-WaitMutex"]
    if a.dry_run or not (Path(up).parent / "Source").is_dir() or not ubt.is_file():
        return {"command": argv, "ran": False}
    try:
        with guarded(a, "QueryTargets %s" % Path(up).stem):
            rc, _ = run(a, argv, od / "query_targets.log", timeout=QUERY_TIMEOUT)
    except ubt_guard.GuardTimeout as e:
        raise Stop(1, "TIMEOUT", str(e), command=argv)
    return {"command": argv, "ran": True, "exit": rc, "target_info": str(info) if info.is_file() else None}


RULES_DUP = re.compile(r"error CS0101: The namespace '<global namespace>' already contains a definition for '(\w+)'")


def ubt_diagnosis(text):
    """Classify a failed UBT run: engine-side RulesError (duplicate ModuleRules in installed plugins),
    missing Windows SDK, or a normal compile error."""
    if "Result: Failed (RulesError)" in text or "RulesError" in text:
        dups = sorted(set(RULES_DUP.findall(text)))
        return "FAIL", 1, ("UBT RulesError: duplicate ModuleRules classes in installed engine plugins %s; "
                           "move the duplicate plugin folder out of Engine/Plugins (not a project code error)" % dups)
    if re.search(r"Windows SDK .*(not found|could not be found)|Unable to find .*Windows SDK|rc\.exe.*not found", text, re.I):
        return "ENV_BLOCKED", 3, "Windows SDK missing or incomplete (see log)"
    return "FAIL", 1, "UBT failed (see log)"


# ---------------------------------------------------------------- commands
LEVEL_SCRIPT = """# Generated by tools/ue_run.py new: Blueprint from the C++ actor + start map /Game/Maps/L_Start, headless.
# Run: python tools/ue_run.py python --script Scripts/ccgs_make_start_level.py
# Result: <project>/Saved/CCGS/start_level_result.json and the log line CCGS_START_LEVEL {...}
import json, os
import unreal

MAP = "/Game/Maps/L_Start"
BP = "/Game/Blueprints/BP_%(name)sScoreActor"
res = {"blueprint": None, "compiled": False, "map": None, "actor": None, "errors": []}
try:
    eal = unreal.EditorAssetLibrary
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if eal.does_asset_exist(BP):
        bp = eal.load_asset(BP)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.%(name)sScoreActor)
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "BP_%(name)sScoreActor", "/Game/Blueprints", unreal.Blueprint, f)
    res["blueprint"] = bp.get_path_name() if bp else None
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    res["compiled"] = True
    eal.save_asset(BP, only_if_is_dirty=False)
    if eal.does_asset_exist(MAP):
        les.load_level(MAP)
    else:
        les.new_level(MAP)
        floor = eas.spawn_actor_from_object(eal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, 0))
        floor.set_actor_scale3d(unreal.Vector(20, 20, 1))
        eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-300, 0, 120))
        eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500))
        a = eas.spawn_actor_from_class(unreal.BlueprintEditorLibrary.generated_class(bp), unreal.Vector(300, 0, 50))
        res["actor"] = a.get_class().get_name() if a else None
    res["map"] = MAP if les.save_current_level() else "SAVE_FAILED"
except Exception as e:  # report, never hide
    res["errors"].append(repr(e))
out = os.path.join(unreal.Paths.project_saved_dir(), "CCGS", "start_level_result.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=2)
unreal.log("CCGS_START_LEVEL " + json.dumps(res))
if res["errors"] or res["map"] != MAP or not res["compiled"]:
    unreal.log_error("CCGS_START_LEVEL failed: %%s" %% json.dumps(res))
unreal.SystemLibrary.quit_editor()
"""


def cmd_new(a):
    version = a.engine or common.engine_version(ROOT / "project.yaml")
    if version not in PINS:
        raise Stop(2, "USAGE", "pass --engine 5.7|5.8")
    if not NAME_RE.match(a.name or ""):
        raise Stop(2, "USAGE", "--name must be a C++ identifier (letters, digits, _; 2-31 chars)")
    d = Path(a.dir)
    try:
        if Path(d).resolve().is_relative_to(ROOT.resolve()):
            raise Stop(2, "USAGE", "the game project must live outside the CCGS kit folder")
    except (OSError, ValueError):
        pass
    if d.exists() and any(d.iterdir()):
        raise Stop(1, "FAIL", "refused: %s is not empty (nothing is overwritten)" % d)
    n = a.name
    bs, io = TARGET_SETTINGS[version]
    if getattr(a, "template", "basic") == "aaa":
        return new_aaa(a, version, d, n, bs, io)
    api = n.upper() + "_API"
    files = {
        n + ".uproject": json.dumps({
            "FileVersion": 3, "EngineAssociation": version, "Category": "", "Description": "",
            "Modules": [{"Name": n, "Type": "Runtime", "LoadingPhase": "Default"}],
            "Plugins": [{"Name": "PythonScriptPlugin", "Enabled": True},
                        {"Name": "EditorScriptingUtilities", "Enabled": True}]}, indent=1) + "\n",
        "Config/DefaultEngine.ini": "[/Script/EngineSettings.GameMapsSettings]\nGameDefaultMap=/Game/Maps/L_Start.L_Start\n"
                                    "EditorStartupMap=/Game/Maps/L_Start.L_Start\n",
        "Config/DefaultGame.ini": "[/Script/EngineSettings.GeneralProjectSettings]\nProjectName=%s\n\n"
                                  "[/Script/UnrealEd.ProjectPackagingSettings]\n+MapsToCook=(FilePath=\"/Game/Maps/L_Start\")\n" % n,
        "Source/%s/%s.Build.cs" % (n, n): (
            "using UnrealBuildTool;\n\npublic class %s : ModuleRules\n{\n\tpublic %s(ReadOnlyTargetRules Target) : base(Target)\n"
            "\t{\n\t\tPCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;\n"
            "\t\tPublicDependencyModuleNames.AddRange(new string[] { \"Core\", \"CoreUObject\", \"Engine\" });\n\t}\n}\n" % (n, n)),
        "Source/%s/%s.cpp" % (n, n): '#include "Modules/ModuleManager.h"\n\nIMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, %s, "%s");\n' % (n, n),
        "Source/%s/Public/%sScoreActor.h" % (n, n): (
            "#pragma once\n\n#include \"CoreMinimal.h\"\n#include \"GameFramework/Actor.h\"\n#include \"%sScoreActor.generated.h\"\n\n"
            "UCLASS(Blueprintable)\nclass %s A%sScoreActor : public AActor\n{\n\tGENERATED_BODY()\npublic:\n\tA%sScoreActor();\n\n"
            "\tUPROPERTY(EditAnywhere, BlueprintReadWrite, Category = \"Score\")\n\tint32 Points = 10;\n\n"
            "\tUFUNCTION(BlueprintCallable, Category = \"Score\")\n\tint32 AddTo(int32 Current) const { return Current + Points; }\n};\n"
            % (n, api, n, n)),
        "Source/%s/Private/%sScoreActor.cpp" % (n, n): (
            "#include \"%sScoreActor.h\"\n\nA%sScoreActor::A%sScoreActor()\n{\n\tPrimaryActorTick.bCanEverTick = false;\n"
            "\tRootComponent = CreateDefaultSubobject<USceneComponent>(TEXT(\"Root\"));\n}\n" % (n, n, n)),
        "Source/%s/Private/Tests/%sScoreTest.cpp" % (n, n): (
            "#include \"Misc/AutomationTest.h\"\n#include \"%sScoreActor.h\"\n\n#if WITH_DEV_AUTOMATION_TESTS\n\n"
            "IMPLEMENT_SIMPLE_AUTOMATION_TEST(F%sScoreTest, \"%s.Score.AddTo\",\n"
            "\tEAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)\n\n"
            "bool F%sScoreTest::RunTest(const FString& Parameters)\n{\n\tconst A%sScoreActor* Defaults = GetDefault<A%sScoreActor>();\n"
            "\tTestEqual(TEXT(\"AddTo adds Points\"), Defaults->AddTo(5), 15);\n\treturn true;\n}\n\n#endif\n"
            % (n, n, n, n, n, n)),
    }
    files["Scripts/ccgs_make_start_level.py"] = LEVEL_SCRIPT % {"name": n}
    for tname, ttype in ((n, "Game"), (n + "Editor", "Editor")):
        files["Source/%s.Target.cs" % tname] = (
            "using UnrealBuildTool;\nusing System.Collections.Generic;\n\npublic class %sTarget : TargetRules\n{\n"
            "\tpublic %sTarget(TargetInfo Target) : base(Target)\n\t{\n\t\tType = TargetType.%s;\n"
            "\t\tDefaultBuildSettings = BuildSettingsVersion.%s;\n\t\tIncludeOrderVersion = EngineIncludeOrderVersion.%s;\n"
            "\t\tExtraModuleNames.Add(\"%s\");\n\t}\n}\n" % (tname, tname, ttype, bs, io, n))
    if not a.dry_run:
        for rel, txt in files.items():
            f = d / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            with open(f, "w", encoding="utf-8", newline="\r\n") as fh:
                fh.write(txt)
    up = d / (n + ".uproject")
    msg = ("project %s created for UE %s (Target.cs %s / %s); next: python tools/ue_run.py build, "
           "then python tools/ue_run.py python --script %s" % (n, PINS[version], bs, io, d / "Scripts/ccgs_make_start_level.py"))
    return 0, "PASS", msg, {
        "uproject": str(up), "files": sorted(files), "engine": version,
        "local_yaml_hint": "engine:\n  project_%s: '%s'" % (version.replace(".", "_"), str(up).replace("\\", "/"))}


def new_aaa(a, version, d, n, bs, io):
    import ue_aaa_template as aaa
    ue_root = None
    try:
        ue_root = str(resolve_root(argparse.Namespace(ue_root=a.ue_root, dry_run=a.dry_run), version))
    except Stop:
        pass  # the project still works; _silnik_engine.bat falls back to UE_ROOT / the registry
    if a.fx_table and not Path(a.fx_table).is_file():
        raise Stop(2, "USAGE", "--fx-table not found: %s" % a.fx_table)
    try:
        preset = getattr(a, "preset", None)
        genre, mods, others = aaa.resolve_full(getattr(a, "genre", None), getattr(a, "mod", None), preset)
    except ValueError as e:
        raise Stop(2, "USAGE", str(e))
    try:
        files, stats, notes = aaa.render(n, version, d, bs, io, ue_root=ue_root, fx_table=a.fx_table, write=not a.dry_run,
                                         genre=genre, mods=mods, preset=preset, others=others)
    except FileNotFoundError as e:
        raise Stop(2, "USAGE", str(e))
    up = d / (n + ".uproject")
    msg = ("AAA skeleton %s created for UE %s (%d genre plugins, %d modifier plugins, default %s%s%s; effects: %d events x %d "
           "surfaces, %d slots, %d hybrid sets); next: build, then python tools/ue_run.py python --uproject %s --script "
           "Scripts/ccgs_aaa_setup.py"
           % (n, PINS[version], len(aaa.GENRES), len(aaa.MODIFIERS), genre, (" + " + ", ".join(others)) if others else "",
              (" + " + ", ".join(mods)) if mods else "", stats["events"], stats["surfaces"], stats["slots"], stats.get("hybrid_combinations", 0), up))
    return 0, "PASS", msg, {"uproject": str(up), "files": files, "engine": version, "matrix": stats, "notes": notes,
                            "genres": aaa.GENRES, "modifiers": aaa.MODIFIERS, "active_modifiers": mods,
                            "other_genres": others, "preset": preset,
                            "catalog_ids": aaa.load_catalog_ids(ROOT)}


def cmd_genres(a):
    """Catalogue vs plugins of the AAA skeleton; --scaffold-into DIR writes the generated plugins for review."""
    import ue_aaa_template as aaa
    cat = aaa.use_catalog(ROOT)
    rows = aaa.catalogue_report()
    spec = aaa.load_effects()
    for r in rows:
        r["in_effects_spec"] = r["id"] in spec["genre_order"] if r["kind"] == "genre" else None
    missing = [r["id"] for r in rows if r["criteria"] == 0]
    data = {"genres": aaa.GENRES, "modifiers": aaa.MODIFIERS, "presets": aaa.PRESETS, "rows": rows,
            "problems": cat["problems"], "missing_criteria": missing}
    if a.scaffold_into:
        out = Path(a.scaffold_into)
        try:
            out.resolve().relative_to(ROOT.resolve())
            in_kit = True
        except ValueError:
            in_kit = False
        if in_kit:
            raise Stop(2, "USAGE", "--scaffold-into must be outside the CCGS kit (review folder or a game project)")
        written = []
        for rel, txt in aaa.scaffold_files().items():
            f = out / rel
            if f.exists():
                continue  # never overwrite
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(txt, encoding="utf-8")
            written.append(rel)
        data["written"] = written
    lines = ["%-20s %-9s %-26s %-12s criteria=%-3d effects=%s" % (r["id"], r["kind"], r["plugin"], r["source"], r["criteria"],
             "-" if r["in_effects_spec"] is None else ("yes" if r["in_effects_spec"] else "NO")) for r in rows]
    msg = "%d genres, %d modifiers, %d presets; %s\n%s" % (len(aaa.GENRES), len(aaa.MODIFIERS), len(aaa.PRESETS),
          ("entries without acceptance criteria: " + ", ".join(missing)) if missing else "every entry has acceptance criteria",
          "\n".join(lines))
    return (1 if missing else 0), ("FAIL" if missing else "PASS"), msg, data


def prep(a):
    """Resolve (version, engine root, uproject). Version: --engine, then the --uproject association, then project.yaml.

    An explicit .uproject wins over the kit's project.yaml: a 5.8 test project must build on 5.8 even when the kit pin is 5.7."""
    version = a.engine
    if version is None and getattr(a, "uproject", None) and Path(a.uproject).is_file():
        assoc = common.engine_association(a.uproject)
        version = assoc if assoc in PINS else None
    if version is None:
        version = common.engine_version(ROOT / "project.yaml")
    if version is None:
        raise Stop(2, "USAGE", "engine version unknown: pass --engine 5.7|5.8 or set engine.version in project.yaml")
    up = resolve_uproject(a, version)
    root = resolve_root(a, version)
    if not a.dry_run:
        assoc = common.engine_association(up)
        if assoc and assoc != version:
            raise Stop(3, "NOT_READY", ".uproject EngineAssociation %s does not match engine %s" % (assoc, version))
    return version, root, up


def cmd_build(a):
    version, root, up = prep(a)
    target = Path(up).stem + ("Editor" if a.target == "editor" else "")
    od = out_dir(up, version, "build")
    argv = [bat(root, "Build.bat"), target, "Win64", a.config, "-Project=%s" % up, "-WaitMutex"]
    genre_sync = Path(up).parent / "Scripts" / "ccgs_genre.py"
    if a.dry_run:
        return 0, "DRY_RUN", "command prepared", {"command": argv, "genre_sync": str(genre_sync) if genre_sync.is_file() else None}
    if genre_sync.is_file():  # AAA skeleton: Genre* plugin states follow DefaultGenre (one config value)
        g = subprocess.run([sys.executable, str(genre_sync), "sync"], capture_output=True, text=True)
        if g.returncode != 0:
            return 1, "FAIL", "genre sync failed: %s" % (g.stdout + g.stderr).strip()[-800:], {"genre_sync": str(genre_sync)}
    try:
        with guarded(a, "build %s" % target):
            rc, text = run(a, argv, od / "ubt.log")
    except ubt_guard.GuardTimeout as e:
        return 1, "TIMEOUT", str(e), {"command": argv}
    if rc == 0 and "Result: Succeeded" in text:
        return 0, "PASS", "UBT %s succeeded on %s" % (target, PINS[version]), {"command": argv, "log": str(od / "ubt.log")}
    verdict, code, msg = ubt_diagnosis(text)
    return code, verdict, msg, {"command": argv, "log": str(od / "ubt.log"), "exit": rc}


def cmd_python(a):
    version, root, up = prep(a)
    script = Path(a.script)
    if not script.is_absolute() and not script.is_file() and (Path(up).parent / script).is_file():
        script = Path(up).parent / script  # project-relative, e.g. Scripts/ccgs_make_start_level.py from `new`
    if not a.dry_run and not script.is_file():
        raise Stop(2, "USAGE", "script not found: %s" % script)
    if not a.dry_run:
        import ue_api_truth as truth
        pin = truth.check_pin(script)
        if not pin.get("ok"):
            raise Stop(3, "ENV_BLOCKED", truth.pin_owner_hint(pin), pin=pin)
    od = out_dir(up, version, "python")
    log = od / "editor.log"
    argv = [editor_cmd(root), str(up), "-ExecutePythonScript=%s" % script.resolve()] + EDITOR_FLAGS + ["-abslog=%s" % log]
    if a.dry_run:
        return 0, "DRY_RUN", "command prepared", {"command": argv, "timeout_s": SETUP_TIMEOUT,
                                                   "prewarm": prewarm_targets(a, root, up, od)["command"]}
    pre = prewarm_targets(a, root, up, od)
    try:
        rc, _ = run(a, argv, od / "stdout.log", timeout=SETUP_TIMEOUT)
    except Stop as s:
        if s.verdict == "TIMEOUT":
            tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-40:] if log.is_file() else []
            behind = [l for l in tail if "UnrealBuildTool" in l or "QueryTargets" in l]
            s.message += ("; the editor was waiting for UnrealBuildTool (%s) - another UBT run held it" % behind[-1].strip()[:200]
                          if behind else "; last editor log line: %s" % (tail[-1].strip()[:200] if tail else "none"))
            s.data.update({"log": str(log), "prewarm": pre, "ubt_processes": ubt_guard.ubt_processes()})
        raise
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    errs = [l for l in text.splitlines() if "LogPython: Error" in l or "appError called" in l][:10]
    ok = rc == 0 and not errs
    return (0 if ok else 1), ("PASS" if ok else "FAIL"), ("editor Python finished" if ok else "editor Python reported errors"), {
        "command": argv, "log": str(log), "exit": rc, "errors": errs}


def cmd_test(a):
    version, root, up = prep(a)
    script = ROOT / ".claude" / "skills" / "ue-headless-tests" / "scripts" / "run_tests.py"
    argv = [sys.executable, str(script), "--engine", version, "--mode", a.mode, "--uproject", str(up), "--no-build"]
    if a.filter:
        argv += ["--filter", a.filter]
    if a.dry_run:
        return 0, "DRY_RUN", "command prepared", {"command": argv}
    env = dict(os.environ)
    env["UE_ROOT_" + version.replace(".", "_")] = str(root)
    prewarm_targets(a, root, up, out_dir(up, version, "test"))
    p = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=TIMEOUT)
    try:
        res = json.loads(p.stdout)
    except ValueError:
        res = {"raw": p.stdout[-2000:], "stderr": p.stderr[-2000:]}
    verdict = res[0].get("verdict") if isinstance(res, list) and res else "FAIL"
    code = 0 if verdict == "PASS" else (3 if verdict == "ENV_BLOCKED" else 1)
    return code, verdict, "run_tests.py %s" % verdict, {"command": argv, "result": res}


def cmd_package(a):
    version, root, up = prep(a)
    out = Path(a.out)
    od = out_dir(up, version, "package")
    gate = Path(up).parent / "Scripts" / "ccgs_licence_check.py"
    if gate.is_file() and not a.dry_run:
        g = subprocess.run([sys.executable, str(gate), "--config", a.config, "--project", str(Path(up).parent)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if g.returncode != 0:
            return 1, "FAIL", "licence gate refused %s: %s" % (a.config, g.stdout.strip()[-1500:]), {"gate": str(gate)}
    argv = [bat(root, "RunUAT.bat"), "BuildCookRun", "-project=%s" % up, "-platform=Win64",
            "-clientconfig=%s" % a.config, "-build", "-cook", "-stage", "-pak", "-iostore", "-archive",
            "-archivedirectory=%s" % out, "-utf8output", "-unattended", "-nop4"]
    if a.dry_run:
        return 0, "DRY_RUN", "command prepared", {"command": argv}
    try:  # BuildCookRun builds with UBT and cooks with an editor process: hold the UBT guard for the whole run
        with guarded(a, "package %s" % Path(up).stem):
            rc, text = run(a, argv, od / "uat.log")
    except ubt_guard.GuardTimeout as e:
        return 1, "TIMEOUT", str(e), {"command": argv}
    if rc == 0 and "BUILD SUCCESSFUL" in text:
        exes = [str(p) for p in out.rglob("*.exe")] if out.is_dir() else []
        return 0, "PASS", "BuildCookRun succeeded on %s" % PINS[version], {"command": argv, "log": str(od / "uat.log"), "executables": exes}
    if "RulesError" in text:
        verdict, code, msg = ubt_diagnosis(text)
        return code, verdict, msg, {"command": argv, "log": str(od / "uat.log"), "exit": rc}
    return 1, "FAIL", "BuildCookRun failed (exit %s)" % rc, {"command": argv, "log": str(od / "uat.log"), "exit": rc}


def find_game_exe(archive):
    cands = [p for p in Path(archive).rglob("*.exe")
             if p.parent.name == "Win64" and p.parent.parent.name == "Binaries" and "CrashReport" not in p.name]
    return cands[0] if cands else None


def cmd_launch(a):
    """Start the packaged game off screen with a timeout; PASS needs 'LoadMap' completion and no 'Error:' lines."""
    exe = find_game_exe(a.archive) if not a.dry_run else Path(a.archive) / "<Game>/Binaries/Win64/<Game>.exe"
    if exe is None:
        raise Stop(3, "NOT_READY", "no packaged <Game>/Binaries/Win64/*.exe under %s" % a.archive)
    log = Path(a.archive) / ("CCGS-launch%s.log" % (("-" + re.sub(r"[^A-Za-z0-9_]", "_", a.map.split("/")[-1])) if a.map else ""))
    argv = [str(exe)] + ([a.map] if a.map else []) + ["-log", "-RenderOffScreen", "-muteaudio", "-unattended", "-nosplash"] + (
        ["-CcgsSelfTest"] if a.selftest else ["-ExecCmds=quit"]) + ["-abslog=%s" % log]
    if a.dry_run:
        return 0, "DRY_RUN", "command prepared", {"command": argv, "timeout_s": a.seconds}
    try:
        p = subprocess.run(argv, timeout=a.seconds, capture_output=True, stdin=subprocess.DEVNULL)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        rc = "timeout"
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    lines = text.splitlines()
    maps = [l.strip() for l in lines if "LoadMap complete" in l or "Load map complete" in l][:3]
    errors = [l.strip() for l in lines if "Error:" in l][:10]
    selftest = [l.strip() for l in lines if "CCGS_SELFTEST" in l][:5]
    fx = sum(1 for l in lines if "CCGS_FX event=" in l)
    st_ok = (not a.selftest) or any("CCGS_SELFTEST PASS" in l for l in selftest)
    ok = bool(maps) and not errors and rc == 0 and st_ok
    why = ("packaged game loaded a map, no Error: lines" + (", self-test PASS (%d FX events)" % fx if a.selftest else "")) if ok else (
        "no 'LoadMap complete' line" if not maps else ("%d Error: line(s)" % len(errors) if errors else (
            "no CCGS_SELFTEST PASS line" if not st_ok else "exit %s" % rc)))
    return (0 if ok else 1), ("PASS" if ok else "FAIL"), why, {
        "command": argv, "log": str(log), "exit": rc, "maps": maps, "errors": errors, "timeout_s": a.seconds,
        "selftest": selftest, "fx_events": fx}


def cmd_shot(a):
    """Launch the map in -game mode off screen, take HighResShot, copy the PNG, stop the process."""
    version, root, up = prep(a)
    shots = Path(up).parent / "Saved" / "Screenshots"
    log = out_dir(up, version, "shot") / "game.log"
    res = "%dx%d" % (a.width, a.height)
    argv = [str(Path(root) / "Engine/Binaries/Win64/UnrealEditor.exe"), str(up)] + ([a.map] if a.map else []) + [
        "-game", "-RenderOffScreen", "-muteaudio", "-unattended", "-nosplash", "-nop4", "-windowed",
        "-ResX=%d" % a.width, "-ResY=%d" % a.height, "-ExecCmds=HighResShot %s" % res, "-abslog=%s" % log]
    if a.dry_run:
        return 0, "DRY_RUN", "command prepared", {"command": argv}
    prewarm_targets(a, root, up, log.parent)
    before = {q: q.stat().st_mtime for q in shots.rglob("*.png")} if shots.is_dir() else {}
    log.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    found, deadline = None, time.time() + a.seconds
    while time.time() < deadline and proc.poll() is None:
        time.sleep(2)
        if shots.is_dir():
            new = [q for q in shots.rglob("*.png") if before.get(q) != q.stat().st_mtime]
            if new:
                time.sleep(2)  # let the writer finish the file
                found = max(new, key=lambda q: q.stat().st_mtime)
                break
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(30)
        except subprocess.TimeoutExpired:
            proc.kill()
    if found is None:
        return 1, "FAIL", "no screenshot written within %ss (see log)" % a.seconds, {"command": argv, "log": str(log)}
    data = {"command": argv, "log": str(log), "screenshot": str(found)}
    if a.copy_to:
        dst = Path(a.copy_to)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(found, dst)
        data["copied_to"] = str(dst)
    return 0, "PASS", "screenshot %s" % (data.get("copied_to") or found), data


def cmd_mcp(a):
    port = a.port or int(local_value("mcp_port_5_8") or 8000)
    if not (1024 <= port <= 65535):
        raise Stop(2, "USAGE", "--port must be 1024-65535")
    entry = {"type": "http", "url": "http://127.0.0.1:%d/mcp" % port}
    data = {"mcpServers": {"unreal-mcp": entry}}
    if a.write:
        f = Path(a.write)
        cur = {}
        if f.is_file():
            cur = json.loads(f.read_text(encoding="utf-8-sig") or "{}")
        cur.setdefault("mcpServers", {})["unreal-mcp"] = entry
        if not a.dry_run:
            f.write_text(json.dumps(cur, indent=2) + "\n", encoding="utf-8")
        data = cur
    return 0, "PASS", ("start the 5.8.4 editor with -ModelContextProtocolStartServer -ModelContextProtocolPort=%d "
                       "(plugins ModelContextProtocol + AllToolsets, Experimental, off by default; not on 5.7.4)" % port), {
        "mcp": data, "editor_flags": ["-ModelContextProtocolStartServer", "-ModelContextProtocolPort=%d" % port]}


def cmd_chain(a):
    raw = (getattr(a, "steps", None) or "").strip()
    if raw:
        names = [x.strip() for x in raw.split(",") if x.strip()]
    else:
        names = ["kit", "build", "test"]
        if getattr(a, "map", None):
            names.append("shot")
        if getattr(a, "out", None):
            names.append("package")
    results = []
    code, verdict, msg = 0, "PASS", "chain ok"
    for name in names:
        if name == "kit":
            if a.dry_run:
                sc, sv, sm = 0, "DRY_RUN", "unittest discover not run"
            else:
                r = subprocess.run(
                    [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tools"), "-p", "test_*.py", "-q"],
                    cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace",
                )
                sc, sv, sm = r.returncode, ("PASS" if r.returncode == 0 else "FAIL"), "kit unittest"
        elif name == "build":
            try:
                sc, sv, sm, _d = cmd_build(a)
            except Stop as s:
                sc, sv, sm = s.code, s.verdict, s.message
        elif name == "test":
            try:
                sc, sv, sm, _d = cmd_test(a)
            except Stop as s:
                sc, sv, sm = s.code, s.verdict, s.message
        elif name == "shot":
            try:
                sc, sv, sm, _d = cmd_shot(a)
            except Stop as s:
                sc, sv, sm = s.code, s.verdict, s.message
        elif name == "package":
            if not getattr(a, "out", None):
                sc, sv, sm = 2, "USAGE", "package needs --out"
            else:
                try:
                    sc, sv, sm, _d = cmd_package(a)
                except Stop as s:
                    sc, sv, sm = s.code, s.verdict, s.message
        else:
            return 2, "USAGE", "unknown chain step %s" % name, {"steps": results}
        results.append({"name": name, "code": sc, "verdict": sv, "message": sm})
        if sc != 0:
            code, verdict, msg = sc, sv, "%s: %s" % (name, sm)
            break
        if getattr(a, "baseline", False) and name == "shot":
            # compare only after shot; missing baseline is NOT ASSESSED and does not greenwash
            import shot_baseline as SB
            png = getattr(a, "copy_to", None)
            if png:
                cc = SB.main(["compare", "--file", png, "--root", str(ROOT), "--json"])
                if cc == 1:
                    code, verdict, msg = 1, "REGRESSION_DETECTED", "shot baseline mismatch"
                    results.append({"name": "baseline", "code": 1, "verdict": verdict, "message": msg})
                    break
    return code, verdict, msg, {"steps": results}


def cmd_fx_import(a):
    import fx_import
    up = a.uproject or local_value("project_" + (a.engine or "5.7").replace(".", "_"))
    if not up:
        raise Stop(2, "USAGE", "pass --uproject (the generated GAME project; never the CCGS kit)")
    roots = {}
    for v in sorted(PINS):  # <UE_ROOT_5_x> tokens of the manifest resolve from the engine roots this runner knows
        try:
            roots[v] = str(resolve_root(argparse.Namespace(ue_root=None, dry_run=False), v))
        except Stop:
            pass
    code, report = fx_import.run(a.inventory, up, kit_root=ROOT, dry_run=a.dry_run, engine=a.engine, roots=roots)
    verdict = {0: "PASS", 1: "FAIL", 2: "USAGE"}.get(code, "FAIL")
    return code, verdict, report.get("message", ""), report


# ---------------------------------------------------------------- cli
def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common_args(p, project=True):
        p.add_argument("--engine", choices=sorted(PINS))
        p.add_argument("--ue-root")
        if project:
            p.add_argument("--uproject")
        p.add_argument("--dry-run", action="store_true")
        p.add_argument("--json", action="store_true", default=argparse.SUPPRESS)

    p = sub.add_parser("new"); common_args(p, project=False)
    p.add_argument("--name", required=True); p.add_argument("--dir", required=True)
    p.add_argument("--template", choices=["basic", "aaa"], default="basic")
    p.add_argument("--fx-table", help="aaa: ignored (kept for compatibility); pairing comes from effects-events.yaml")
    p.add_argument("--genre", help="aaa: default genre id of the genre catalogue (python tools/ue_run.py genres lists them); "
                                   "its plugin starts Active, the others Registered")
    p.add_argument("--mod", action="append", help="aaa: modifier id to activate (open_world, multiplayer_online, coop, ...); repeatable")
    p.add_argument("--preset", help="aaa: preset id of the catalogue (genre + modifiers, e.g. an online shooter)")
    p = sub.add_parser("genres"); p.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    p.add_argument("--scaffold-into", help="write the generated genre/modifier plugins into this folder (outside the kit)")
    p = sub.add_parser("build"); common_args(p)
    p.add_argument("--target", choices=["editor", "game"], default="editor")
    p.add_argument("--config", choices=["Development", "DebugGame", "Shipping"], default="Development")
    p = sub.add_parser("python"); common_args(p); p.add_argument("--script", required=True)
    p = sub.add_parser("test"); common_args(p)
    p.add_argument("--filter"); p.add_argument("--mode", choices=["automation", "functional", "boot"], default="automation")
    p = sub.add_parser("package"); common_args(p)
    p.add_argument("--out", required=True); p.add_argument("--config", choices=["Development", "Shipping"], default="Development")
    p = sub.add_parser("launch"); common_args(p, project=False)
    p.add_argument("--archive", required=True); p.add_argument("--seconds", type=int, default=180)
    p.add_argument("--map", help="map to open, e.g. /GenreFps/Maps/L_GenreFps_Test (default: GameDefaultMap)")
    p.add_argument("--selftest", action="store_true", help="AAA skeleton: -CcgsSelfTest (fires every FX event, quits itself)")
    p = sub.add_parser("shot"); common_args(p)
    p.add_argument("--map", help="map to open, e.g. /Game/Maps/L_Start (default: GameDefaultMap)")
    p.add_argument("--width", type=int, default=1280); p.add_argument("--height", type=int, default=720)
    p.add_argument("--seconds", type=int, default=180)
    p.add_argument("--copy-to", help="e.g. production/qa/evidence/<story>/01-<what>.png (relative to the current folder, the kit root)")
    p = sub.add_parser("chain"); common_args(p)
    p.add_argument("--steps", help="comma list: kit,build,test,shot,package")
    p.add_argument("--map"); p.add_argument("--copy-to"); p.add_argument("--out")
    p.add_argument("--baseline", action="store_true")
    p.add_argument("--target", choices=["editor", "game"], default="editor")
    p.add_argument("--config", choices=["Development", "DebugGame", "Shipping"], default="Development")
    p.add_argument("--filter"); p.add_argument("--mode", choices=["automation", "functional", "boot"], default="automation")
    p.add_argument("--width", type=int, default=1280); p.add_argument("--height", type=int, default=720)
    p.add_argument("--seconds", type=int, default=180)
    p = sub.add_parser("mcp"); common_args(p, project=False)
    p.add_argument("--port", type=int); p.add_argument("--write")
    p = sub.add_parser("fx-import"); common_args(p)
    p.add_argument("--inventory", "--manifest", dest="inventory", required=True,
                   help="effects asset manifest (CSV of the genre catalog owner) or an inventory list (JSON/CSV) with licence tags")
    return ap


def main(argv=None):
    ap = parser()
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    fn = {"new": cmd_new, "build": cmd_build, "python": cmd_python, "test": cmd_test,
          "package": cmd_package, "launch": cmd_launch, "shot": cmd_shot, "mcp": cmd_mcp, "fx-import": cmd_fx_import,
          "genres": cmd_genres, "chain": cmd_chain}[a.cmd]
    try:
        code, verdict, msg, data = fn(a)
    except Stop as s:
        code, verdict, msg, data = s.code, s.verdict, s.message, s.data
    except ValueError as e:
        code, verdict, msg, data = 2, "USAGE", str(e), {}
    if getattr(a, "json", False):
        print(json.dumps({"ok": code == 0, "code": code, "verdict": verdict, "message": msg, "data": data}, indent=1, default=str))
    else:
        print("%s: %s" % (verdict, msg))
        if data.get("command"):
            print("command: " + " ".join('"%s"' % x if " " in str(x) else str(x) for x in data["command"]))
        if data.get("log"):
            print("log: %s" % data["log"])
    return code


if __name__ == "__main__":
    sys.exit(main())
