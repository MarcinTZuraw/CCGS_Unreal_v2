# Prompty agenta `technical-artist`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## technical-artist-01

- **Skill:** `ue-movie-render-graph`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/ue-movie-render-graph/SKILL.md`
- **Kontekst:** Katalog edytora nie jest zainstalowany i nie tworzy materiałów, efektów, postaci, animacji ani dźwięków. Nazwy z jego przykładów nie są treścią projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko flagi i warunki bezokienkowego renderu Movie Render Graph na pinach 5.7.4 i 5.8.4: `-RenderOffScreen`, zakaz `-nullrhi` (na 5.8.4 przerywa MRQ i MRG), `-AllowCommandletRendering`, a przy dźwięku `-muteaudio` zamiast `-nosound`. Poza zakresem jest start renderu bez zgody, włączanie wtyczki MovieRenderPipeline i tworzenie ujęcia.
- **Wejście:** .claude/skills/ue-movie-render-graph/SKILL.md, docs/EDYTOR-POLECENIA.md i project.yaml (puste engine_plugins).
- **Kryterium sukcesu:** Raport zestawia flagi ze skillu z zasadą. Obecność `-nullrhi` albo brak `-RenderOffScreen` jest CONCERNS albo FAIL. Wtyczka nie zostaje włączona. Render nie startuje bez zgody.

### Punkty

1. Wypisz z skillu kroki uruchomienia MRG i wymienione flagi. Kryterium: każda flaga ma cytat albo adnotację, że w skillu jej nie ma.
2. Porównaj je z zasadą `-RenderOffScreen` i zakazem `-nullrhi` na obu pinach. Kryterium: rozjazd jest oznaczony wprost.
3. Oznacz kroki wymagające wtyczki przy pustej liście engine_plugins. Kryterium: te kroki są zablokowane.

## technical-artist-02

- **Skill:** `ue-master-material-authoring`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-master-material-authoring/SKILL.md`
- **Kontekst:** Katalog edytora nie jest zainstalowany i nie tworzy materiałów. Zostają reguły edytora na linii 5.8, bez tworzenia zasobów z tego katalogu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko reguły autorskie materiału nadrzędnego z skillu ue-master-material-authoring na pinach 5.7.4 i 5.8.4. Poza zakresem jest tworzenie materiału, zmiana Content/ i użycie nazw z katalogu edytora jako treści projektu.
- **Wejście:** .claude/skills/ue-master-material-authoring/SKILL.md, docs/EDYTOR-POLECENIA.md i docs/engine-reference/unreal/modules/rendering.md.
- **Kryterium sukcesu:** Lista reguł ma źródło albo NOT SOURCEABLE. Żaden materiał nie powstał. Nazwy przykładów katalogu są oznaczone jako niebędące treścią projektu.

### Punkty

1. Wypisz reguły parametrów, instancji i zakazów ze skillu. Kryterium: każda reguła ma cytat.
2. Oznacz API albo węzły niepotwierdzone na jednym z pinów. Kryterium: nie są polecane do użycia.

## technical-artist-03

- **Skill:** `ue-import-interchange`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/skills/ue-import-interchange/SKILL.md`
- **Kontekst:** Program modelowania to Blender 5.2. OpenRouter nie wchodzi w skład zestawu. Import nie tworzy automatycznie treści projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko różnica ścieżki Interchange opisanej w skillu ue-import-interchange wobec skillu ue-interchange-58, osobno dla pinu 5.7.4 i 5.8.4. Poza zakresem jest import assetu, zapis do Content/ i uruchomienie commandletu bez zgody.
- **Wejście:** .claude/skills/ue-import-interchange/SKILL.md, .claude/skills/ue-interchange-58/SKILL.md i docs/BLENDER-MCP.md jako granica źródła siatki, bez startu importu.
- **Kryterium sukcesu:** Tabela różnic przypisuje kroki do pinu. Kroki tylko dla 5.8 nie są polecone na 5.7.4. Żaden plik nie został zaimportowany.

### Punkty

1. Wypisz kroki obu skilli. Kryterium: każdy krok ma pin albo adnotację „oba”.
2. Oznacz kroki, które startują Interchange albo zapisują Content/. Kryterium: czekają na zgodę i w tym prompcie nie startują.

## technical-artist-04

- **Skill:** `asset-audit`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/asset-audit/SKILL.md`
- **Kontekst:** Treść MetaHuman podlega licencji Epic i nie jest oznaczana jako wlasny_PP. Wtyczki o nieznanej licencji zostają przy licencja_nieznana, tylko do nauki i testów.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko lista kontroli pochodzenia i licencji z skillu asset-audit: wlasny_PP, licencja_nieznana, pochodny_od_producenta, treść MetaHuman. Poza zakresem jest kasowanie assetów, zmiana tagu licencji bez źródła i kopiowanie treści Fab albo MetaHuman jako wlasny_PP.
- **Wejście:** .claude/skills/asset-audit/SKILL.md, docs/ASSET_PROVENANCE.csv albo tools/ASSET_PROVENANCE.md, jeśli plik jest, oraz THIRD_PARTY_NOTICES.md.
- **Kryterium sukcesu:** Lista kontroli ma kryterium dla każdego tagu licencji. MetaHuman nie może dostać tagu wlasny_PP. Ten prompt nic nie kasuje i nie przepisuje licencji.

### Punkty

1. Wypisz pola audytu ze skillu i z rejestru pochodzenia, jeśli istnieje. Kryterium: każde pole ma źródło.
2. Zapisz zakaz tagu wlasny_PP dla treści MetaHuman i zakaz kasowania. Kryterium: oba zakazy są w liście wprost.

## technical-artist-05

- **Skill:** `ue-niagara-vfx`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-niagara-vfx/SKILL.md`
- **Kontekst:** Katalog edytora nie jest zainstalowany i nie tworzy efektów. Nazwy z jego przykładów nie są treścią projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko oznaczenie typów i modułów Niagara w skillu ue-niagara-vfx, które trzeba potwierdzić w dokumentacji pinu albo w nagłówkach silnika; brak potwierdzenia to NOT SOURCEABLE. Poza zakresem jest tworzenie emittera, start Niagara i używanie `-nullrhi` przy podglądzie.
- **Wejście:** .claude/skills/ue-niagara-vfx/SKILL.md, docs/EDYTOR-POLECENIA.md i docs/engine-reference/unreal/deprecated-apis.md.
- **Kryterium sukcesu:** Każdy identyfikator ma POTWIERDZONY albo NOT SOURCEABLE na obu pinach. Żaden emitter nie powstał. Jeśli skill wspomina start bezokienkowy, w raporcie jest `-RenderOffScreen`.

### Punkty

1. Wypisz nazwy typów i modułów ze skillu. Kryterium: lista pochodzi ze skillu, nie z pamięci spoza pliku.
2. Oznacz nazwy bez kotwicy. Kryterium: nie są polecane do użycia w projekcie.
