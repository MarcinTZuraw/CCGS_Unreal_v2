---
name: safe-delete
description: "Bezpieczne „usuwanie” plików i katalogów — PRZENOSI je do _DO_USUNIECIA/ w projekcie (z manifestem), zamiast kasować. Kosz i trwałe usunięcie wykonuje wyłącznie użytkownik."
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
