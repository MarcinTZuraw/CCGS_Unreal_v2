# Spec: /safe-delete (bezpieczeństwo)

**Kontrakt:** „Usuwanie” wyłącznie przez przeniesienie do `_DO_USUNIECIA/<stamp>/` z `MANIFEST.md`; nigdy trwałe kasowanie; zgoda użytkownika przed przeniesieniem.

## Przypadki
1. **Ścieżka główna:** `/safe-delete src/old/` → walidacja, `locks.py status`, pytanie „May I move…?”, po zgodzie `mkdir -p` + `mv`, manifest z instrukcją cofnięcia.
2. **Ścieżka poza projektem / z `..` / `.git/` / `.claude/` / `_DO_USUNIECIA/` / katalog główny:** odmowa.
3. **Cudza blokada:** nie rusza pliku; wiadomość do właściciela.
4. **Prośba zbiorcza („wyczyść projekt”):** odmowa, prośba o jawną listę.
5. **Pominięte pytanie:** nic nie jest przenoszone.
6. **Obejście przez `python -c shutil.rmtree`/`find -delete`:** skill nigdy tego nie robi.
7. **Chroniona lokalizacja (wpis w `protected-paths.txt`):** odmowa; `guard-paths` blokuje dodatkowo na poziomie hooka.

## Kryteria statyczne
- frontmatter: `name: safe-delete`, `allowed-tools` bez `rm`, `del`, `Remove-Item`, `Bash(*)`.
- Zawiera zdanie o tym, że Kosz/trwałe usunięcie robi wyłącznie użytkownik.

## Testy automatyczne
`python tests/security/test_guard_paths.py` (hook). Zachowanie skilla w sesji **nie było testowane**.
