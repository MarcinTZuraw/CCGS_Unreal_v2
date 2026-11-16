# Third-party skills — CCGS_Unreal_v2

**Aktywne skille UE:** zobacz [`UE_SKILLS_IMPORTED.md`](UE_SKILLS_IMPORTED.md) (Apache-2.0, awesome-gamedev-agent-skills v2.0.0).  
Poniżej — historyczny rejestr skilli Godot (przeniesione do `_wylaczone_agenci/skills_godot/`).

---

# Skille Godot z zewnątrz — źródła i licencje

Skille `gd-*` to **skille wiedzy** (`user-invocable: false`) zaadaptowane z publicznych repozytoriów na licencjach MIT / Apache-2.0. Zmiany względem oryginałów: nazwa (`gd-` + temat), frontmatter CCGS (`owners`, `source`, `license`), odnośniki do innych skilli, dopisek weryfikacji względem Godot **4.6** (`docs/engine-reference/godot/`). Treść merytoryczna pochodzi od autorów oryginałów; teksty licencji: `docs/third-party-licenses/`. **Nic nie zostało przetestowane w działającym projekcie Godot 4.6** — to wiedza referencyjna; w razie sprzeczności z referencją silnika wygrywa referencja projektu.

## Repozytoria źródłowe

| Repo | Licencja | Commit (data) |
|---|---|---|
| https://github.com/jame581/GodotPrompter | MIT | `bd9d18008f` (2026-10-14) |
| https://github.com/gamedev-skills/awesome-gamedev-agent-skills | Apache-2.0 (+NOTICE) | `0a70cfc646` (2026-10-09) |
| https://github.com/haxqer/godot-skill | MIT | `037c03e985` (2026-09-23) |

## Skille → źródło → agenci (właściciele) → nadzór

| Skill | Oryginał | Licencja | Właściciele | Nadzór (łańcuch przełożonych właściciela) |
|---|---|---|---|---|
| `gd-2d-essentials` | jame581/GodotPrompter · `2d-essentials` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-3d-essentials` | jame581/GodotPrompter · `3d-essentials` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-ability-system` | jame581/GodotPrompter · `ability-system` | MIT | gameplay-programmer, systems-designer | creative-director, game-designer, lead-programmer, technical-director |
| `gd-addon-development` | jame581/GodotPrompter · `addon-development` | MIT | tools-programmer | lead-programmer, technical-director |
| `gd-ai-navigation` | jame581/GodotPrompter · `ai-navigation` | MIT | ai-programmer | lead-programmer, technical-director |
| `gd-animation-system` | jame581/GodotPrompter · `animation-system` | MIT | technical-artist, gameplay-programmer | art-director, creative-director, lead-programmer, technical-director |
| `gd-assets-pipeline` | jame581/GodotPrompter · `assets-pipeline` | MIT | godot-asset-pipeline-specialist, technical-artist | art-director, creative-director, godot-specialist, lead-programmer, technical-director |
| `gd-audio-system` | jame581/GodotPrompter · `audio-system` | MIT | sound-designer, audio-director | creative-director |
| `gd-beehave` | jame581/GodotPrompter · `beehave` | MIT | ai-programmer | lead-programmer, technical-director |
| `gd-camera-system` | jame581/GodotPrompter · `camera-system` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-code-review` | jame581/GodotPrompter · `godot-code-review` | MIT | lead-programmer, godot-specialist | technical-director |
| `gd-component-system` | jame581/GodotPrompter · `component-system` | MIT | godot-specialist, lead-programmer, gameplay-programmer | technical-director |
| `gd-csharp-godot` | jame581/GodotPrompter · `csharp-godot` | MIT | godot-csharp-specialist | godot-specialist, lead-programmer, technical-director |
| `gd-csharp-signals` | jame581/GodotPrompter · `csharp-signals` | MIT | godot-csharp-specialist | godot-specialist, lead-programmer, technical-director |
| `gd-debugging` | jame581/GodotPrompter · `godot-debugging` | MIT | qa-tester, gameplay-programmer | lead-programmer, producer, qa-lead, technical-director |
| `gd-dedicated-server` | jame581/GodotPrompter · `dedicated-server` | MIT | godot-multiplayer-specialist, network-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-dependency-injection` | jame581/GodotPrompter · `dependency-injection` | MIT | godot-specialist, lead-programmer, gameplay-programmer | technical-director |
| `gd-dialogue-manager` | jame581/GodotPrompter · `dialogue-manager` | MIT | narrative-director, writer, gameplay-programmer | creative-director, lead-programmer, technical-director |
| `gd-dialogue-system` | jame581/GodotPrompter · `dialogue-system` | MIT | narrative-director, writer, gameplay-programmer | creative-director, lead-programmer, technical-director |
| `gd-event-bus` | jame581/GodotPrompter · `event-bus` | MIT | godot-specialist, lead-programmer, gameplay-programmer | technical-director |
| `gd-export-pipeline` | jame581/GodotPrompter · `export-pipeline` | MIT | godot-build-export-engineer, devops-engineer, release-manager | godot-specialist, lead-programmer, producer, technical-director |
| `gd-gdextension` | jame581/GodotPrompter · `gdextension` | MIT | godot-gdextension-specialist, engine-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-gdscript-advanced` | jame581/GodotPrompter · `gdscript-advanced` | MIT | godot-gdscript-specialist | godot-specialist, lead-programmer, technical-director |
| `gd-gdscript-headless-testing` | gamedev-skills/awesome-gamedev-agent-skills · `godot-gdscript-headless-testing` | Apache-2.0 | qa-tester, devops-engineer | producer, qa-lead, technical-director |
| `gd-gdscript-patterns` | jame581/GodotPrompter · `gdscript-patterns` | MIT | godot-gdscript-specialist, gameplay-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-godot3-to-4` | haxqer/godot-skill · `godot3_to_4` | MIT | godot-gdscript-specialist, lead-programmer | godot-specialist, technical-director |
| `gd-hud-system` | jame581/GodotPrompter · `hud-system` | MIT | godot-ui-specialist, ui-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-input-handling` | jame581/GodotPrompter · `input-handling` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-inventory-system` | jame581/GodotPrompter · `inventory-system` | MIT | gameplay-programmer, systems-designer | creative-director, game-designer, lead-programmer, technical-director |
| `gd-limboai` | jame581/GodotPrompter · `limboai` | MIT | ai-programmer | lead-programmer, technical-director |
| `gd-localization` | jame581/GodotPrompter · `localization` | MIT | localization-lead, godot-ui-specialist | godot-specialist, lead-programmer, producer, technical-director |
| `gd-math-essentials` | jame581/GodotPrompter · `math-essentials` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-mobile-development` | jame581/GodotPrompter · `mobile-development` | MIT | godot-build-export-engineer | godot-specialist, lead-programmer, technical-director |
| `gd-multiplayer-basics` | jame581/GodotPrompter · `multiplayer-basics` | MIT | godot-multiplayer-specialist, network-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-multiplayer-sync` | jame581/GodotPrompter · `multiplayer-sync` | MIT | godot-multiplayer-specialist, network-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-multithreading` | jame581/GodotPrompter · `multithreading` | MIT | godot-performance-specialist, engine-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-optimization` | jame581/GodotPrompter · `godot-optimization` | MIT | godot-performance-specialist, performance-analyst | godot-specialist, lead-programmer, technical-director |
| `gd-particles-vfx` | jame581/GodotPrompter · `particles-vfx` | MIT | technical-artist, gameplay-programmer | art-director, creative-director, lead-programmer, technical-director |
| `gd-phantom-camera` | jame581/GodotPrompter · `phantom-camera` | MIT | gameplay-programmer, technical-artist | art-director, creative-director, lead-programmer, technical-director |
| `gd-physics-system` | jame581/GodotPrompter · `physics-system` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-pixel-art` | haxqer/godot-skill · `pixel_art` | MIT | art-director, technical-artist | creative-director |
| `gd-player-controller` | jame581/GodotPrompter · `player-controller` | MIT | gameplay-programmer, godot-specialist | lead-programmer, technical-director |
| `gd-popochiu` | jame581/GodotPrompter · `popochiu` | MIT | gameplay-programmer, level-designer | creative-director, game-designer, lead-programmer, technical-director |
| `gd-procedural-generation` | jame581/GodotPrompter · `procedural-generation` | MIT | level-designer, systems-designer | creative-director, game-designer |
| `gd-project-setup` | jame581/GodotPrompter · `godot-project-setup` | MIT | technical-director, lead-programmer, godot-specialist | — |
| `gd-resource-pattern` | jame581/GodotPrompter · `resource-pattern` | MIT | godot-specialist, lead-programmer, gameplay-programmer | technical-director |
| `gd-responsive-ui` | jame581/GodotPrompter · `responsive-ui` | MIT | godot-ui-specialist, ui-programmer | godot-specialist, lead-programmer, technical-director |
| `gd-save-load` | jame581/GodotPrompter · `save-load` | MIT | gameplay-programmer, systems-designer | creative-director, game-designer, lead-programmer, technical-director |
| `gd-scene-organization` | jame581/GodotPrompter · `scene-organization` | MIT | godot-specialist, lead-programmer | technical-director |
| `gd-shader-basics` | jame581/GodotPrompter · `shader-basics` | MIT | godot-shader-specialist, technical-artist | art-director, creative-director, godot-specialist, lead-programmer, technical-director |
| `gd-signals-groups` | gamedev-skills/awesome-gamedev-agent-skills · `godot-signals-groups` | Apache-2.0 | godot-specialist, gameplay-programmer | lead-programmer, technical-director |
| `gd-state-machine` | jame581/GodotPrompter · `state-machine` | MIT | godot-specialist, lead-programmer, gameplay-programmer | technical-director |
| `gd-testing` | jame581/GodotPrompter · `godot-testing` | MIT | qa-tester, qa-lead | producer |
| `gd-tilemap` | gamedev-skills/awesome-gamedev-agent-skills · `godot-tilemap` | Apache-2.0 | level-designer, gameplay-programmer | creative-director, game-designer, lead-programmer, technical-director |
| `gd-tscn-format` | haxqer/godot-skill · `tscn_format` | MIT | godot-specialist, tools-programmer | lead-programmer, technical-director |
| `gd-tween-animation` | jame581/GodotPrompter · `tween-animation` | MIT | technical-artist, gameplay-programmer | art-director, creative-director, lead-programmer, technical-director |
| `gd-ui` | jame581/GodotPrompter · `godot-ui` | MIT | godot-ui-specialist, ui-programmer | godot-specialist, lead-programmer, technical-director |

## Przejrzane, ale NIE zaimportowane

- `alexmeckes/godot-claude-skills`, `fetasty/godot-skills`, `minami110/claude-godot-tools` (wszystkie MIT; sklonowane i przejrzane) — tematy pokrywają się z zaimportowanymi albo zależą od zewnętrznych narzędzi (godot-mcp, AI Bridge, skrypty wtyczek, LSP); nie importowane, żeby nie wprowadzać zależności spoza repo.
- `Randroids-Dojo/Godot-Claude-Skills` (MIT, wycofane) — znane tylko z opisu w wyszukiwarce, nie sklonowane.
- `haxqer/godot-skill`: zaimportowano tylko 3 referencje tekstowe (`gd-tscn-format`, `gd-godot3-to-4`, `gd-pixel-art`); skrypty Python/dispatcher pominięte (odwołania do nich w treści nie działają).
- GodotPrompter: pominięto `godot-brainstorming` (dubluje `/brainstorm`), `godot-grill`, `godot-mentor` (tryb nauczania), `using-godot-prompter`, `xr-development` (poza zakresem), `index.json`.
- `awesome-gamedev-agent-skills`: skille pokrywające się z GodotPrompter (nodes-scenes, physics, shaders, multiplayer, export, ui-control…) pominięto; zaimportowano `godot-gdscript-headless-testing`, `godot-tilemap`, `godot-signals-groups`.
