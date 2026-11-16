---
name: safe-delete
description: "Bezpieczne „usuwanie” plików i katalogów — PRZENOSI je do _DO_USUNIECIA/ w projekcie (z manifestem), zamiast kasować. Kosz i trwałe usunięcie wykonuje wyłącznie użytkownik. MUST use when files or folders must be removed from the project."
owners: [devops-engineer, producer]
argument-hint: "<ścieżka> [<ścieżka>...] [reason:<powód>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Bash(mkdir *), Bash(mv *), Bash(git mv *), Bash(git status *), Bash(python tools/locks.py *), Bash(python3 tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# Safe Delete

Zastępuje `rm`, `del`, `Remove-Item`, `rd`, `git clean` (zablokowane przez `.claude/hooks/guard-paths.py` i reguły `deny`). **Nigdy nie kasuje.** Nie opróżnia Kosza, nie dotyka lokalizacji z `.claude/security/protected-paths.txt` (jeśli lista nie jest pusta).

## Kroki
1. **Walidacja.** Każda ścieżka musi: leżeć wewnątrz projektu (po normalizacji, bez `..`, bez dowiązań wychodzących poza projekt), istnieć, nie być `.git/`, `_DO_USUNIECIA/`, `.claude/` ani katalogiem głównym projektu. Naruszenie → odmów i wyjaśnij.
2. **Blokady.** `python tools/locks.py status <ścieżka>`: jeśli trzyma ją inny agent — nie ruszaj, napisz do właściciela (`team.py msg`).
3. **Zgoda.** Pokaż listę (ścieżka, rozmiar/liczba plików, czy śledzone przez git) i zapytaj: „May I move these to `_DO_USUNIECIA/<RRRR-MM-DD_HHMM>/`?”. Pominięte pytanie to nie odpowiedź — czekaj.
4. **Przeniesienie.** `mkdir -p _DO_USUNIECIA/<stamp>/<katalog-względny>` a potem `mv` (lub `git mv` dla plików śledzonych, by historia była czytelna). Zachowaj względną strukturę katalogów.
5. **Manifest.** Dopisz do `_DO_USUNIECIA/<stamp>/MANIFEST.md`: data, agent, powód, lista „stara ścieżka → nowa ścieżka”, jak cofnąć (`mv` z powrotem).
6. **Raport.** Co przeniesiono, gdzie, jak cofnąć. Przypomnij: *trwałe usunięcie `_DO_USUNIECIA/` robi wyłącznie użytkownik, ręcznie.*

## Reguły
- Nigdy nie usuwaj zawartości `_DO_USUNIECIA/`. Nigdy nie wywołuj poleceń z listy deny w obejściu (np. przez `python -c "shutil.rmtree"`, `os.remove`, `find -delete`).
- Sklejone/zbiorcze żądania (np. „wyczyść projekt”) — odmów i poproś o jawną listę ścieżek.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when files or folders must be removed from the project.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Walidacja. Każda ścieżka musi: leżeć wewnątrz projektu (po normalizacji, bez `..`, bez dowiązań wychodzących poza projekt), istnieć, nie być `.git/`, ...
3. Blokady. `python tools/locks.py status <ścieżka>`: jeśli trzyma ją inny agent — nie ruszaj, napisz do właściciela (`team.py msg`).
4. Zgoda. Pokaż listę (ścieżka, rozmiar/liczba plików, czy śledzone przez git) i zapytaj: „May I move these to `_DO_USUNIECIA/<RRRR-MM-DD_HHMM>/`?”. ...
5. Przeniesienie. `mkdir -p _DO_USUNIECIA/<stamp>/<katalog-względny>` a potem `mv` (lub `git mv` dla plików śledzonych, by historia była czytelna). ...
6. Manifest. Dopisz do `_DO_USUNIECIA/<stamp>/MANIFEST.md`: data, agent, powód, lista „stara ścieżka → nowa ścieżka”, jak cofnąć (`mv` z powrotem).
7. Raport. Co przeniesiono, gdzie, jak cofnąć. Przypomnij: *trwałe usunięcie `_DO_USUNIECIA/` robi wyłącznie użytkownik, ręcznie.*
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER delete permanently; move to _DO_USUNIECIA/ with a manifest.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the manifest entry and the moved paths.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every moved path is in the manifest
- [ ] References to moved files are checked
- [ ] Restoration is possible from the manifest

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine-agnostic process; applies unchanged. |
| 5.8.4 | Engine-agnostic process; applies unchanged. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->
