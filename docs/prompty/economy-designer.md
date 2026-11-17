---
licence: wlasny_PP
agent: economy-designer
zrodlo: wlasny_PP
---

# Prompty agenta `economy-designer`

Pięć krótkich, powtarzalnych promptów. Jeden prompt nie obejmuje całego projektu.
Każdy prompt jest podpięty pod jeden istniejący skill (wszystkie skille są w katalogu CCGS).
Kolejna iteracja zmienia jeden czasownik albo jeden zakres. Efekt ma zgadzać się
z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu. Zmiana czeka na potwierdzenie;
krok przeglądu jest przed zapisem, nie po nim.

## P-economy-designer-01 — Poszukiwanie odchyleń w istniejących wzorach ekonomii

- **Agent:** `economy-designer`
- **Skill:** `balance-check` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejące wzory, tabele albo dane ekonomii, progresji albo nagród, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący plik wzorów albo tabel, na przykład `design/registry/entities.yaml`, jeśli to on został wskazany.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Wskaż
- **Zakres:** Tylko wskazany zestaw liczb: odchylenia, martwe końce, dominujące strategie, nierównowaga źródła i ujścia. Poza zakresem: nowa waluta, nowa tabela łupów, zmiana wszystkich systemów, implementacja.
- **Kryterium:** Raport wskazuje konkretne istniejące wartości i powód odchylenia. Żadna liczba nie zostaje zmieniona w tym przebiegu.
- **Duże zadanie:**
  1. Spisz istniejące źródła, ujścia i wartości ze wskazanego pliku. **Kryterium punktu:** Każda wartość ma miejsce w pliku. Brak wzoru jest jawny.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Wskaż odchylenia, martwe końce albo dominujące ścieżki wyłącznie na podstawie tych liczb. **Kryterium punktu:** Każdy zarzut cytuje wartość źródłową. Brak domysłów spoza pliku.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zaproponuj pytania do korekty, bez wpisywania nowych liczb do pliku. **Kryterium punktu:** Plik danych zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-economy-designer-02 — Ustalenie zmian ekonomii dla jednego wydarzenia na żywo

- **Agent:** `economy-designer`
- **Skill:** `team-live-ops` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący opis jednego sezonu albo wydarzenia oraz istniejące wzory albo tabele nagród, wskazane w zadaniu.
- **Miejsce:** Wskazany w zadaniu istniejący opis wydarzenia oraz istniejący plik nagród.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Zestaw
- **Zakres:** Tylko nagrody i źródła wskazanego wydarzenia wobec istniejącej ekonomii. Poza zakresem: komunikacja społeczności, cały kalendarz, nowa waluta, implementacja eventów.
- **Kryterium:** Zestawienie pokazuje, które istniejące nagrody wydarzenia wchodzą w istniejącą ekonomikę i gdzie brakuje liczby. Nic nie zostaje dodane do tabeli bez potwierdzenia.
- **Duże zadanie:**
  1. Wypisz nagrody i źródła z opisu wydarzenia. **Kryterium punktu:** Lista pochodzi z opisu wydarzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Zestaw je z istniejącymi wzorami ekonomii. **Kryterium punktu:** Każda nagroda ma stan: wpasowuje się / brakuje wzoru / sprzeczna, ze źródłem.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz wnioski dla zespołu live-ops, bez zmiany tabel i bez publikacji. **Kryterium punktu:** Tabele zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.

## P-economy-designer-03 — Sprawdzenie źródeł i ujść jednej istniejącej waluty

- **Agent:** `economy-designer`
- **Skill:** `ue-designops-source-sink` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący model źródeł i ujść albo istniejąca sekcja ekonomii, wskazana w zadaniu, plus nazwy walut już obecne w tym pliku.
- **Miejsce:** Wskazany w zadaniu istniejący plik modelu źródeł i ujść albo GDD ekonomii.
- **Kontekst:** Efekt ma zgadzać się z `PROJECT_TRUTH.md`. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Spisz
- **Zakres:** Tylko wskazany model: źródła (faucety), ujścia i okno już zapisane dla walut, które już istnieją. Poza zakresem: nowa waluta (`ue-designops-currency`), nowe wiersze łupów (`ue-designops-loot-datatables`), tor battle passu, kod.
- **Kryterium:** Raport kończy się linią `CCGS_DESIGNOPS SINK` albo jawnym brakiem danych. Waluta tylko ze źródłem albo tylko z ujściem jest luką, chyba że dokument już zapisuje wyjątek. Plik nie jest nadpisywany.
- **Duże zadanie:**
  1. Wypisz z pliku istniejące waluty oraz ich już nazwane źródła, ujścia i okno. **Kryterium punktu:** Wypis jest zakorzeniony w pliku. Brak nowej waluty.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Oznacz waluty zbilansowane, tylko ze źródłem albo tylko z ujściem, zgodnie ze skillem. **Kryterium punktu:** Wyjątek liczy się wyłącznie gdy jest już zapisany. Żadna stawka nie zostaje wymyślona.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_DESIGNOPS SINK` do przeglądu, bez edycji tabel i bez nowych wierszy łupów. **Kryterium punktu:** Plik modelu zostaje nietknięty do potwierdzenia.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
## P-economy-designer-04 — Sprawdzenie tabeli łupów w DataTable albo CurveTable

- **Agent:** `economy-designer`
- **Skill:** `ue-designops-loot-datatables` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Istniejący asset `UDataTable` (oraz opcjonalnie `UCurveTable`) z łupami albo wagami, wskazany w zadaniu, plus wymagane nazwy wierszy.
- **Miejsce:** Wskazany w zadaniu istniejący asset tabeli łupów albo rejestr wskazujący tę tabelę.
- **Kontekst:** `PROJECT_TRUTH.md` w katalogu zestawu jest jedyną zatwierdzoną wersją stanu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Sprawdź
- **Zakres:** Tylko wskazana tabela: `UDataTable::FindRow` / `GetRowNames` oraz, jeśli jest krzywa, `UCurveTable::FindCurve` i `FCurveTableRowHandle::Eval`. Poza zakresem: nowy wiersz, nowy podsystem łupów, cały gatunek RPG, questy, walka.
- **Kryterium:** Raport kończy się linią `CCGS_DESIGNOPS LOOT`. Każdy wymagany wiersz ma niepuste `FindRow`. `FindSimpleCurve` nie jest używane, gdy `ECurveTableMode` to `RichCurves`. Żaden nowy przedmiot nie zostaje dodany.
- **Duże zadanie:**
  1. Spisz nazwy wierszy wskazanej `UDataTable` przez `GetRowNames` albo z istniejącego zapisu tabeli. **Kryterium punktu:** Lista pochodzi z assetu albo z zapisu. Brak nowej nazwy.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Sprawdź każdy wymagany wiersz przez `FindRow`. Jeśli jest krzywa, zapisz `ECurveTableMode` i nie używaj `FindSimpleCurve` na `RichCurves`. **Kryterium punktu:** Brakujący wymagany wiersz jest jawną luką. Typy pochodzą ze skilla.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz linię `CCGS_DESIGNOPS LOOT`, bez edycji tabeli i bez wymyślania podsystemu łupów. **Kryterium punktu:** Plik i asset zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
## P-economy-designer-05 — Porównanie ekonomii w dwóch wskazanych dokumentach

- **Agent:** `economy-designer`
- **Skill:** `review-all-gdds` (żywy)
- **Licencja:** wlasny_PP
- **Silnik:** 5.7.4 i 5.8.4
- **Wejście:** Dokładnie dwa istniejące dokumenty, które opisują nagrody, koszty albo walutę, wskazane w zadaniu.
- **Miejsce:** Dwa wskazane w zadaniu istniejące pliki.
- **Kontekst:** Jeden prompt nie obejmuje całego projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Czasownik:** Porównaj
- **Zakres:** Tylko sprzeczności ekonomiczne między tymi dwoma dokumentami. Poza zakresem: reszta GDD, fabuła, implementacja, nowa waluta.
- **Kryterium:** Raport cytuje pary zdań albo liczb, które się wykluczają albo dublują źródło i ujście. Brak sprzeczności też jest wynikiem.
- **Duże zadanie:**
  1. Wypisz z obu plików zdania i liczby o nagrodach, kosztach i walucie. **Kryterium punktu:** Każda pozycja ma miejsce w jednym z dwóch plików.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  2. Porównaj pary i oznacz zgodność, dublowanie albo sprzeczność. **Kryterium punktu:** Sprzeczność wymaga dwóch źródeł.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
  3. Zapisz raport bez edycji dokumentów. **Kryterium punktu:** Oba pliki zostają nietknięte.
     Nieudany punkt startuje od nowa. Następny punkt czeka.
