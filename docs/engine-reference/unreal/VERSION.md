# Unreal Engine — Version Reference

| Field | Value |
|-------|-------|
| **Engine Version** | Unreal Engine 5.7 (hotfix 5.7.4) or 5.8 (hotfix 5.8.3) - one per project, set in `project.yaml` `engine.version` (`"5.7"` or `"5.8"`) |
| **Installed at pin time** | NOT DETERMINED — `/setup-engine` §3 probes the installed editor and records the result here. |
| **Release Date** | 5.7: November 2025 (5.7.4: 2026-03-10); 5.8: June 2026 (5.8.3: 2026-09-22) |
| **Project Pinned** | 2026-02-13 |
| **Last Docs Verified** | 2026-02-13 (5.7); 2026-10-20 (5.8 release notes, see ENGINE-COMPATIBILITY.md) |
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

## Supported engine lines (5.7.4 and 5.8.3)

The differences that matter for code, builds and content (toolchain, `Target.cs`, removed
deprecations, Enhanced Input, Lumen, MetaHuman, Python) are in
[ENGINE-COMPATIBILITY.md](ENGINE-COMPATIBILITY.md). The rest of this directory was written for
5.7; on a 5.8 project read that file first.

## Verified Sources

- Official docs: https://dev.epicgames.com/documentation/en-us/unreal-engine?application_version=5.7
- UE 5.7 release notes: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- What's new in 5.7: https://dev.epicgames.com/documentation/en-us/unreal-engine/whats-new?application_version=5.7
- UE 5.7 announcement: https://www.unrealengine.com/en-US/news/unreal-engine-5-7-is-now-available
- UE 5.5 blog: https://www.unrealengine.com/en-US/blog/unreal-engine-5-5-is-now-available
- UE 5.8 release notes: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- UE 5.8 announcement: https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available
- Migration guides: https://dev.epicgames.com/documentation/en-us/unreal-engine/upgrading-projects?application_version=5.7
