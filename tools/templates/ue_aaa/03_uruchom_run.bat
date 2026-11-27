@echo off
rem 03 Uruchamia gre bez edytora (-game). Argument: mapa, np. /GenreFps/Maps/L_GenreFps_Test. Bez argumentu: menu glowne.
rem 03 Runs the game standalone (-game). Optional argument: a map, e.g. /GenreFps/Maps/L_GenreFps_Test. Default: main menu.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
start "" "%UE_EDITOR%" "%UPROJECT%" %1 -game -windowed -ResX=1600 -ResY=900 -log
endlocal
