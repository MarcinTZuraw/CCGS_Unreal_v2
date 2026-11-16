# CCGS for UE - agent studio for Unreal Engine 5.7 / 5.8 / Zespol agentow dla Unreal Engine 5.7 / 5.8

> Not affiliated with, endorsed by, or sponsored by Anthropic or Epic Games. Unreal and Unreal Engine are trademarks of Epic Games, Inc. Works with Claude Code and Unreal Engine, which you install and license separately.
> Produkt niezwiazany z Anthropic ani Epic Games. Dziala z Claude Code i Unreal Engine, ktore instalujesz i licencjonujesz osobno.

Product name: **CCGS for UE** (see `branding.json` and `docs/RELEASE-READINESS.md`, section 4, for trademark risks).

## English

A ready-to-use AI game studio for Claude Code, tuned for Unreal Engine 5.7.4 and 5.8.3: a hierarchy of 39 agents, 98+ skills
(including `ue-*` Unreal skills), a daily journal with file locks so several agents never overwrite each other,
a toolchain gate (agents are blocked until required programs are installed and logged in), and CI templates.

### Quick start (about 10 minutes)
1. Install Python 3.8+, Git and Claude Code (from Anthropic). 2 min
2. Unpack the release zip (check it against `SHA256SUMS`). 1 min
3. Open the folder in Claude Code and run `/start`, then `/setup-engine` (choose Unreal 5.7 or 5.8). 4 min
4. Run `/day-start`; at the end of the day `/day-end`. 1 min
5. Optional: `python tools/team.py validate` and `python tools/toolchain.py report`. 2 min

Existing project: `python tools/team-init.py --target <your project>` (idempotent, safe to repeat, `--dry-run` available).

### What is in the box
Agents (directors, leads, specialists), skills, rules, hooks, templates, `tools/` (locks, team, toolchain, step/checkpoints, gate precheck, third-party licence check,
release builder), tests (`python tools/test_team.py` etc.), docs, spec (`docs/TEAM-SYSTEM-SPEC.md`).

## Polski

Gotowe studio gier AI dla Claude Code, dostrojone do Unreal Engine 5.7.4 i 5.8.3: hierarchia 39 agentow, ponad 98 skilli (w tym `ue-*`),
dziennik pracy z blokadami plikow (agenci sie nie nadpisuja), bramka toolchain (agent czeka, az wymagane programy sa zainstalowane
i zalogowane) oraz szablony CI.

### Szybki start (ok. 10 minut)
1. Zainstaluj Python 3.8+, Git i Claude Code (od Anthropic). 2 min
2. Rozpakuj zip wydania (sprawdz sume w `SHA256SUMS`). 1 min
3. Otworz folder w Claude Code, uruchom `/start`, potem `/setup-engine` (Unreal 5.7 lub 5.8). 4 min
4. `/day-start`; na koniec dnia `/day-end`. 1 min
5. Opcjonalnie: `python tools/team.py validate`, `python tools/toolchain.py report`. 2 min

Istniejacy projekt: `python tools/team-init.py --target <projekt>` (idempotentne, `--dry-run` dostepny).

## Licence / Licencja
Based on [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) by Donchitos (MIT). Copyright holder of this edition: <set before sale>. Upstream MIT is preserved in `LICENSE` and `THIRD_PARTY_NOTICES.md`. Commercial end-user terms: see `LICENSE-COMMERCIAL-TEMPLATE.md` (template, not legal advice).
