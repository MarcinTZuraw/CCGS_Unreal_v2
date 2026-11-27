@echo off
rem 07 Tworzy tresc bez okna: materialy fizyczne, dzwieki, macierz FX, doswiadczenia, GameFeatureData, mapy.
rem    Uruchom po 01_kompiluj_build.bat. Bezpieczne do powtorzenia (nadpisuje tylko tresc szkieletu).
rem 07 Builds the content headless: physical materials, sounds, FX matrix, experiences, GameFeatureData, maps.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
rem Lista targetow przed edytorem (inaczej edytor sam uruchamia UnrealBuildTool -Mode=QueryTargets przy starcie i moze
rem czekac bez konca za innym UBT); -WaitMutex czeka tu widocznie na inny build.
rem Target list before the editor (otherwise the editor runs UnrealBuildTool -Mode=QueryTargets at startup and can wait
rem forever behind another UBT); -WaitMutex waits here, visibly, for another build.
echo Lista targetow / target list (UnrealBuildTool -Mode=QueryTargets)...
"%UE_ROOT%\Engine\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.exe" -Mode=QueryTargets -Project="%UPROJECT%" -Output="%~dp0Intermediate\TargetInfo.json" -IncludeAllTargets -DontIncludeParentAssembly -WaitMutex >nul
if errorlevel 1 echo [UWAGA/WARNING] QueryTargets nieudane, edytor sprobuje sam / failed, the editor will retry
"%UE_EDITOR_CMD%" "%UPROJECT%" -ExecutePythonScript="%~dp0Scripts\ccgs_aaa_setup.py" -unattended -nosplash -RenderOffScreen -muteaudio -nop4 -log -abslog="%~dp0Saved\Logs\tresc.log"
if errorlevel 1 (echo [BLAD/ERROR] Tworzenie tresci nieudane / content setup failed: Saved\Logs\tresc.log & exit /b 1)
findstr /c:"CCGS_AAA_SETUP OK" "%~dp0Saved\Logs\tresc.log" >nul || (echo [BLAD/ERROR] brak CCGS_AAA_SETUP OK w logu / missing in log & exit /b 1)
echo Tresc OK / Content OK
endlocal
