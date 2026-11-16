# Katalog umiejętności rozgrywki

Sprawdzenie z 15 listopada 2026. Katalog 25 poleceń `cfa` nie jest zainstalowany.

To fragment CodeFizz Editor Agent (Gameplay Ability System). CodeFizz i UnrealMCP zostają poza zestawem. Opis tamtej odmowy: [UNREALMCP.md](UNREALMCP.md).

## Co zostaje

Zostają fakty o silniku na linii 5.8 (UE 5.8.4). Nie powstaje z nich żaden zasób.

- `GameplayTags` jest modułem środowiska uruchomieniowego w 5.6, 5.7 i 5.8. Nie wymaga wtyczki. Tag niejawny istnieje tylko dlatego, że pod nim jest tag głębszy. Nie ma własnego wpisu w ini i nie zmienia się jego nazwy ani nie usuwa się go jak tagu jawnego.
- Zmiana nazwy tagu razem z dziećmi jest w API od 5.7. Pin 5.8 jest w tym zakresie. Na 5.6 ta sama prośba ma być odrzucona, a nie cicho zignorowana.
- Wtyczka `GameplayAbilities` jest w 5.6, 5.7 i 5.8 domyślnie wyłączona. Ten katalog jej nie włącza.
- `CancelAbilityTagsGameplayEffectComponent` jest w 5.7 i 5.8, a nie ma go w 5.6.
- W 5.8 z efektu rozgrywki usunięto pola oznaczone jako przestarzałe w 5.0 i 5.3. Zestaw pól modyfikatora zależy od wersji silnika.
- Efekt rozgrywki jest zasobem danych. Nie dostaje grafu.
- Zestaw atrybutów w Blueprint nie wywoła `SetBaseAttributeValueFromReplication`: w 5.6, 5.7 i 5.8 ta funkcja nie ma `UFUNCTION`. Przewidywane atrybuty klienta wymagają zestawu w C++.
- Powiadomienie cue zapisuje oba pola, `GameplayCueTag` i `GameplayCueName`. Samo pierwsze pole wygląda dobrze w panelu i nigdy nie odpala cues.

Te zdania uzupełniają [engine-reference/unreal/plugins/gameplay-ability-system.md](engine-reference/unreal/plugins/gameplay-ability-system.md). Właścicielem wzorca zostaje `ue-gas-specialist`.

## Co idzie do kubła

Reszta katalogu nie wchodzi do zestawu i nie jest mechaniką gry.

- Wszystkie 25 poleceń `cfa`, w tym tworzenie tagów, zestawów atrybutów, efektów, umiejętności i cues.
- Prośba, żeby zbudować system zdrowia, wytrzymałości, wzmocnień i umiejętności. Tego systemu nie ma w `PROJECT_TRUTH.md`.
- Nazwy z przykładów: `Character.State.Dead`, `Ability.Dash`, `AS_Character`, `Health`, `MaxHealth`, `Stamina`, `GE_Damage`, `GE_Regen`, `GA_Dash`, `GC_Buff_ExtraSpeed`, `BP_Enemy`.
- Przeszukiwanie `search_gas` i odczyt `get_ability_system_info` jako narzędzia agenta.

To nie zmienia pinu.
