# Unreal Engine — pinned version

**Pinned for CCGS_Unreal_v2:** Unreal Engine **5.8**

- Knowledge skills (`ue-*` from awesome-gamedev-agent-skills v2.0.0) target UE 5.8 (checked upstream 2026-11-11).
- If the local project `.uproject` `EngineAssociation` differs, prefer the project's engine and flag API drift in a gap (`team.py gap add`).
- Do not invent Engine plugins outside the project allowlist.
- UnrealClaude is an allowed third-party editor plugin, vendored at `Plugins/UnrealClaude`. Its `.uplugin` declares EngineVersion 5.7.0. That declaration does not change the pin above. See [../../UNREALCLAUDE.md](../../UNREALCLAUDE.md).
- Geopogo OSMLoader is not on this allowlist and is not installed. The vendor documents UE 5.3 or 5.7, Windows 64-bit. See [../../GEOPOGO.md](../../GEOPOGO.md).
- UnrealMCP is not on this allowlist and is not installed. The community repo's requirements say UE 5.7. The Python package `unrealmcp` is refused. See [../../UNREALMCP.md](../../UNREALMCP.md).
- DemoPacks / cooked `.pak` are KEEP sources — extract to SourceArt; do not mount cooked content as the editable project core.
