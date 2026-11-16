# Character Skills

Sprawdzenie z 15 listopada 2026. Pakiet Character Skills nie jest zainstalowany.

Podręcznik 1.0, autor ZzGERTzZ, oznacza produkt jako zasób Unreal Engine 4 i podaje stronę marketplace [character-interaction](https://www.unrealengine.com/marketplace/character-interaction). Pin projektu zostaje Unreal Engine 5.8. Luka: [production/gaps/GAP-006-character-skills.md](../production/gaps/GAP-006-character-skills.md).

## Co zostaje

Zostaje konstruktor umiejętności i jedna reguła silnika. Pakiet UE4 ich nie wnosi: dostosowanie idzie na linię 5.8 (UE 5.8.4), a miejscem konstruktora jest drzewko umiejętności. Właściciel wzorca zostaje `gameplay-programmer`.

Konstruktor składa nazwaną umiejętność z kolejnych kroków. Między krokami jest opóźnienie. Jedna umiejętność może wywołać konstruktor wiele razy. Każdy krok niesie własny cel i własny skutek.

- Umiejętność ma nazwę. W drzewku da się ją włączyć albo wyłączyć.
- Definicja może przyjść z zewnątrz bazy komponentu, jako struktura. Drzewko trzyma własne wpisy.
- Cel kroku to postać, która umiejętność wywołała, cel na celowniku albo obszar. Obszar jest pudełkiem albo kulą. Krok może pominąć wywołującego.
- Krok może obrócić postać do celu, z promieniem szukania, tagiem i czasem obrotu.
- Skutek kroku to wywołanie nazwanej funkcji na celu przez interfejs, obrażenia z typem i zakresem, cząsteczka, dźwięk, impuls albo dodatkowa funkcja w klasie efektu.
- Klasa efektu dostaje cztery zdarzenia: start, wynik po opóźnieniu, koniec i start konstruktora.
- Czas trwania, opóźnienie przerwania, opóźnienie wyniku i możliwość restartu są polami umiejętności. Animacja jest nazwą. Całe ciało, prawa ręka, lewa ręka i blend space są przełącznikami. Klipy z pakietu do tych pól nie wchodzą.

Woda dla komponentu Character Movement to Physics Volume z włączonym Water Volume. Podręcznik tylko z tej reguły korzysta, gdy opisuje pływanie.

Pola kosztu many i staminy są w konstruktorze. Skale czekają na osobną decyzję. Wtyczka `GameplayAbilities` zostaje wyłączona do czasu wyboru gospodarza na linii 5.8. Zapis: [GAS-POLECENIA.md](GAS-POLECENIA.md).

## Co idzie do kubła

Reszta podręcznika nie wchodzi do zestawu i nie jest mechaniką gry.

- Migracja całej treści, podmiana szkieletu `UE4_Mannequin_Skeleton`, retarget `AnimBP_CS` i dodanie komponentu `BP_CharacterSkills` do pionka.
- Klipy animacji, modele postaci, dźwięki, wrogowie i efekty z pakietu. Dźwięk zostaje u `audio-director`.
- Gotowe umiejętności: sprint, pływanie, latanie, super skok, podwójny skok, unik, teleportacja, magia, telekineza.
- Przykład strzykawki, potwór, wieżyczka i osobne komponenty zdrowia na typy obrażeń.
- Interfejs `BI_Telekinesis` oraz przykładowe klawisze z podręcznika.

To nie zmienia pinu.
