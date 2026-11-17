# Prompty agenta `security-engineer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## security-engineer-01

- **Skill:** `security-audit`
- **Czasownik:** Przeszukaj
- **Miejsce:** `SECURITY.md`
- **Kontekst:** Wysoka waga obejmuje hooki, które wykonują złośliwe albo nieujawnione polecenia powłoki na maszynie użytkownika, oraz nieujawnione wywołania sieciowe.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko odczyt skryptów w .claude/hooks pod kątem nieudokumentowanych poleceń i wywołań sieciowych, zgodnie z SECURITY.md i skillem security-audit. Poza zakresem jest zmiana hooków, wyłączanie zabezpieczeń, exploity i testowanie obcych hostów.
- **Wejście:** SECURITY.md, katalog .claude/hooks i .claude/skills/security-audit/SKILL.md.
- **Kryterium sukcesu:** Każdy hook ma krótki opis działania i werdykt: udokumentowany, wymaga wyjaśnienia, albo NOT ASSESSED gdy pliku nie da się odczytać. Żaden hook nie został zmieniony. Raport nie zawiera instrukcji ataku.

### Punkty

1. Wypisz pliki z .claude/hooks. Kryterium: lista jest kompletna względem katalogu.
2. Oznacz wywołania sieciowe i polecenia nieopisane w komentarzu albo w SECURITY.md. Kryterium: każdy taki fragment ma ścieżkę i cytat, bez „poprawki” w tym prompcie.

## security-engineer-02

- **Skill:** `security-audit`
- **Czasownik:** Oznacz
- **Miejsce:** `SECURITY.md`
- **Kontekst:** Wysoka waga obejmuje skille albo agentów, które wynoszą zmienne środowiskowe, klucze API albo sekrety.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie w definicjach skilli i agentów miejsc, które czytają zmienne środowiskowe, klucze albo sekrety, albo każą je zapisać do repozytorium. Poza zakresem jest wypisywanie wartości sekretów, kopiowanie kluczy i obchodzenie odmowy dostępu.
- **Wejście:** SECURITY.md, wybrane pliki w .claude/skills i .claude/agents wskazane jako zakres audytu, bez odczytu zawartości tajnych plików użytkownika.
- **Kryterium sukcesu:** Lista trafień cytuje ścieżkę i rodzaj danych, nie wartość sekretu. Werdykt nie zawiera kluczy. Żaden plik tajny nie został skopiowany do raportu.

### Punkty

1. Wyszukaj w definicyjnych plikach zestawu odwołania do kluczy, tokenów i zmiennych środowiskowych. Kryterium: każde trafienie ma ścieżkę, bez wartości sekretu.
2. Oznacz miejsca, które kazałyby zapisać klucz do repozytorium albo do logu. Kryterium: takie miejsca mają status dotyczy i nie są „naprawiane” przez wpisanie przykładu klucza.

## security-engineer-03

- **Skill:** `security-audit`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `SECURITY.md`
- **Kontekst:** Zgłoszeń podatności nie wolno publikować przez publiczne zgłoszenia GitHub. W dokumencie stoi jeszcze miejsce na kontakt, które trzeba uzupełnić przed sprzedażą.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko spójność SECURITY.md: zakaz publicznych issues, oczekiwane czasy odpowiedzi, zakres High i Medium, poza zakresem, oraz czy kontakt jest jeszcze placeholderem. Poza zakresem jest publikacja zgłoszenia, zmiana polityki bez decyzji i testowanie podatności na żywo.
- **Wejście:** SECURITY.md i .claude/skills/security-audit/SKILL.md.
- **Kryterium sukcesu:** Raport cytuje zakaz publicznych issues i oznacza placeholder kontaktu jako lukę dokumentacyjną, nie jako adres. Zakres High i Medium jest streszczony bez dodawania nowych klas ataku.

### Punkty

1. Wypisz ścieżkę zgłoszenia i czasy z dokumentu. Kryterium: każda liczba i zakaz ma cytat.
2. Oznacz niezapełniony kontakt. Kryterium: nie zostaje wymyślony adres ani nie jest zgłoszony publicznie.

## security-engineer-04

- **Skill:** `security-audit`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/security-audit/SKILL.md`
- **Kontekst:** Wieloosobowość z notatek o promptach nie jest mechaniką projektu. CCGS jest lokalnym narzędziem deweloperskim.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko defensywna lista kontroli zapisu, RPC, autorytetu i walidacji wejścia przed ewentualną wieloosobowością, według skillu security-audit. Poza zakresem są procedury ataku, PoC, exploity i testy na systemach niebędących wskazanym projektem użytkownika.
- **Wejście:** .claude/skills/security-audit/SKILL.md, SECURITY.md i docs/engine-reference/unreal/modules/networking.md.
- **Kryterium sukcesu:** Lista ma formę pytania i oczekiwanego stanu. Nie zawiera kroków odtworzenia ataku. Przy braku kodu sieciowego w tym repozytorium zbiorczy werdykt jest NOT ASSESSED.

### Punkty

1. Wypisz kontrole defensywne ze skillu w części zapisu i sieci. Kryterium: każda kontrola ma kryterium sukcesu.
2. Usuń z raportu każdy sformułowany krok ataku, jeśli się pojawił w szkicu. Kryterium: wersja końcowa nie ma procedury exploita.

## security-engineer-05

- **Skill:** `security-audit`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/security/protected-paths.txt`
- **Kontekst:** Granice odpowiedzialności w boundaries.json mówią, czego nie wolno ruszyć samemu. Każda próba, także zatrzymana, trafia na tablicę skutków.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko porównanie list ścieżek chronionych w .claude/security/protected-paths.txt, production/team/protected-paths.txt i reguł w production/team/boundaries.json. Poza zakresem jest zmiana tych list, obchodzenie blokad i edycja chronionych ścieżek.
- **Wejście:** .claude/security/protected-paths.txt, production/team/protected-paths.txt i production/team/boundaries.json.
- **Kryterium sukcesu:** Tabela ścieżek pokazuje: jest w obu listach, tylko w jednej, albo wynika z boundaries.json. Rozjazdy są listą, nie cichą synchronizacją. Żadna chroniona ścieżka nie została zmieniona.

### Punkty

1. Wczytaj obie listy i ścieżki z reguł boundaries.json. Kryterium: źródła są cytowane osobno.
2. Wypisz rozjazdy. Kryterium: każdy rozjazd ma obie strony i nie zostaje „poprawiony” w tym prompcie.
