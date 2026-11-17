# Prompty z notatek

Sprawdzenie z 16 listopada 2026. Produkt, który steruje edytorem jak osoba przy klawiaturze, nie jest zainstalowany.

Notatki opisują, jak z krótkiego polecenia dojść do efektu, i osobno opisują produkt z czatem, załogą, indeksem projektu i generowaniem zasobów. Produkt zostaje poza zestawem. Zostaje sposób pisania promptu.

## Co zostaje

Sześć krótkich promptów. Długi prompt nie wchodzi. Jeden prompt nie obejmuje całego projektu. Właściciel sposobu pisania zostaje `technical-director`. Właściciel przeniesienia planu do C++ zostaje `unreal-specialist`. Właściciel śladu zostaje `performance-analyst`.

Każdy prompt da się powtórzyć. Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.

Pola promptu:

1. Miejsce. Jeden plik albo jeden wykres, który już jest.
2. Kontekst. Jedno zdanie z `PROJECT_TRUTH.md` albo z pliku, który już jest.
3. Zasada. Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
4. Czasownik. Jeden. Czasownik mówi, co się dzieje.
5. Zakres. Precyzyjny. Poza zakresem prompt się zatrzymuje.
6. Duże zadanie. Podział na punkty. Każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka.

Gdy krok pada:

1. Odczytaj błąd.
2. Napraw ten błąd.
3. Zapamiętaj poprawkę w notatce zespołu (`python tools/team.py note team`).
4. Popraw zapis, który już jest. Nie zakładaj następnego systemu.

Przeniesienie planu do C++:

- Blueprint zostaje nietknięty.
- To, czego nie da się przenieść, jest oznaczone.
- Kompilacja czeka na wybór linii silnika (5.7.4 albo 5.8.4) i na zgodę na skrypt. Zgoda zostaje wyłączona.

Ślad:

- Koszt klatki bierze się z `.utrace`. Prompt „zrób profil” nie ustala budżetu. Domyślne 60 klatek nie jest budżetem projektu.

Potwierdzenie:

- Zmiana czeka na potwierdzenie. Krok przeglądu jest przed zapisem, nie po nim.

the private game:

- P.P. to ta gra. Leży tylko na komputerze użytkownika. Tego projektu nie ma w tym repozytorium. Test na żywo odbywa się tam. Prompt nie dopisuje sektorów, tekstu ani assetów tej gry.

## Co idzie do kubła

Reszta notatek nie wchodzi do zestawu.

- Sterowanie całym edytorem jak osoba przy klawiaturze: każdy panel, każde okno, kliknięcie menu, powtórka po całym projekcie.
- Produkt z czatem głównym, czterema trybami, wzmiankami i indeksem, który raz skanuje projekt.
- Domalowanie fragmentów, których zdjęcie referencyjne nie pokazało, w tym tego, co jest za aparatem.
- Poziom Unreal z jednej sceny Blendera, z niebem, słońcem, kolizją, kamerą i punktem startu, w który można wejść od razu.
- Pakiet zasobów z arkusza sklepu, gotowa siatka, punkt obrotu i poziom pokazowy.
- Postać na manekinie, ubranie, buty, skórka manekina, animacja ataku, uniku i bezczynności, w tym kij i łysy osiłek.
- Pełny system kolizji i zniszczeń budynków i samochodów.
- Generowanie siatek, tekstur, obrazów, efektów, głosu, muzyki i wideo na własnym GPU albo w chmurze. Obraz zostaje w Blenderze 5.2. OpenRouter zostaje poza zestawem.
- Rozdzielacz siatki na kościach, scalenie siatek modułowych i przeniesienie animacji między szkieletami.
- Rusztowanie ekwipunku, widżetów BOH i NPC oraz przeciągania w UMG. Wieloosobowość z tych notatek nie jest mechaniką projektu.
- Maszyna stanów i warstwa animacji „pod postacie”, których ten plik nie nazywa.
- Jeden prompt na cały projekt: materiał, Niagara, Sequencer, drzewo zachowania, tabela i widżet naraz.

To nie zmienia pinu.

## Gotowe prompty agentów

Indeks: [`docs/prompty/INDEX.md`](prompty/INDEX.md) — 200 promptów dla 40 agentów, każdy podpięty pod istniejący skill.
