# Blender 5.2 and MCP

Blender 5.2 is the modeling program in CCGS. It is hooked up to the official Blender Lab MCP first, and then that bridge is entered in the program registry. The project chooses Unreal Engine 5.7.4 or 5.8.4 (`engine.version` in `project.yaml`); both lines are supported. Geopogo is still not installed.

## Compatibility

The add-on in `third_party/blender_mcp/addon/blender_mcp_addon/blender_manifest.toml` has `blender_version_min` equal to `5.1.0`. Blender 5.2 is in that range. The add-on and server version in this pin is 1.0.0. Source license: GPL-3.0-or-later.

Pin: `third_party/blender-mcp-pin.json` (absent from the repository at the merge on 2026-11-16). Upstream: https://projects.blender.org/lab/blender_mcp. Documentation: https://www.blender.org/lab/mcp-server/. From this machine `projects.blender.org` returned HTTP 403, so the tree comes from the mirror `https://github.com/Wenri/blender_mcp`, commit `4309a39646e644261624bfcd2bca669b343b7621`. The range `mcp[cli]>=1.2.0` in that commit resolved on 15 November 2026 to mcp 2, which removed `mcp.server.fastmcp`. A ceiling `<2` was added in `pyproject.toml`. The server code was not rewritten.

## How the connection flows

The MCP client (Claude Code reads [.mcp.json](../.mcp.json)) runs `uv --directory third_party/blender_mcp/mcp run blender-mcp`. The server talks to the add-on inside Blender over TCP `localhost:9876`.

On a computer with Blender 4.10, 5.1, and 5.2 the add-on goes into 5.2 only. The command, from the kit directory:

```bash
python tools/configure_blender_52.py
```

The script reads `blender --version`. It leaves 4.10 and 5.1. In 5.2 it installs the add-on from `third_party/blender_mcp/addon/blender_mcp_addon`, sets host `localhost`, port `9876`, autostart, and the "Allow Online Access" preference the add-on requires before it opens a local socket. It does not confirm a CCGS login. A check without starting Blender: `python tools/configure_blender_52.py --dry-run`.

The script selects only the 5.2.x binary and leaves other installed versions (for example 5.3) untouched. Without a 5.2 binary the command ends with code 1 and enables nothing. The registry entry stays `assigned`, and `login_confirmed` stays false. Login confirmation is a producer step, when Blender 5.2 is open. Pin check: `python3 tools/install_blender_mcp.py --check`.

```bash
python tools/toolchain.py login-confirm --id modeling --by producer
```

Until then `python tools/toolchain.py require --agent technical-artist --category modeling` ends with code 3. The agent does not create a mesh.

## Producer warning

The Blender Foundation writes that this server runs model-generated code inside Blender and has no guard against deleting data or sending it onward. No mode that would skip that warning was enabled here.

## CCGS

Category `modeling` in `production/toolchain.json`: program `Blender 5.2`, registry-field license `free` (the program is not paid; the source license text is GPL-3.0-or-later), owners `art-director`, `level-designer`, `technical-artist`.

The location list comes only from the game project's documents.

## Blender -> Unreal Engine prompt package

Export prompts from Blender 5.2 to Unreal Engine 5.7.4 and 5.8.4 (static meshes, skeletons, IK Rig, animations, Contextual Animation scenes, Geometry Collection sources, terrain patches, grooms through Alembic, cloth, vehicles): [`docs/prompty/blender.md`](prompty/blender.md). Each prompt starts with a `toolchain.py require` gate and ends with a check in UE by a skill that accepts the asset.

## Instead of OpenRouter

OpenRouter is not part of the kit. A catalog that generates textures, icons, and concept art through a cloud model gets no key and no server here. Those images are made in free Blender 5.2. Blender is not an image service: the render and the material stay in the local blend file. The `concept-art` entry has the same program, license `free`, and owner `art-director`. `world-builder` stays with narrative and is not the owner of that entry. Login stays unconfirmed.
