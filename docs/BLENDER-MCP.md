# Blender 5.2 i MCP

Blender 5.2 jest programem modelowania w CCGS. Najpierw jest podpięty pod oficjalny MCP Blender Lab, a potem ten most jest wpisany do rejestru programów. Pin Unreal Engine zostaje 5.8. Geopogo nadal nie jest zainstalowane.

## Zgodność

Dodatek w `third_party/blender_mcp/addon/blender_mcp_addon/blender_manifest.toml` ma `blender_version_min` równe `5.1.0`. Blender 5.2 jest w tym zakresie. Wersja dodatku i serwera w tym pinie to 1.0.0. Licencja źródeł: GPL-3.0-or-later.

Pin: `third_party/blender-mcp-pin.json` (brak w repozytorium przy scaleniu 2026-11-16). Upstream: https://projects.blender.org/lab/blender_mcp. Dokumentacja: https://www.blender.org/lab/mcp-server/. Z tej maszyny `projects.blender.org` zwrócił HTTP 403, więc drzewo pochodzi z lustra `https://github.com/Wenri/blender_mcp`, commit `4309a39646e644261624bfcd2bca669b343b7621`. Zakres `mcp[cli]>=1.2.0` w tym commicie rozwiązał się 15 listopada 2026 do mcp 2, które usunęło `mcp.server.fastmcp`. W `pyproject.toml` dopisano sufit `<2`. Kodu serwera nie przepisano.

## Jak płynie połączenie

Klient MCP (Claude Code czyta [.mcp.json](../.mcp.json)) uruchamia `uv --directory third_party/blender_mcp/mcp run blender-mcp`. Serwer mówi z dodatkiem wewnątrz Blendera przez TCP `localhost:9876`.

Na komputerze z Blenderem 4.10, 5.1 i 5.2 dodatek wchodzi tylko do 5.2. Polecenie, z katalogu zestawu:

```bash
python tools/configure_blender_52.py
```

Skrypt czyta `blender --version`. Zostawia 4.10 i 5.1. W 5.2 instaluje dodatek z `third_party/blender_mcp/addon/blender_mcp_addon`, ustawia host `localhost`, port `9876`, autostart i preferencję „Allow Online Access”, której dodatek wymaga, zanim otworzy lokalne gniazdo. Nie potwierdza logowania CCGS. Sprawdzenie bez uruchamiania Blendera: `python tools/configure_blender_52.py --dry-run`.

W tym środowisku nie ma binarki Blendera 4.10, 5.1 ani 5.2, więc to polecenie kończy się tu kodem 1 i niczego nie włącza. Wpis w rejestrze zostaje `assigned`, a `login_confirmed` zostaje fałszem. Potwierdzenie logowania jest krokiem producenta, gdy Blender 5.2 jest otwarty. Sprawdzenie pinu: `python3 tools/install_blender_mcp.py --check`.

```bash
python tools/toolchain.py login-confirm --id modeling --by producer
```

Do tego czasu `python tools/toolchain.py require --agent technical-artist --category modeling` kończy się kodem 3. Agent nie tworzy meshu.

## Ostrzeżenie producenta

Fundacja Blendera pisze, że ten serwer wykonuje kod wygenerowany przez model wewnątrz Blendera i nie ma osłony przed usunięciem danych ani wysłaniem ich dalej. Nie włączono tu żadnego trybu, który pomijałby to ostrzeżenie.

## CCGS

Kategoria `modeling` w `production/toolchain.json`: program `Blender 5.2`, licencja pola rejestru `free` (program nie jest płatny; tekst licencji źródeł to GPL-3.0-or-later), właściciele `art-director`, `level-designer`, `technical-artist`.

Pakiet `blender-city-builder` czyta ten rejestr. Osiem sektorów nadal nie jest zatwierdzoną listą.

## Zamiast OpenRouter

OpenRouter nie wchodzi w skład zestawu. Katalog, który generuje tekstury, ikony i concept art przez model w chmurze, nie dostaje tu klucza ani serwera. Te obrazy powstają w darmowym Blenderze 5.2. Blender nie jest usługą obrazów: render i materiał zostają w lokalnym pliku blend. Wpis `concept-art` ma ten sam program, licencję `free` i właściciela `art-director`. `world-builder` zostaje przy narracji i nie jest właścicielem tego wpisu. Logowanie zostaje niepotwierdzone.
