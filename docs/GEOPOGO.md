# Geopogo OSM City Data Loader

Sprawdzenie z 15 listopada 2026. Geopogo nie jest zainstalowane.

Źródła producenta: [geopogo.ai/unreal](https://geopogo.ai/unreal) i [geopogo.ai/unreal/docs](https://geopogo.ai/unreal/docs). Pin projektu zostaje Unreal Engine 5.8. Luka: [production/gaps/GAP-003-geopogo-kompatybilnosc.md](../production/gaps/GAP-003-geopogo-kompatybilnosc.md).

## Werdykt

Deklaracja producenta to Unreal Engine **5.3 albo 5.7**, Windows 64-bit. Zatwierdzony pin CCGS to **5.8**. W tabeli wymagań nie ma 5.8. Binaria są tylko Win64. Dokumentacja mówi, że Mac i Linux są planowane, a obecna wersja jest skompilowana dla Windows.

Zestaw nie ma pliku `.uproject`. Instrukcja instalacji kopiuje zakupiony zip `OSMLoader` do `YourProject/Plugins/OSMLoader/`. Tego zipa nie ma w bibliotece Fab tego zestawu. Wtyczki nie da się tu zbudować ani uruchomić.

## Co producent deklaruje, a co z tego wynika

| Prośba | Dokumentacja producenta |
|---|---|
| Budynki z OpenStreetMap | Ściany i dachy wytłaczane z tagów OSM. Osobne sloty materiału. |
| Ulice i drogi | Wstęgi dróg, szerokość według typu, skrzyżowania. |
| Parki i tereny zielone | Poligony parków, ogrodów i terenów rekreacyjnych. |
| Rzeki i zbiorniki | Płaskie poligony wody. |
| Teren i dane przestrzenne | Płaszczyzna gruntu na prostokąt zapytania, z wycięciami wody. To nie jest model wysokościowy. |
| Obszar ze współrzędnych albo promienia | Prostokąt (południe, północ, zachód, wschód) albo środek i promień w kilometrach. |
| Tysiące aktorów | Strona produktu podaje ponad 24 000 aktorów. Dokumentacja: przy promieniu 4 km może powstać 50 000–100 000 aktorów. To liczba producenta, nie pomiar tego projektu. |
| UE5 i Windows | Zawężone do 5.3 albo 5.7, Win64. |

Panel edytora: Window → Geopogo OSM City Data Loader. Geometria powstaje w edytorze. Gra paczkowana nie odpytuje sieci. Aktorzy zapisani w poziomie zostają w buildzie. Plugin włącza `ProceduralMeshComponent`.

Dane mapy producent opisuje jako pochodzące od OpenStreetMap i jego współtwórców. Licencji samej wtyczki nie odczytano z karty Fab, więc nie wchodzi do rejestru oprogramowania zewnętrznego.

## Zestaw CCGS

Import nie jest listą ośmiu sektorów i nie jest tekstem kanonu. Pakiet `blender-city-builder` nadal odmawia wymyślonej listy sektorów. Pakiet `world-optimization` nadal wymaga pliku pomiaru, zanim liczba klatek albo aktorów stanie się budżetem.

Dodatek Geopogo do Blendera to inny produkt (wczesny dostęp, Blender 3.x / 4.x). Tego też nie zainstalowano.

UnrealClaude zostaje osobną wtyczką o deklaracji `EngineVersion` 5.7.0. Nie testowano jej razem z Geopogo.
