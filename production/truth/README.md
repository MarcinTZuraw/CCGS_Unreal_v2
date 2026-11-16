# Prawda projektu

`PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu. `approval.json` trzyma skrót SHA-256 tego pliku.

`python tools/team.py truth check` kończy się kodem 1, gdy plik i skrót się rozjeżdżają. Zatwierdza członek dyrekcji albo `user`: `python tools/team.py truth approve --by producer`.
