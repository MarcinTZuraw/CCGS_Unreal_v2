# Run and Observe

Shared procedure for any skill that closes a story which changes something a
player can see. Used by `/dev-story` (Phase 6) and `/story-done` (Phase 3).
**A parse check is not a run, and a story nobody looked at does not close.**
This file explains how to look.

`.claude/docs/coding-standards.md` is the authority for *what* evidence a story
needs. This file is the procedure for *producing* the visual half of it.

## The rule

Every story that changes something player-observable is **launched and observed
before it closes**, and the observation is a **retained screenshot** in
`production/qa/evidence/`. Compiling proves the code loads. Tests prove the
logic. Neither proves the text fits in the box.

The agent can see images: Claude Code's `Read` tool renders a PNG. The whole
problem is getting a picture out of the engine unattended, and every supported
engine has a native way.

## The procedure

1. **Launch windowed** at a fixed resolution — `1280x720` unless the project
   says otherwise — using `commands.run` from `project.yaml`. Never the
   headless / batch / null-RHI flag: those exist to *skip* rendering.
2. **Launch straight into the scene or map the story touched.** A feature that
   is only reachable through the main menu and three clicks is a feature the
   run will not reach. Stories should be written so their surface is reachable
   from a launch argument (a scene path, a map URL, a `--scene` flag).
3. **Wait, capture, quit.** Let the engine render real frames — 60 is a safe
   floor — capture one, and exit. Each engine's mechanism is below.
4. **Look.** `Read` the PNG. Compare what is on screen to the acceptance
   criteria. Clipped text, an overflowing panel, a missing element, the wrong
   colour — these are defects, and this is the only step that finds them.
5. **Retain.** Copy the image to
   `production/qa/evidence/[story-slug]/[NN]-[what-it-shows].png` and reference
   it from the evidence doc. A screenshot that was taken and discarded is an
   assertion, not evidence.
6. **Report** one `Run result:` line in the implementation summary — vocabulary
   below.

## Per engine

| `engine.name` | Launch | Capture | Output lands in | Never use | Scaffold needed |
|---|---|---|---|---|---|
| Godot 4 | `godot --path . --windowed --resolution 1280x720 <scene>.tscn` | `--write-movie <path>.png --quit-after <N>` | beside the given path, `<name>00000000.png` … | `--headless` | **none** |
| Unreal 5.7.4 / 5.8.4 | `python tools/ue_run.py shot --engine <pin> --map /Game/Maps/<Map>` (runs `UnrealEditor.exe <uproject> <map> -game -RenderOffScreen -muteaudio -ResX=1280 -ResY=720`) | `-ExecCmds="HighResShot 1280x720"`; the runner waits for the PNG, then stops the process | `<project>/Saved/Screenshots/<Platform>/HighresScreenshot*.png`; `--copy-to` copies it | `-nullrhi` | **none** (the map must be saved; `/setup-engine` 7.5 creates `L_Start`) |

### Godot 4 — zero scaffold

```
godot --path . --windowed --resolution 1280x720 --write-movie shots/shop.png --quit-after 60 res://scenes/shop.tscn
```

`--write-movie` is Movie Maker mode: with a `.png` target it writes a frame
sequence and `--quit-after` sets the frame count. Filenames carry **8**
zero-padded digits — `shop00000000.png` through `shop00000059.png` — so take the
last. `--fixed-fps` is applied automatically. The scene path is positional; any
`.tscn` can be launched directly, which is how step 2 is satisfied.

Capture-on-trigger alternative, for a state a scene launch cannot reach: an
autoload that on the wanted condition does
`await RenderingServer.frame_post_draw`, then
`get_viewport().get_texture().get_image().save_png(path)`, then
`get_tree().quit()`.

### Unreal Engine 5.7.4 / 5.8.4 — `tools/ue_run.py shot`

```
python tools/ue_run.py shot --engine 5.8 --map /Game/Maps/L_Start --copy-to production/qa/evidence/shop-panel/01-shop-open.png
```

The editor binary runs the map as a game (`-game`) and renders off screen
(`-RenderOffScreen` keeps the real renderer, unlike `-nullrhi`, which renders
nothing and crashes the 5.7.4 editor). `HighResShot` writes the PNG under the
game project's `Saved/Screenshots/`; the runner waits up to `--seconds` (180)
for a new file, copies it to `--copy-to` and stops the game. `--copy-to` is
relative to the current folder, the kit root, where `production/qa/evidence/`
lives (the `.uproject` folder is separate, see `/setup-engine` 7.5). No PNG within the time is `FAIL` with the log path —
`Run result: NOT VERIFIED`. A packaged build is checked with
`python tools/ue_run.py launch --archive <folder>` (it must reach `LoadMap`).

### OS capture fallback

On Windows, PowerShell with `System.Drawing` can `CopyFromScreen` into a bitmap
and save it. It needs a visible desktop and the game window on top, and it
captures whatever is there — it cannot be told "the shop panel". Use it when the
engine-native path is unavailable, and say so in the run result. Linux CI with
no display needs `xvfb-run` in front of the launch; `--headless` is not a
substitute.

## The `Run result:` line

Exactly one of three shapes, in the implementation summary:

- **`Run result: OBSERVED — <what was on screen, one line>`** with the retained
  path. *"Shop panel renders, all 6 slots inside the frame, prices legible at
  720p — `production/qa/evidence/shop-panel/01-shop-open.png`."*
- **`Run result: NOT VERIFIED — <reason>`**. Engine binary not found,
  `commands.run` unset, launch crashed, screenshot empty. This is a **blocker**
  at the default gate level for Visual/Feel and UI stories, not a note — a
  story nobody looked at does not close. Under an explicit
  `testing.strict.visual`/`.ui: false` it is recorded and the story may close
  with the gap in `## Completion Notes`.
- **`Run result: N/A — <reason>`**, only for a story with genuinely nothing
  observable — a pure data migration, a save-format change with no surface.
  Say why. "It's a Logic story" is not a reason: a damage formula has a number
  on screen somewhere.

The run is **not waived at `qa.level: minimal`**. Tests are waived there; the
look is not. It is the cheapest verification in the pipeline and the one
whose absence produces a well-tested game that looks wrong.

## What a still can and cannot show

**Can:** layout, clipping, overflow, presence, alignment, colour, legibility,
that the right screen appeared at all. This is where shipped visual defects
actually live.

**Cannot:** timing, responsiveness, weight, animation curves, audio sync — the
"feel" half of Visual/Feel. Godot's `--write-movie` gives a frame sequence; OS video
capture is the fallback. Feel stays a human check in `/team-qa`.
Say which half the screenshot covered.

## Reaching the state

A screenshot of the title screen verifies nothing about depth 2. Either launch
the scene/map directly (a Godot scene argument) or
give the bootstrap a debug argument that sets state (`--gold=500 --depth=2`).
Write stories so their surface is reachable one of those ways; a story that is
not is a story that will be marked `NOT VERIFIED` every time.

## Finding the engine

Godot does not install onto `PATH` on Windows. `engine.path` in
`project.yaml` is where the editor lives; resolve it before concluding "no
engine on this machine". Absence of a path is not absence of an engine.
Unreal: `python tools/ue_engine_path.py` resolves `UE_ROOT_5_7` / `UE_ROOT_5_8`
/ `UE_ROOT` or `engine.path_5_x` in `project.local.yaml`.

---

*Commands above were run on Windows with Godot 4.6.1 (gdUnit4 6.1.3).
`docs/engine-reference/godot/` is
the project's pinned authority; check it before trusting a version-qualified
claim here.*
