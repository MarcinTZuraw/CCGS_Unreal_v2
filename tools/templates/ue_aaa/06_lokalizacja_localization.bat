@echo off
rem 06 Localization: gather English texts and compile .locres.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
"%UE_EDITOR_CMD%" "%UPROJECT%" -run=GatherText -config="%~dp0Config\Localization\Game.ini" -unattended -nosplash -RenderOffScreen -muteaudio -nop4 -log -abslog="%~dp0Saved\Logs\lokalizacja.log"
if errorlevel 1 (echo [ERROR] localization failed: Saved\Logs\lokalizacja.log & exit /b 1)
echo Localization OK
endlocal
