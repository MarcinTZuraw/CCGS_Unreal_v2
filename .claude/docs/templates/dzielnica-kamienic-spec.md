# Dzielnica kamienic — specyfikacja parametryczna A/B/C/D + generator budynków

> **Status:** SPEC ROBOCZA 2026-10-23 — wymaga sign-off (§13). Cel: UE 5.7.4 i 5.8.4.
> **Narzędzie:** `tools/district_gen.py` (offline, deterministyczne, bez zależności) + testy `tools/test_district_gen.py`.
> **Hierarchia źródeł:** (1) kanon projektu — `Docs/Generator_Dzielnicy.md` §1/§1a (dalej **G**), `Docs/Lokacje.md` (**L**), `Docs/ArtDirection/KAMIENICE_TYP_D/kamienica_d_spec.md` (**DS**), wszystko tylko do odczytu; (2) pliki `_POPRAWIONE` + `RAPORT_DZIELNICA.txt` (**R**); (3) opis właściciela projektu z 2026-10-23 (**O**); (4) dane z sieci — oznaczone **„z sieci”** + URL, wyłącznie wymiary/realia, nigdy fabuła. Przy konflikcie wygrywa kanon/właściciel; sieć tylko wypełnia luki.
> **Zakres generatora (zmiana 2026-10-23):** generator **NIE tworzy ulic**. Mapę/działki dostarcza właściciel projektu. Generator tworzy **240 definicji budynków** do osadzenia na działkach.
> Referencja stylu: Przedmieście Oławskie / Ołbin / Nadodrze — **tylko styl**, nie lokalizacja. Prywatne wspomnienia nie są kanonem.

## Zasada wypełniania
Wypełniaj pole po polu. Puste/nieznane pole = pytanie przez `python tools/ask.py` (nie zgaduj). Nie wymyślaj fabuły ani lore. Każda wartość ma źródło: `G:linia`, `DS:linia`, `O` (opis 2026-10-23), `z sieci (URL)` albo **ZAŁOŻENIE — do potwierdzenia przez właściciela projektu**.

## 1. Charakter dzielnicy (podsumowanie opisu O)
- Zwarte, ciągłe pierzeje; przeważnie 4-kondygnacyjne kamienice poniemieckie ok. 1880–1914; style: neobarok, neorenesans, secesja (kanon G:44: A secesja/barok, B klasycyzm/renesans, C surowa cegła, D eklektyzm).
- Detal: gzymsy, fryzy, pilastry, kolumny, ornament roślinny, płaskorzeźby, detale odlewane; w bogatszych domach kute secesyjne balkony.
- Okna ok. 2 m wysokości, 7–8 na piętro, regularnie; **nieparzysta liczba okien ⇒ jedno mieszkanie mniejsze** (`smaller_flat`). Parapet wewnętrzny 1,0 m (G:39).
- Studnie podwórzowe zamknięte wewnątrz kwartałów; szybko rosnące drzewa (kasztanowce, klony; w bogatszych: dęby, jesiony, graby); w podwórzach warsztaty i małe fabryczki (G:110-111); kilka wysokich, szerokich bram wjazdowych do wnętrza kwartału; wewnętrzne uliczki równoległe do głównych.
- Strychy i piwnice na całym obrysie; piwnice z nieotynkowanej czerwonej cegły, stropy Kleina.
- Stan: zniszczenia II wojny, ślady po kulach, odpadający brudny tynk, zacieki, odsłonięta czerwona cegła; paleta stonowana.
- Stylistyka miasta: „po-PRL-owska Polska”; **bazowo 1990**, **wariant dekoracji 1995–2000** — ZAŁOŻENIE — do potwierdzenia (kanon L:11-12 mówi o akcji ok. 2000, R pyt. 11).

## 2. Matryca wymiarów — dwa profile w generatorze
Generator ma profil **`kanon`** (domyślny, = G §1a LOCK + DS) i profil **`opis_2026_10_23`** (= tabela O). Konflikty — §11.

| Parametr | A (bogata, ulica główna) | B (średnia, boczna) | C (oficyna, podwórze) | D (narożna, skrzyżowanie) |
|---|---|---|---|---|
| Front — kanon | 11 m (7 okien) / 14 m (8 okien) G:31 | 12 m G:31 | 10 m G:31 | P 16,1 m (10 osi × 1,61) + 1 oś narożna 1,60 + L 20,7 m (12 osi × 1,725) — **10+1+12** [reguła 2026-10-23 rew. 2; DS 16,1/20,7 m przywrócone; 6–12 okien/skrzydło] |
| Front — O | 20 m | 14 m | 10 m | skrzydło 12–20 m (= liczba okien × oś 1,40–1,80; maks. 12 × 1,80 = 21,6 m), **6–12 okien/skrzydło** + okno narożne |
| Głębokość — kanon / O | **16–18 m** (zakres, losowo) | **14–16 m** | **12–14 m** | min. 5,0 + 3,0 + 5,0 = 13,0 m w świetle + ściany 0,55 / 0,45 = **14,0 m**; naroże A 16–18 m, B 14–16 m [reguła 2026-10-23 rew. 2: od 12 m (C) do 18 m (A) — podział zakresów ZAŁOŻENIE] |
| Kondygnacja (w świetle) | 3,4 m (parter sklep 3,4 m) | 3,2 m | 3,0 m (O proza: 3,20 → tabela 3,0 wygrywa) | 3,4 m |
| Kondygnacji nadziemnych — kanon | parter + 4 (G:33) | parter wysoki + 3 (razem 4×3,2) | 3 | 4 (P0–P3) |
| Kondygnacji — O | 4 | 4 | 4 | 4 |
| Strop | 0,40 m (G:46) / O 0,50 m | 0,40 / 0,50 | 0,40 / 0,50 | 0,45 m (DS:68) |
| Strych | 2,2 m | 2,2 m | 2,2 m | 2,6 m, dach płaski (DS:69) |
| Piwnica (w świetle) | kanon 2,0 m; O: poz. −1 2,2 m + poz. −2 2,2 m | 2,0 / O 2,2 | 2,0 / O 2,2 | 2,0 m + Klein 0,45 m, fundament ~130 cm |
| Suterena | — | 2,2 m (pod wysokim parterem) | — | — |
| Wysoki parter | — | +2,0 m nad chodnikiem | — | — |
| Okno (wys × szer) | **2,20 × 1,15 m** | **2,03 × 1,08 m** (ZAŁOŻENIE — środek A/C) | **1,85 × 1,00 m** (oficyny robotnicze) | wg `corner_class`: naroże A 2,20 × 1,15, naroże B 2,03 × 1,08 [reguła 2026-10-23: większy otwór = bogatsza klasa] |
| Okien / piętro | 7–8 (O 20 m → 12) | 7 (O: 7–8) | **na mieszkanie:** frontowe 4 lub 3 + tylne 3 (klatka) = 6–7 przy 10 m (oś 1,43–1,67); płytka: 3 + 3 | **6–12 + 1 + 6–12** (potwierdzone 2026-10-23); kanon 10 + 1 + 12; maks. parametr `--max-win-per-wing` (dom. 12) |
| Mieszkań / piętro | 2 | 2 | 4 | P1–P3: 3 (kanon); O: do 5 |
| Ściana zewn. | 0,40 m | 0,40 m | 0,40 m | front 0,55 / tył 0,45 m |
| Balkony | 2 (ulica + podwórze) | czasem | — | narożne reprezentacyjne |
| Parter | sklep, witryny 5–6 okien | wysoki parter, usługi/suterena | mieszkania, wejście z podwórza po 1–2 stopniach granitowych | sklep (G: 7 witryn) + mieszkanie, brama od bocznej |

**Wysokość całkowita (reguła O):** piwnice wyłączone; `wys = [wysoki parter] + Σ kondygnacji + Σ stropów (po jednym nad każdą kondygnacją) + strych + dach`. Dach nad strychem = parametr `ROOF_EXTRA` (domyślnie 0,0 m — PYTANIE OTWARTE nr 1, „kalenica 5 m” w A).
Wyniki profilu `kanon`: A **21,2 m**, B **18,6 m**, C **12,4 m**, D **18,0 m**.

### 2a. Uzupełnienia z sieci (z sieci — kanon/właściciel wygrywa przy konflikcie)
| Wartość | Użycie | Źródło |
|---|---|---|
| Typowa wrocławska kamienica czynszowa: 4 kondygnacje, długa wąska działka, **dach pulpitowy**, oficyny, „pokój berliński” na styku oficyn | `roof="pulpitowy"` dla A/B/C | z sieci: https://www.funduszeunijne.gov.pl/media/95397/3_wr_o_kamienicache-book.pdf |
| Min. przejazd bramny (Berlin, ta sama epoka): **2,30 m szer. × 2,80 m wys.**; kanon 3,5 × 4,0 m wygrywa — 2,30×2,80 tylko jako dolna granica wariantów | walidacja bramy | z sieci: https://www.berliner-mieterverein.de/magazin/online/mm1211/121114.htm |
| Min. podwórze: 5,34 × 5,34 m (do 1887), od 1887 **60 m², bok ≥ 6 m**, od 1892 **80 m²**; wysokość do gzymsu max 22 m | min. studnia podwórza (dla mapy), limit wysokości | z sieci: https://bildraum-f.com/fassade ; https://www.berliner-mieterverein.de/magazin/online/mm1211/121114.htm ; https://www.schadenprisma.de/wp-content/uploads/sp_1980_2_3.pdf |
| Wykusze: wysięg do 1,30 m, do 1/3 szerokości domu (od 1. piętra) | kit: moduł wykusza A/D | z sieci: https://www.berliner-mieterverein.de/magazin/online/mm1211/121114.htm |
| Balkon kamienicy z przełomu XIX/XX w. (Wrocław, Traugutta): płyta Kleina na dwuteownikach I160, grubość ~26 cm, pow. ~5,2 m² | kit: moduł balkonu (grubość płyty 0,26 m; głębokość ≈1,0–1,3 m — ZAŁOŻENIE z 5,2 m²) | z sieci: http://www.zarzadca.wroc.pl/index.php/component/attachments/download/319 |
| Balustrada: dawna norma ~1,0 m, dziś min. 1,10 m (wielorodzinne) | balustrady balkonów 1,10–1,20 m (R) | z sieci (za R): https://s2w.hbz-nrw.de/download/pdf/6971094.pdf ; https://lexlege.pl/tech-war-budynkow/paragraf-298/ |
| Spocznik ≥ szerokość biegu (bieg 110 cm → podest 120 cm) | klatki | z sieci (za R): https://digital.ub.uni-paderborn.de/download/pdf/8038463.pdf |
| Tramwaj Wrocław: **rozstaw 1435 mm**, 600 V DC; tabor lat 90.: Konstal 105Na | tory/trakcja w kicie ulicy | z sieci: https://pl.wikipedia.org/wiki/Tramwaje_we_Wroc%C5%82awiu ; https://www.urbanrail.net/eu/pl/wroc/wroclaw.htm |
| Latarnie we Wrocławiu lat 90.: oprawy rtęciowe/sodowe ORZ-1, ORZ-3 („trumienka”), OURW-250, OUR-125, „łyżki”, ELGO Strada; świetlówkowe OUSF dotrwały do 1994; od 1999 pojawiają się nowe oprawy (np. SGS 203/204) | warianty latarni 1990 / 1995–2000 | z sieci: http://www.lighting-gallery.pl/viewtopic.php?f=36&t=246 ; https://www.lighting-gallery.net/gallery/displayimage.php?album=2822&pid=207030&pos=3173 |
| Jezdnia: arteria 12 m, boczna 6 m, chodniki 1 m × 2 | KANON (G:24, G:54) — nie sieć | G |

### 2b. Odniesienie stylowe — skrzyżowanie ul. Więckowskiego / ul. Kościuszki, Wrocław (Przedmieście Oławskie) (z sieci, 2026-10-23; TYLKO odniesienie stylu, kanon/właściciel wygrywa)

| Ustalenie | Źródło |
|---|---|
| ul. Więckowskiego (d. Königgrätzer Straße) wytyczona 1875 przez kupców Kaima i Schlesingera, przekazana miastu 13.05.1878, przedłużona do Brzeskiej ok. 1890; pierwsze budynki 1884–89, w 1903 ponad 30 budynków (za R. Eysymontt, *Leksykon architektury Wrocławia*) | https://www.wroclaw.pl/dla-mieszkanca/wieckowskiewgo-4-5-kaminice-po-remoncie-zdjecia ; https://fotopolska.eu/Wroclaw/u150380,ul_Wieckowskiego_Stanislawa.html |
| Styl ulicy: historyzm/eklektyzm lat 1880–1900; nr 3–5 (proj. Heinrich Hubrich) — boniowane trzy dolne kondygnacje, skromne naczółki okien | jw. (wroclaw.pl) |
| Naroże Kościuszki 169 / Więckowskiego 18: kamienica narożna, w parterze sklep mięsny (zdj. 1981), przejazd bramny, podwórze-studnia; później Ognisko Wychowawcze nr 5 | https://polska-org.pl/518323,Wroclaw,Kamienica_nr_18_169.html ; https://fotopolska.eu/Wroclaw/b15227,Kosciuszki_169_-_Wieckowskiego_18.html |
| Naroże Więckowskiego 19 / Kościuszki 167: w parterze dawny „Bar Wrocławski” (zdj. 1959, 1983), przedwojenny malowany szyld „Likörfabrik Spirituosen” | https://polska-org.pl/518293,Wroclaw,Kamienica_nr_19.html |
| Zniszczenia 1945: odcinek Traugutta–Kościuszki uszkodzony (m.in. nr 17 przy narożu Kościuszki — odbudowa w latach 90.); odcinek Kościuszki–Brzeska zachowany; Przedmieście Oławskie zniszczone w ok. 60% | fotopolska (jw.); https://pl.wikipedia.org/wiki/Przedmie%C5%9Bcie_O%C5%82awskie |
| Porównawczo (inny odcinek ul. Kościuszki): nr 49/51 — neobarok/secesja, proj. 1900 Joseph Wittcke | https://wroclawskie-kamienice.pl/index.php/2013/03/04/ul-kosciuszki-49-51/ |
| **NIEZWERYFIKOWANE:** liczba kondygnacji, liczba osi okien i daty budowy obu kamienic narożnych nie występują w tekstach źródeł — widoczne tylko na zdjęciach; typowo 4–5 kondygnacji (parter + 3–4) — do sprawdzenia na zdjęciach przez właściciela projektu | — |
| **Trzy narożniki skrzyżowania** (wg właściciela projektu: 1 od strony Traugutta, 2 od strony Brzeskiej). Od strony Brzeskiej (odcinek Kościuszki–Brzeska, niezniszczony): **Więckowskiego 18 / Kościuszki 169** oraz **Więckowskiego 19 / Kościuszki 167** (wiersze wyżej). Sąsiednia Kościuszki 171 (d. Neue Tauentzienstraße 49, restauracja F. Zimmera 1909) to kamienica przyległa, nie narożna | https://polska-org.pl/5831072,foto.html ; https://fotopolska.eu/Wroclaw/b15227,Kosciuszki_169_-_Wieckowskiego_18.html |
| **Trzeci narożnik (strona Traugutta): Więckowskiego 17, róg Kościuszki** — zniszczony w 1945, zabudowa uzupełniona w latach 90. (budynek współczesny, nie historyczna kamienica). Numer od ul. Kościuszki — NIEPOTWIERDZONY. Że to właśnie ten narożnik ma na myśli właściciel projektu — NIEPOTWIERDZONE | https://fotopolska.eu/853829,wroclaw-ul-wieckowskiego-stanislawa-kosciuszki-169-wieckowskiego-18,zdjecie.html ; https://polska-org.pl/5321137,foto.html?idEntity=516657 |

## 3. Reguły modułu elewacji
- **Rytm okien [reguła 2026-10-23 rew. 2, oba profile, wszystkie elewacje]:** otwór ~**1,00 m**; oś **NIE jest stała** — **1,40–1,80 m**, dobierana tak, by n okien równo wypełniło szerokość działki / skrzydła: oś = szerokość / n, filar = oś − otwór (**0,40–0,80 m**), pola skrajne = filar / 2 (bez dużych pól). Wybór n: osie mieszczące się w 1,40–1,80; preferencja zakresu okien profilu, potem oś najbliższa 1,60 m (`choose_windows`, `WINDOW_RHYTHM`, `rhythm_ok`; pole `facade`, D: `facade.main` / `facade.side`). Zastępuje stały rytm 1,60/1,00/0,60.
- Okna na piętro: kanon A 11 m → 7 (oś 1,57), 14 m → 8 (oś 1,75); B 12 m → 7 (1,71); C 10 m → 6 (1,67); O A 20 m → 12 (1,67). D: **6–12 okien na skrzydło** [potwierdzone przez właściciela projektu 2026-10-23]; długość skrzydła = liczba okien × oś 1,40–1,80 m (skrzydło skracane do ≤ 12 × 1,80 = 21,6 m), okna = `choose_windows(skrzydło, 6, 12)`; kanon 10+1+12 (16,1 m → oś 1,61; 20,7 m → oś 1,725). `MIN_WIN_PER_WING = 6`, `MAX_WIN_PER_WING = 12` (maks. także parametr `generate()` / CLI `--max-win-per-wing`, zapisany w danych); walidator odrzuca < 6 i > 12.
- Filar międzyokienny = oś − szerokość otworu klasy, **≥ 0,25 m** (`MIN_PIER`, walidator); gdy filar wyszedłby węższy — mniej okien (`rhythm_counts`). Zakresy przy osi 1,40–1,80: A 0,25–0,65, B 0,32–0,72, C 0,40–0,80 m. Pola elewacji: `opening_w`, `opening_h` (`WINDOW_SIZE`; walidator sprawdza zgodność z klasą / `corner_class`).
- **Oficyny C — okna liczone na mieszkanie [reguła 2026-10-23]:** segment klatki = mieszkanie od frontu **4 lub 3 okna** + mieszkanie tylne **3 okna** (bo klatka) (`flat_windows`, `C_REAR_WINDOWS`). Udział mieszkań 4-okiennych rośnie z zamożnością kamienicy frontowej właściciela (`parent_class`: A → p = 0,75, B → 0,35 — ZAŁOŻENIE; proporcja A:B jak 60:84). **Oficyna płytka** (`shallow`, np. ul. Traugutta; p = 0,30 — ZAŁOŻENIE): od frontu tylko 3 okna, głębokość 12,0 m. Oś = front / liczba okien w 1,40–1,80 m (10 m: 6 okien → 1,67, 7 okien → 1,43), otwór 1,85 × 1,00. Walidator: tylne = 3, frontowe ∈ {3, 4}, płytka → 3, suma = okna/piętro. Zakres `win_per_floor` C (4–5) przestaje obowiązywać.
- **Kamienica narożna (D) — układ mieszkania w przekroju skrzydła** [reguła 2026-10-23]: pokój od podwórza **5,0 m** | korytarz **~3,0 m** | pokój od ulicy **5,0 m** (`CORNER_FLAT_LAYOUT`, pole `flat_layout`); 13,0 m + ściany (0,55 + 0,45) = **14,0 m** to **minimalna** głębokość (`depth_min`).
- **Narożniki — standard [reguła 2026-10-23 rew. 2]:** ~**80% w standardzie A** (`corner_class`; 240 bud. → 19 A + 5 B), reszta B. Naroże A: **4–5 kondygnacji** (parter + 3–4), często wyższe od sąsiadów (B/C mają 4); naroże B: 4. Opcjonalny akcent narożny: `raised_corner` + `corner_accent` {type: wieżyczka z hełmem / kopuła / attyka podwyższona / wykusz narożny z hełmem, extra_h 2,5–6,0 m}, prawdopodobieństwo A 0,70, B 0,20; `height_with_accent`. Liczności klas A/B/C/D bez zmian.
- **Ranga klas [reguła 2026-10-23]:** D (narożna) to **najbogatsza** klasa dzielnicy: D > A > B > C. Okna D wyłącznie w rozmiarze A (naroże A, 2,20 × 1,15 m) lub B (naroże B, 2,03 × 1,08 m) — **nigdy C** (walidator: `corner_class` ∈ {A, B}).
- Nieparzysta liczba okien ⇒ `smaller_flat = true`.
- Kondygnacje powtarzalne; parter A — witryny sklepowe (O: duże przeszklone, wys. 3,4 m); B — okna parteru +2,0 m, okienka suteren przy chodniku.
- Gzyms koronujący, fryz podokapowy, pilastry co 2–3 osie (A/D), boniowanie parteru (A/B) — kit modułowy.

## 4. Bramy, klatki, podwórza
- **Brama przejazdowa (podwórkowa):** 3,5 × 4,0 m, co **3. budynek A/B** (G:88, G:106-107). Generator: `gate_passage`.
- **Drzwi/brama frontowa klatki** [LOCK 2026-10-23, G:90]: otwór **do 280 cm**, dwa skrzydła po **2 × 1 m** (wys × szer), nad skrzydłami naświetle. A: posadzka bramy mozaikowa (O).
- **Klatka A:** szeroka, wysoka, piwnica→strych; świetlik na całą szerokość i długość klatki z **przeszkloną piramidą** [LOCK G:92]; ściana–poręcz **do 120 cm** [LOCK 2026-10-23].
- **Klatka B:** standard; **C:** wąska, piwnica→strych (szerokość biegu — PYTANIE OTWARTE nr 6; skrypt typu C: 1,1 m); **D:** zabiegowa po łuku, prawoskrętna, bieg 110 cm, ściana–poręcz 150 cm, poręcz 140 cm (DS:7).
- **Podwórze/studnia:** zamknięte w kwartale; kanon algorytmu: oficyny C cofnięte 15 m od lica (G:108); min. powierzchnia z sieci — §2a. Drzewa: A dąb/jesion/grab/kasztanowiec/klon; B kasztanowiec/klon/grab; C kasztanowiec/klon.

## 5. Piwnice i strychy
- Na całym obrysie budynku. Piwnice: nieotynkowana czerwona cegła, stropy Kleina, warstwa **niezniszczalna** (G:70-77, DS §8). A — 2 poziomy wg O (ZAŁOŻENIE), kanon 1 poziom 2,0 m. Przejścia „z bramy do bramy” (L:40) — tylko gdy mapa je przewiduje.
- Strych: 2,2 m (A/B/C), D 2,6 m, bez podziału na mieszkania.

## 6. Zużycie / patyna (stan 1990)
Tagi `wear` (2–4 na budynek): `slady_kul`, `odpadajacy_tynk`, `zacieki`, `odsloniela_cegla`, `brud`. Reguły: zacieki pod parapetami i gzymsami; ubytki tynku na parterze i narożach; ślady kul skupione przy narożnikach D i bramach; odsłonięta cegła częściej w C. Stany destrukcji 0–3 wg G:70-77.

## 7. Paleta — PROPOZYCJA (do zatwierdzenia przez art-director)
| Nazwa | HEX |
|---|---|
| Szary tynk | `#8E8B84` |
| Ciemny szary (brud) | `#5E5B55` |
| Zgaszony beż | `#B8A98C` |
| Brudna żółć | `#B59A5B` |
| Ochra spłowiała | `#A58A5A` |
| Czerwona cegła | `#8A4B38` |
| Cegła piwnic (wilgoć) | `#6B3B2E` |
| Zaciek wilgoci | `#4A4740` |
| Stolarka (brąz) | `#4E3B2C` |
| Blacha/rynny | `#6F7370` |

## 8. Ulica i wyposażenie (dla kitu dressingu; ulice z mapy właściciela)
Jezdnia arteria 12 m / boczna 6 m, chodniki 1 m × 2 (G). Bruk kamienny/kostka na bocznych, asfalt łatany na arteriach — ZAŁOŻENIE. Tory 1435 mm z trakcją (z sieci). Latarnie wg §2a. Znaki drogowe wzorów z lat 90. (PL) — wybór konkretnych tablic: PYTANIE OTWARTE nr 9. Ławki, kosze, kioski „Ruchu” (z LISTY POI), trzepaki i śmietniki w podwórzach, samochody z epoki (wybór modeli — PYTANIE OTWARTE nr 9). Parki, skwery, otoczenie budynków specjalnych — wg mapy.

## 9. Warianty epoki
- **1990 (bazowy):** szyldy malowane, oprawy rtęciowe/świetlówkowe, mało reklam.
- **1995–2000 (dressing):** nowsze oprawy sodowe, szyldy podświetlane, anteny satelitarne, plastikowe okna punktowo, reklamy wielkoformatowe. Pole `era_variant` w generatorze. Szczegóły — PYTANIE OTWARTE nr 9.

## 10. Implementacja UE (5.7.4 / 5.8.4)
- **Wejście:** `production/dzielnica_out/district_buildings.json` (+ CSV jako DataTable). Działki z mapy właściciela → `--plots plik.json` (format: `tools/district_plots_example.json` — **DANE PRZYKŁADOWE**). Wymagane dokładnie 240 działek; klasa z działki: `corner`→D, `courtyard`→C, `street_type=main`→A, `side`→B.
- **PCG:** graf `PCG_Kamienica_<Klasa>`: DataTable → punkty osi okien → Static Mesh Spawner modułów; podgraf `PCG_Podworze` (drzewa, warsztaty, śmietniki) z `courtyard_trees`; podgraf `PCG_Dressing_<Era>`.
- **Nazewnictwo kitu:** `SM_KAM_<Klasa>_<Element>_<Wariant>` (np. `SM_KAM_A_OknoPietro_01`, `SM_KAM_B_Suterena_01`, `SM_KAM_D_OknoNarozne_01`, `SM_KAM_X_Gzyms_01`), materiały `MI_KAM_<Tynk|Cegla>_<Kolor>_<Zuzycie>`, decale `DI_KAM_<Zaciek|Kule|Tynk>`.
- **Nanite:** wszystkie moduły elewacji i detal sztukatorski; szkło i elementy z maską — bez Nanite lub z Nanite Masked wg testu wydajności.
- **ISM/HISM:** powtarzalne moduły (okna, filary, gzymsy) jako instancje PCG; drzewa i dressing jako HISM.
- **World Partition:** komórki zgodnie z mapą; HLOD dla pierzei.
- **Data Layers:** `DL_Era_1990` (bazowy, zawsze), `DL_Era_1995_2000` (dressing), `DL_Destrukcja_<0-3>`.
- **D:** osobny asset hero REF-D01 (DS §9), nie lustro A; 4 warianty lustrzane (`mirror`).
- Bez Blendera/Unreala/buildów w tym zadaniu — spec i dane tylko.

## 11. Niespójności i rozstrzygnięcia
| # | Niespójność | Rozstrzygnięcie |
|---|---|---|
| 1 | Front A: kanon 11/14 m vs O 20 m; B 12 vs 14 m | profil `kanon` domyślny; O w profilu `opis_2026_10_23` — ZAŁOŻENIE — do potwierdzenia przez właściciela projektu |
| 2 | Głębokość A: kanon 15 m (G:52 wprost odrzuca 10 m) vs O 10 m | jw. |
| 3 | Strop 0,40 m (kanon A/B/C) vs O 0,50 m | jw. |
| 4 | Kondygnacje: kanon A parter + 4, C 3; O „4 kondygnacje” wszędzie (C: 4) | jw.; kanon domyślny |
| 5 | C: proza O 3,20 m vs tabela O 3,0 m | tabela 3,0 m (zgodna z kanonem) — ZAŁOŻENIE |
| 6 | A: proza 3,2 vs tabela 3,4 m | 3,4 m (tabela, zgodna z kanonem) — ZAŁOŻENIE |
| 7 | Wzory wysokości w kanonie (G:62-65) pomijają stropy (A 19,2; B 15,0; C 11,2) | reguła O: ze stropami → A 21,2, B 18,6 (z wysokim parterem), C 12,4 — ZAŁOŻENIE |
| 8 | **Błąd arytmetyczny DS/G:65:** 4×3,40 + 4×0,45 + 2,60 = **18,0 m**, nie 17,8 m | generator liczy 18,0 m; poprawka kanonu — do decyzji |
| 9 | B: G:36 „~17,2 m (generator)” vs wzór G:63 15,0 m | niespójne w kanonie; generator: 18,6 m wg reguły O |
| 10 | D: O „do 10 okien/skrzydło, do 5 mieszkań, skrzydło 12–20 m” vs DS LOCK 7+1+9, 3 mieszkania, 16,1/20,7 m | DS (LOCK, i plik KAMIENICA NAROŻNA _POPRAWIONE) w profilu `kanon`; O w drugim profilu (skrzydło 12–20 m) |
| 11 | Piwnice: kanon 2,0 m (1 poziom) vs O 2,2 m, A 2 poziomy | kanon domyślnie; O w profilu 2; piwnice nie wchodzą do wysokości |
| 12 | D strych: O 2,2 m vs DS 2,6 m | DS 2,6 m |
| 13 | A 11 m / 7 okien: dawniej okno 1,2 m i filar ~0,33 m | **ROZSTRZYGNIĘTE 2026-10-23:** otwór 1,00 m, filar 0,60 m, oś 1,60 m; 7 okien = 10,6 m mieści się w 11 m (pola skrajne 0,20 m) |
| 14 | Brama: drzwi 2 × 1 m (2 skrzydła = 2,0 m) vs otwór do 2,80 m | różnica = ościeże/naświetle — ZAŁOŻENIE |
| 15 | LISTA POI „RAZEM 35” vs **36** policzonych pozycji (LOK.1 6, LOK.2 5, LOK.3 4, LOK.4 4, LOK.5 3, LOK.6 4, LOK.7 6, LOK.8 2 + kino + szpital) | generator ma 36 slotów bez lokalizacji; do potwierdzenia |
| 16 | Akcja ok. 2000 (L:11-12) vs baza 1990 (O) | 1990 bazowo, 1995–2000 jako Data Layer — ZAŁOŻENIE |
| 17 | Basen — nie jest kanonem | brak w slotach; test pilnuje |
| 18 | Głębokość D (plan L) nieokreślona | **ROZSTRZYGNIĘTE 2026-10-23:** 5 + 3 + 5 m w świetle + ściany 0,55/0,45 = 14,0 m (było tymczasowo 12 m) |
| 19 | C 10 m: kanon 4–5 okien vs oś 1,40–1,80 m (10 / 5 = 2,0 m) | **Rew. 2 2026-10-23:** reguła rytmu wygrywa → 6 okien (oś 1,67 m); zakres okien profilu jest tylko preferencją — do potwierdzenia przez właściciela projektu |
| 20 | Głębokości A/B/C (kanon 15/8/6 m, O 10/8/6 m) vs reguła 12–18 m | **Rew. 2 2026-10-23:** A 16–18, B 14–16, C 12–14 m w obu profilach (podział wewnątrz 12–18 — ZAŁOŻENIE) |
| 21 | D kanon: skrzydła 16,0/16,0 m (rew. 1) vs DS 16,1/20,7 m | przy zmiennej osi i limicie 6–12 okien przywrócono DS 16,1 / 20,7 m → 10 + 1 + 12 |
| 22 | Rozmiar okna wg klasy (A 2,20 × 1,15, C 1,85 × 1,00) — wartość B | **ZAŁOŻENIE 2026-10-23:** B = środek 2,03 × 1,08 m; D bez własnego rozmiaru — wg `corner_class`. Uwaga: przy osi ≥ 1,40 m i otworze ≤ 1,15 m filar zawsze ≥ 0,25 m, więc reguła „mniej okien” obecnie nie zadziała (zabezpieczenie na przyszłe zmiany) |
| 23 | C: kanon 4–5 okien/piętro i 4 mieszkania/piętro vs reguła „na mieszkanie” (4|3 + 3) | **2026-10-23:** okna liczone na segment klatki (frontowe + tylne); `flats_per_floor` 4 = 2 segmenty — ZAŁOŻENIE; prawdopodobieństwa 4-okiennych i płytkich — ZAŁOŻENIE, do potwierdzenia |

## 12. Generator — kontrakt
`python tools/district_gen.py [--seed 1990] [--profile kanon|opis_2026_10_23] [--plots plik.json] [--out production/dzielnica_out]` → `district_buildings.json`, `district_buildings.csv`, `district_catalog.svg` (katalog obrysów, **nie** plan ulic). Bez działek: dokładnie 240 budynków A 60 / B 84 / C 72 / D 24 (G:11-15: 25/35/30/10 %). Walidacja: liczba 240, unikalne id, wymiary w zakresie profilu, okna mieszczą się we froncie, wysokość wg reguły, klasa↔lokalizacja, C bez bram od ulicy, brak basenu. Kod wyjścia 2 = błąd walidacji. Sloty budynków specjalnych: bez lokalizacji (mapa właściciela).

## 13. Sign-off
- [ ] Właściciel projektu — wybór profilu wymiarów (§11 #1–4, 10–11)
- [ ] art-director — paleta §7, style, patyna §6
- [ ] world-builder — warianty epoki §9, dressing §8
- [ ] level-designer — format działek, bramy/podwórza §4
- [ ] technical-artist — kit/nazewnictwo/Nanite §10
- [ ] unreal-specialist — PCG/World Partition/Data Layers §10

## 14. Pytania otwarte
1. A: „kalenica 5 m” — wysokość dachu ponad strych? (`ROOF_EXTRA`, dziś 0).
2. Który profil wymiarów obowiązuje: kanon (11/14 × 15 m, strop 0,40) czy opis 2026-10-23 (20 × 10 m, strop 0,50)?
3. ~~A 11 m / 7 okien — dopuszczalny wąski filar?~~ **ROZSTRZYGNIĘTE 2026-10-23:** okno ~1,00 m, filar 0,60 m (zamiast 0,30 m), oś ~1,60 m we wszystkich elewacjach obu profili; 7 okien mieści się w 11–14 m.
4. Reszta opisu klasy A została ucięta — dokończyć.
5. D: ściany boczne (R pyt. 5); głębokość ramion planu L. (głębokość ramion — rozstrzygnięta: 14,0 m, §3)
6. C: szerokość wąskiej klatki oficyny.
7. Błąd 17,8 vs 18,0 m w DS — poprawić kanon?
8. POI: 35 czy 36 pozycji?
9. Konkretne wzory: znaki drogowe, modele samochodów, szyldy dla 1990 i 1995–2000.
10. Podest 120 vs 220 cm (R pyt. 6); balkon — głębokość.
11. Czy A ma mieć 2 poziomy piwnic?
12. ~~Kamienica narożna: zakres okien na skrzydło?~~ **ROZSTRZYGNIĘTE 2026-10-23:** 6–12 okien na skrzydło (oba skrzydła), długość = liczba okien × oś 1,40–1,80 m.
