@echo off
rem 06 Lokalizacja pl/en: zbiera teksty, importuje Content\Localization\Game\pl\Game.po, kompiluje .locres.
rem 06 Localization pl/en: gather texts, import the .po translation, compile .locres.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
"%UE_EDITOR_CMD%" "%UPROJECT%" -run=GatherText -config="%~dp0Config\Localization\Game.ini" -unattended -nosplash -RenderOffScreen -muteaudio -nop4 -log -abslog="%~dp0Saved\Logs\lokalizacja.log"
if errorlevel 1 (echo [BLAD/ERROR] Lokalizacja nieudana / localization failed: Saved\Logs\lokalizacja.log & exit /b 1)
echo Lokalizacja OK / Localization OK
endlocal
