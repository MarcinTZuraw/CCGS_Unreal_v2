# Prompty agenta `ue-gas-specialist`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## ue-gas-specialist-01

- **Skill:** `ue-gas-setup`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `docs/GAS-POLECENIA.md`
- **Kontekst:** Wtyczka GameplayAbilities zostaje wyłączona. Katalog 25 poleceń cfa nie jest zainstalowany i nie tworzy systemu zdrowia, wytrzymałości, wzmocnień ani umiejętności.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie, że wtyczka GameplayAbilities zostaje wyłączona, oraz spis prawdziwego API nadawania i odpytywania: GiveAbility, K2_GiveAbility, ClearAbility, HasMatchingGameplayTag i UAbilityTask_*. Poza zakresem jest włączanie wtyczki, budowa systemu zdrowia i użycie katalogu cfa.
- **Wejście:** docs/GAS-POLECENIA.md, docs/engine-reference/unreal/plugins/gameplay-ability-system.md, .claude/skills/ue-gas-setup/SKILL.md i project.yaml.
- **Kryterium sukcesu:** Raport cytuje wyłączoną wtyczkę, wypisuje tylko potwierdzone nazwy API albo NOT SOURCEABLE i nie włącza GameplayAbilities. Żadna umiejętność nie została nadana.

### Punkty

1. Zacytuj stan wtyczki z GAS-POLECENIA.md i z project.yaml. Kryterium: wniosek jest „zostaje wyłączona”, nie „włącz”.
2. Wypisz GiveAbility, K2_GiveAbility, ClearAbility, HasMatchingGameplayTag i prefiks UAbilityTask_*. Kryterium: każda pozycja ma źródło w dokumentacji pinu albo NOT SOURCEABLE.

## ue-gas-specialist-02

- **Skill:** `ue-gas-setup`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-gas-setup/SKILL.md`
- **Kontekst:** Nazwy z przykładów katalogu cfa nie są treścią projektu. Wymyślone nazwy API nie pochodzą z pamięci jako fakt silnika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie nazw zakazanych jako wymyślonych albo pochodzących z przykładów, których nie wolno używać: GiveGameplayAbility, HasTag, UGameplayAttributeSet, UGameplayTagsLibrary, UGameplayTask_* jako zadania umiejętności oraz UCueHandlerComponent, a także przykłady Character.State.Dead, Ability.Dash i AS_Character. Poza zakresem jest poprawianie tych nazw przez włączanie GAS i tworzenie tagów projektu.
- **Wejście:** docs/GAS-POLECENIA.md, .claude/skills/ue-gas-setup/SKILL.md i tools/ue_api_anchor_check.py jako opis kotwic, bez startu silnika.
- **Kryterium sukcesu:** Lista zakazanych nazw jest kompletna względem tego zakresu i żadna z nich nie jest polecona do użycia. Raport nie tworzy tagów ani zestawów atrybutów.

### Punkty

1. Wyszukaj w skillu i w dokumentacji te nazwy. Kryterium: każda ma status „nie używać” albo „nie występuje, zostaje zakazana”.
2. Oddziel prawdziwe API (GiveAbility, HasMatchingGameplayTag, UAbilityTask_*) od listy zakazanej. Kryterium: obie listy nie zawierają tych samych nazw.

## ue-gas-specialist-03

- **Skill:** `ue-gas-setup`
- **Czasownik:** Porównaj
- **Miejsce:** `docs/engine-reference/unreal/plugins/gameplay-ability-system.md`
- **Kontekst:** W 5.8 z efektu rozgrywki usunięto pola oznaczone jako przestarzałe w 5.0 i 5.3. CancelAbilityTagsGameplayEffectComponent jest w 5.7 i 5.8, a nie ma go w 5.6.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko różnice GAS między pinem 5.7.4 a pinem 5.8.4 w dokumentacji zestawu: przestarzały konstruktor FActiveGameplayEffectHandle(int32) na 5.8, usunięte pola efektu oraz obecność CancelAbilityTagsGameplayEffectComponent od 5.7. Poza zakresem jest włączanie wtyczki i budowa efektów w Content/.
- **Wejście:** docs/GAS-POLECENIA.md, docs/engine-reference/unreal/plugins/gameplay-ability-system.md, docs/engine-reference/unreal/deprecated-apis.md i .claude/skills/ue-gas-setup/SKILL.md.
- **Kryterium sukcesu:** Tabela różnic ma pin, cytat i werdykt. FActiveGameplayEffectHandle(int32) jest oznaczony jako przestarzały na 5.8. Żaden efekt nie został utworzony.

### Punkty

1. Zestaw twierdzenia o 5.7.4 i o 5.8.4 z wymienionych plików. Kryterium: każde twierdzenie ma cytat.
2. Oznacz konstruktory i pola, których nie wolno polecać na 5.8.4. Kryterium: lista jest skończona i nie pochodzi z pamięci spoza źródeł.

## ue-gas-specialist-04

- **Skill:** `ue-behavior-trees`
- **Czasownik:** Rozdziel
- **Miejsce:** `.claude/skills/ue-behavior-trees/SKILL.md`
- **Kontekst:** Wtyczka GameplayAbilities zostaje wyłączona. Mechaniki AI nie są opisane jako zbudowane.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko granica Behavior Tree, Blackboard i EQS wobec GAS: skill ue-behavior-trees nie nadaje umiejętności przez wymyślone API i nie zakłada włączonego GameplayAbilities. Poza zakresem jest budowa drzewa, włączanie obu systemów i łączenie ich w Content/.
- **Wejście:** .claude/skills/ue-behavior-trees/SKILL.md, .claude/skills/ue-gas-setup/SKILL.md i docs/GAS-POLECENIA.md.
- **Kryterium sukcesu:** Tabela granicy rozdziela zadania BT od nadawania umiejętności. Po stronie GAS zostają tylko prawdziwe nazwy API, bez ich włączania. Żaden asset nie powstał.

### Punkty

1. Wypisz, co skill BT opisuje jako swoje (drzewo, Blackboard, EQS, AIController). Kryterium: lista ma cytaty.
2. Oznacz każde miejsce, które wołałoby GiveGameplayAbility albo zakładałoby włączony GAS. Kryterium: takie miejsce jest zablokowane i poprawiona nazwa, jeśli potrzebna, to GiveAbility albo K2_GiveAbility, nadal bez włączania wtyczki.

## ue-gas-specialist-05

- **Skill:** `ue-gas-setup`
- **Czasownik:** Potwierdź
- **Miejsce:** `docs/GAS-POLECENIA.md`
- **Kontekst:** Zestaw atrybutów w Blueprint nie wywoła SetBaseAttributeValueFromReplication: w 5.6, 5.7 i 5.8 ta funkcja nie ma UFUNCTION. Powiadomienie cue zapisuje oba pola, GameplayCueTag i GameplayCueName.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie tych dwóch faktów silnika oraz wniosku, że przewidywane atrybuty klienta wymagają zestawu w C++, a katalog cfa nie jest zainstalowany. Poza zakresem jest tworzenie zestawu atrybutów i cues oraz włączanie wtyczki.
- **Wejście:** docs/GAS-POLECENIA.md, docs/engine-reference/unreal/plugins/gameplay-ability-system.md i .claude/skills/ue-gas-setup/SKILL.md.
- **Kryterium sukcesu:** Raport cytuje brak UFUNCTION przy SetBaseAttributeValueFromReplication, wymóg obu pól cue oraz brak instalacji katalogu cfa. Nic nie zostało utworzone w Content/.

### Punkty

1. Zacytuj oba fakty o replikacji atrybutu i o cue. Kryterium: cytaty pochodzą z istniejącego dokumentu.
2. Potwierdź, że skill nie każe omijać tych ograniczeń w Blueprint. Kryterium: ewentualny rozjazd skillu jest oznaczony, nie poprawiany milcząco w kopii Desktop.
