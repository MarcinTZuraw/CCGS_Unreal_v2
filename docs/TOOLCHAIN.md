# Rejestr narzędzi do zasobów (SPEC v1.2, §17)

Ten sam format i te same kody wyjścia w wersji Godot i Unreal. Pełna specyfikacja (EN): `docs/TEAM-SYSTEM-SPEC.md` §17–18. Reguła dla agentów: `.claude/rules/toolchain-protocol.md`.

## Po co
Agent, który tworzy zasoby (modele, tekstury, animacje, dźwięk, muzykę, VFX, UI, grafikę koncepcyjną, wideo), pracuje wyłącznie przez program, który **producent (Ty) podpiął i w którym potwierdziłeś logowanie**. Brak podpięcia nie jest zgadywany: agent zapisuje lukę, pisze do producenta i nie zaczyna pracy. Płatny czy darmowy program nie ma znaczenia (agent co najwyżej przypomni o płatności).

## Szybki start (producent)
1. `/toolchain-setup` — skill prowadzi przez kategorie, pyta o program, zapisuje wybór i prosi o zalogowanie się w programie (hasła nigdzie nie zapisujesz).
2. Ręcznie: `python tools/toolchain.py init` → `assign --category modeling --program Blender --license free --agents technical-artist` → zaloguj się w programie → `login-confirm --id modeling`.
3. Podgląd: `/toolchain-check` lub `python tools/toolchain.py report`.
Przykłady dla Godota: modelowanie 3D — Blender, eksport glTF 2.0 (`.glb`/`.gltf`); grafika 2D — Krita/GIMP; pixel-art — Aseprite; dźwięk — Audacity/Reaper. To tylko przykłady; wybierasz Ty.

## Format `production/toolchain.json`
`{ "version": 1, "spec": "1.2", "note": "...", "entries": [ ... ] }`. Pola wpisu: `id` (`^[a-z0-9][a-z0-9-]{0,63}$`, unikalne), `category` (modeling, texturing, animation, audio, music, vfx, ui-art, concept-art, video, version-control, other), `program`, `license` (free|paid|subscription|unknown), `status` (unassigned|assigned|login-required|ready|declined-by-producer), `login_confirmed` (bool, ustawia tylko producent), `owner_agents` (nazwy agentów lub `"*"`), `path_or_launcher`, `notes`, `last_checked`.
Reguły: `ready` wymaga `login_confirmed=true` i niepustych `owner_agents`; `login_confirmed=true` tylko przy `ready`; klucze przypominające sekrety (pass, secret, token, hasło…) = błąd.

## Komendy i kody wyjścia
`init | status | list | assign | login-confirm | login-reset | decline | require --agent A --category C [--notify] | report [--strict] | brief | validate`.
Kody: **0** gotowe/ok, **1** błędy `validate`, **2** użycie/uprawnienia/IO, **3** niegotowe (`require`; `report --strict`). `assign/login-confirm/login-reset/decline` tylko producent (`--by` albo `CCGS_AGENT`, domyślnie `producer`). Zapis pod tą samą blokadą co `team.py` (`*.lck`) i atomową podmianą pliku (`*.tmp`) — oba są w `.gitignore`.

## Powiązania
- `production/team/hierarchy.json`: opcjonalne `tools: [kategorie]` per agent; `team.py validate` sprawdza listę kategorii.
- `team.py status` i hook startowy `team-start.sh` pokazują liczbę niepodpiętych kategorii (cicho przy 0).
- `/day-start`, `/team-status`, `/gap-fill`, `/handoff` wspominają o rejestrze.
- Testy: `python tools/test_toolchain.py`.
