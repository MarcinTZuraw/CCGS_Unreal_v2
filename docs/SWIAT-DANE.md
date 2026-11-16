# Katalog świata i danych

Sprawdzenie z 15 listopada 2026. Katalog poleceń `cfa` nie jest zainstalowany.

To jeden zrzut CodeFizz Editor Agent: Mutable, roślinność proceduralna, krajobraz, partycja świata, Enhanced Input, zarządzanie zasobami, zasoby danych, właściwości, widżety UMG, tabele danych i krzywe. CodeFizz zostaje poza zestawem. Opis tamtej odmowy: [UNREALMCP.md](UNREALMCP.md). Reguły planu i grafów zostają w [EDYTOR-POLECENIA.md](EDYTOR-POLECENIA.md). Żaden samouczek stąd nie tworzy postaci, drzewa, rzeki, akcji wejścia ani tabeli.

## Co zostaje

Zostają reguły silnika na linii 5.8 (UE 5.8.4). Nie powstaje z nich żaden zasób.

Mutable, właściciel `technical-artist`:

- Obiekt konfigurowalny jest przepisem. Instancja trzyma jedną wartość na parametr i buduje z niej siatkę szkieletową.
- Siatka szkieletowa dochodzi do komponentu łańcuchem czterech węzłów. Piny wyjściowe węzła siatki pojawiają się po ustawieniu siatki. Błędne łącze kończy się błędem.
- Kompilacja idzie od obiektu bazowego na zewnątrz i zamienia graf na parametry. Węzeł parametru bez połączenia z bazą kompiluje się i nie daje parametru.
- Opcje grupy obiektów rozstrzyga kompilacja rodzica. Dwa komponenty o tej samej nazwie kompilują się, a przy budowie postaci kończą się błędem aktualizacji. Ta sama nazwa ich nie scala.
- Polecenia Mutable z tego katalogu wymagają 5.8. Na 5.6 i 5.7 zwracają nazwę wersji i niczego nie zmieniają. Pin jest 5.8, więc bramka wersji się zgadza. Katalog wtyczki nie włącza.

Roślinność proceduralna, właściciel `technical-artist`:

- Zasób roślinności proceduralnej jest grafem PCG. Węzeł roślinności jest węzłem ustawień PCG. Osobnego polecenia dodawania węzła dla roślinności nie ma.
- Właściwości growera bywają warunkowe. Ustawienie właściwości spoza warunku kompiluje się i nic nie robi. Odczyt węzła poprzedza zapis.
- `GrowthCycles` startuje od 1, a 1 daje goły kolec. Długość segmentu zmienia wysokość względem rozgałęzienia.
- Własna tablica profili ładowarki jest lustrem. Pin wyjściowy pojawia się po przypisaniu zasobu i nosi nazwę profilu.
- Eksport liści Nanite jest domyślnie włączony i zapisuje liście jako złożenia, a nie geometrię. Sukces eksportu sprawdza się po liście utworzonych zasobów. Polecenia roślinności z tego katalogu wymagają 5.8 i na 5.6 oraz 5.7 niczego nie zmieniają.

Krajobraz i partycja świata, właściciel `level-designer`:

- Rozmiar krajobrazu jest iloczynem liczby komponentów i kwadratów na komponent. Rozmiar, którego projekt nie udźwignie, jest odrzucany.
- W 5.6 krajobraz powstaje bez warstw edycji, dopóki flaga nie jest ustawiona przed importem. Bez nich pędzel rzeźbienia i krzywe nic nie robią. W 5.7 i 5.8 warstwy edycji są zawsze. Pin jest 5.8.
- Większość poziomu z partycją świata jest niezaładowana. Zwykłe szukanie aktorów nie widzi aktorów strumieniowanych na zewnątrz. Zniknięty aktor bywa tylko zwolniony. Opis aktora, z klasą, granicami i warstwami danych, jest dostępny także wtedy, gdy aktora nie ma w pamięci.
- Aktor ładowany przestrzennie wypływa z pamięci. Aktor zawsze załadowany zostaje. Tryb zawsze załadowany pasuje do małego aktora, który ma zostać. Do licznego zestawu nie pasuje.
- Niezaładowana warstwa danych czasu wykonania w edytorze sprawia, że edycja pomija wszystkich jej aktorów. Przynależność liczy się z opisów, więc niezaładowani aktorzy nadal się liczą.
- HLOD jest tym, co widać tam, gdzie prawdziwi aktorzy nie są załadowani. Łańcuch rodziców między warstwami HLOD daje więcej niż jeden poziom szczegółowości. Typy na linii 5.8 to Instancing, MeshMerge, MeshSimplify, MeshApproximate, Custom i CustomHLODActor. Nieznany typ odpada względem listy, którą ma ten silnik.
- Nazwana siatka środowiska wykonawczego wymaga hasza partycji, który takie siatki ma.
- Konstruktory partycji na 5.7 i 5.8 to HLOD, minimapa, nawigacja, roślinność, siatki spline, oświetlenie statyczne, wirtualna tekstura czasu wykonania i krajobraz. Trwają od minut do godzin i blokują edytor. Przed uruchomieniem jest raport, co konstruktor zrobi.

Wejście, widżety i dane:

- Akcja Enhanced Input ma typ wartości Boolean, Axis1D, Axis2D albo Axis3D. Kontekst mapowania jest osobnym zasobem. Właściciel wzorca zostaje `gameplay-programmer`.
- Komponent UI `UUIComponent` na widżecie jest w tym katalogu tylko dla 5.8. Na 5.6 i 5.7 polecenie zwraca błąd. Właściciel wzorca zostaje `ue-umg-specialist`. Widżet nadal musi być zmienną, zanim zdarzenie powiązane może się do niego odwołać.
- Wiersz tabeli danych jest strukturą z `FTableRowBase` albo strukturą Blueprint. Pusta krzywa typu float, vector albo linear color nie ma kluczy. `EaseCurveLibrary` od 5.7 jest zwykłym zasobem danych, więc linia 5.8 ją obejmuje.
- Przeniesienie albo usunięcie wielu zasobów najpierw sprawdza każdą ścieżkę. Jeden błąd zatrzymuje całą partię i nic nie przenosi. Zasób, do którego coś się odwołuje, zostaje do osobnej zgody.

## Co idzie do kubła

Reszta katalogu nie wchodzi do zestawu i nie jest treścią projektu.

- Wszystkie polecenia `cfa`, w tym generowanie terenu, rzek, liści, światła, nawigacji i konstruktorów partycji.
- Umiejętności AI, które same składają postać, drzewo albo krajobraz.
- Nazwy z przykładów: `CO_Hero`, `SK_Body`, `CO_Jacket`, `CO_Pullover`, `PV_Oak`, `PPD_Oak`, `River_Main`, `FT_Pine`, `SM_Pine`, `WaterZone_Main`, `IA_Jump`, `IA_Move`, `IMC_Default`, `IMC_Vehicle`, `WBP_Menu`, `WBP_HUD`, `DT_Items`, `IronOre`, `CT_Damage`, `C_Speed`, `HLOD_Far`, `DL_Vegetation`.

To nie zmienia pinu. Nie dopisuje sektorów, geografii ani tekstu świata.
