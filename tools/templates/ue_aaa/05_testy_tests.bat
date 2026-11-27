@echo off
rem 05 Testy automatyczne (__N__.* i Genre.*) bez okna. Raport: Saved\Automation\. / Automation tests headless.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
"%UE_EDITOR_CMD%" "%UPROJECT%" -ExecCmds="Automation RunTests __N__.+Genre.+Mod.;Quit" -TestExit="Automation Test Queue Empty" -ReportExportPath="%~dp0Saved\Automation" -unattended -nosplash -RenderOffScreen -muteaudio -nop4 -log -abslog="%~dp0Saved\Logs\testy.log"
if errorlevel 1 (echo [BLAD/ERROR] Testy nie przeszly / tests failed: Saved\Logs\testy.log & exit /b 1)
echo Testy OK / Tests OK
endlocal
