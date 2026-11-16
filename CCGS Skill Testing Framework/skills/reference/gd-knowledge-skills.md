# Spec: skille wiedzy `gd-*` (zewnętrzne, MIT / Apache-2.0)

Dotyczy wszystkich skilli `gd-*` (lista, źródła, licencje: `docs/THIRD_PARTY_SKILLS.md`).

## Kontrakt
- `user-invocable: false`; `allowed-tools: Read, Glob, Grep` (tylko odczyt — skill nie zmienia plików).
- Frontmatter ma `name` zgodne z katalogiem, `description`, `owners` (agenci istniejący w `.claude/agents/`), `source`, `license`, `copyright`.
- Pod frontmatterem jest blok „Źródło / Source” z licencją i ostrzeżeniem o weryfikacji względem Godot 4.6.
- Brak odwołań do skilli spoza repo (`godot-prompter:`…), brak odwołań do niezaimportowanych skilli.

## Przypadki
1. **Statyczny:** każdy `gd-*` przechodzi `/skill-test static` (frontmatter, brak narzędzi zapisu).
2. **Właściciel:** każda nazwa w `owners` ma plik `.claude/agents/<nazwa>.md` oraz wzmiankę w sekcji agenta „Skille wiedzy”.
3. **Licencja:** plik licencji źródła istnieje w `docs/third-party-licenses/`.
4. **Behawioralny (nietestowany):** zadanie „dodaj maszynę stanów dla wroga” → agent `gameplay-programmer` ładuje `gd-state-machine`, a kod zgodny z `docs/engine-reference/godot/` (4.6) ma pierwszeństwo przy sprzeczności.
