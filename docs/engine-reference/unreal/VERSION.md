# Unreal Engine — Version Reference

**Pinned for CCGS_Unreal_v2:** two fully supported engine lines, Unreal Engine **5.7.4** and Unreal Engine **5.8.4**
(owner decision 2026-11-16: "CCGS MUST FULLY SUPPORT BOTH ENGINES"; the second line is exactly 5.8.4).
A project uses one line at a time, chosen by `engine.version` in `project.yaml` (`"5.7"` or `"5.8"`).
Engine install paths are machine-specific and are not stored in the repo (`UE_ROOT`, `--ue-root`, or `engine.path` in `project.local.yaml`).

### Binding `engine.version` to an installed engine

`python tools/ue_engine_path.py [--uproject Game.uproject]` shows which install the pin selects (read-only, JSON).
Resolution order: `--ue-root`, `UE_ROOT`, `UE_ROOT_5_7` / `UE_ROOT_5_8` (for the selected version), then
`engine.path_5_7` / `engine.path_5_8` / `engine.path` in the gitignored `project.local.yaml`, then `project.yaml`.
Example `project.local.yaml` (paths are per machine, never committed):

```yaml
engine:
  path_5_7: '<UE 5.7.4 install root>'
  path_5_8: '<UE 5.8.4 install root>'
```

The tool and every `tools/ue_cmd_common.py` command (`ue_data_validation.py`, `ue_bp_compile_report.py`) read
`Engine/Build/Build.version` and refuse with exit 3 / NOT ASSESSED when the install is not the selected line, or when the
`.uproject` `EngineAssociation` is not `"5.7"` / `"5.8"` as chosen (a `{GUID}` source-build association is not checked).
`python tools/ue_api_anchor_check.py [--skill ue-cpp-state-trees]` checks the C++ names a skill uses against the selected engine tree.

| Field | Value |
|-------|-------|
| **Engine Version** | Unreal Engine 5.7 (hotfix 5.7.4) or 5.8 (hotfix 5.8.4) - one per project, set in `project.yaml` `engine.version` (`"5.7"` or `"5.8"`) |
| **Installed at pin time** | 2026-12-05: both pins CONSISTENT (Windows `UnrealEditor-Cmd.exe` present). `python tools/ue_engine_path.py` / `ue_desktop_hosts.py`. Paths stay in `project.local.yaml`, not this file. |
| **Release Date** | 5.7: November 2025 (5.7.4: 2026-03-10); 5.8: June 2026 (5.8.3: 2026-09-22; 5.8.4: 2026-10-20, per ENGINE-COMPATIBILITY.md) |
| **Project Pinned** | 2026-02-13 |
| **Last Docs Verified** | 2026-12-05 (installed trees + allowlist fingerprints); 5.8.4 Epic notes page still NOT ASSESSED (see ENGINE-COMPATIBILITY.md) |
| **LLM Knowledge Cutoff** | May 2025 |

## Knowledge Gap Warning

The LLM's training data likely covers Unreal Engine up to ~5.3. Versions 5.4, 5.5,
5.6, 5.7 and 5.8 introduced significant changes that the model does NOT know about.
Always cross-reference this directory before suggesting Unreal API calls.

## Installed-Version Gap Warning

The warning above is one-directional — it covers the **model** knowing less than
this pin. The reverse gap is real and `/setup-engine` §3 creates it deliberately
("pin the newer one and upgrade later"): this reference can sit **ahead of the
installed editor**, and an agent citing it correctly then emits APIs that do not
compile locally. **Check `Installed at pin time` above before trusting a
version-qualified claim** — `NOT DETERMINED` means the gap is unknown, not absent.

## Post-Cutoff Version Timeline

| Version | Release | Risk Level | Key Theme |
|---------|---------|------------|-----------|
| 5.4 | ~Mid 2025 | HIGH | Motion Design tools, animation improvements, PCG enhancements |
| 5.5 | ~Sep 2025 | HIGH | Megalights (millions of lights), animation authoring, MegaCity demo |
| 5.6 | ~Oct 2025 | MEDIUM | Performance optimizations, bug fixes |
| 5.7 | Nov 2025 | HIGH | PCG production-ready, Substrate production-ready, AI assistant |
| 5.8 | Jun 2026 | HIGH | MegaLights and Iris production-ready, Lumen Lite (Beta), Mesh Terrain (Exp.), VS 2026 / MSVC 14.50 recommended, removed 5.3-5.6 deprecations |

## Major Changes from UE 5.3 to UE 5.7

### Breaking changes and new features
- **Substrate Materials**: new production-ready modular material framework (replaces legacy materials)
- **PCG (Procedural Content Generation)**: production-ready in 5.7, major API changes
- **Megalights**: dynamic lighting at massive scale (millions of lights)
- **Animation authoring**: new rigging, blending and procedural animation tools
- **Enhanced Virtual Production**: MetaHuman integration, deeper VP workflows
- **AI Assistant**: in-editor AI guidance (experimental)

### Deprecated Systems
- **Legacy Material System**: Migrate to Substrate for new projects
- **Old PCG API**: Use new production-ready PCG API (5.7+)

## Supported engine lines (5.7.4 and 5.8.4)

The differences that matter for code, builds and content (toolchain, `Target.cs`, removed
deprecations, Enhanced Input, Lumen, MetaHuman, Python) are in
[ENGINE-COMPATIBILITY.md](ENGINE-COMPATIBILITY.md). The rest of this directory was written for
5.7; on a 5.8 project read that file first.

The 5.8 line is pinned at hotfix **5.8.4** by owner decision (2026-11-16). The 5.8 facts in
ENGINE-COMPATIBILITY.md were checked against the 5.8 release notes and the 5.8.3 hotfix; the 5.8.4
hotfix notes have not been reviewed in this repo yet (NOT ASSESSED until someone reads them).

## Kit rules for both lines (merged from the nested CCGS line, 2026-11-16)

- Knowledge skills (`ue-*` from awesome-gamedev-agent-skills v2.0.0) were written upstream against UE 5.8 (checked upstream 2026-11-11). On a 5.7.4 project, treat a 5.8-only claim in them as unverified and check ENGINE-COMPATIBILITY.md.
- If the local project `.uproject` `EngineAssociation` differs from `engine.version`, prefer the project's engine and flag API drift in a gap (`team.py gap add`).
- Do not invent Engine plugins outside the project allowlist. Per-engine plugin lists live in `project.yaml` `engine_plugins` (`ue_5_7_4`, `ue_5_8_4`), empty until the owner decides.
- UnrealClaude is an allowed third-party editor plugin, documented as vendored at `Plugins/UnrealClaude`. Its `.uplugin` declares EngineVersion 5.7.0. That declaration does not change the pins above. As of the 2026-11-16 merge the `Plugins/` folder is not present in this repo. See [../../UNREALCLAUDE.md](../../UNREALCLAUDE.md).
- Geopogo OSMLoader is not on this allowlist and is not installed. The vendor documents UE 5.3 or 5.7, Windows 64-bit. See [../../GEOPOGO.md](../../GEOPOGO.md).
- UnrealMCP is not on this allowlist and is not installed. The community repo's requirements say UE 5.7. The Python package `unrealmcp` is refused. See [../../UNREALMCP.md](../../UNREALMCP.md).
- DemoPacks / cooked `.pak` are KEEP sources — extract to SourceArt; do not mount cooked content as the editable project core.

## Verified Sources

- Official docs: https://dev.epicgames.com/documentation/en-us/unreal-engine?application_version=5.7
- UE 5.7 release notes: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- What's new in 5.7: https://dev.epicgames.com/documentation/en-us/unreal-engine/whats-new?application_version=5.7
- UE 5.7 announcement: https://www.unrealengine.com/en-US/news/unreal-engine-5-7-is-now-available
- UE 5.5 blog: https://www.unrealengine.com/en-US/blog/unreal-engine-5-5-is-now-available
- UE 5.8 release notes: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- UE 5.8 announcement: https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available
- Migration guides: https://dev.epicgames.com/documentation/en-us/unreal-engine/upgrading-projects?application_version=5.7
