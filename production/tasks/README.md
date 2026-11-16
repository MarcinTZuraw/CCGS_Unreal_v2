# Zadania

Każde zadanie ma właściciela, recenzenta i kryteria odbioru. Pliki `TK-*.json` powstają przez `python tools/team.py task new`.

Zamknięcie (`task finish`) odmawia, gdy któraś zależność z `depends_on` nie jest `done`, albo gdy recenzent jeszcze nie przyjął zadania. Zamknięcie zadania, na które czekają inne, odblokowuje te, których zależności są już spełnione.
