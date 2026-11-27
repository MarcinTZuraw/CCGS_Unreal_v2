@echo off
rem Finds Unreal Engine __ENGINE__ for the other scripts. Order: ue_root.local.bat (written by ue_run new, not in git),
rem UE_ROOT, UE_ROOT___ENGINEU__, the Epic Games Launcher registry entry. Sets UE_ROOT, UE_EDITOR, UE_EDITOR_CMD, UPROJECT.
rem Szuka silnika Unreal __ENGINE__ dla pozostalych skryptow.
set "PROJECT_DIR=%~dp0"
set "UPROJECT=%~dp0__N__.uproject"
if exist "%~dp0ue_root.local.bat" call "%~dp0ue_root.local.bat"
if "%UE_ROOT%"=="" if not "%UE_ROOT___ENGINEU__%"=="" set "UE_ROOT=%UE_ROOT___ENGINEU__%"
if "%UE_ROOT%"=="" for /f "tokens=2,*" %%a in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\__ENGINE__" /v InstalledDirectory 2^>nul ^| find "InstalledDirectory"') do set "UE_ROOT=%%b"
if "%UE_ROOT%"=="" goto :missing
if not exist "%UE_ROOT%\Engine\Build\Build.version" goto :missing
set "UE_EDITOR=%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
set "UE_EDITOR_CMD=%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
exit /b 0
:missing
echo [BLAD/ERROR] Nie znaleziono Unreal Engine __ENGINE__. Ustaw UE_ROOT, np.: set "UE_ROOT=D:\Epic Games\UE___ENGINE__"
echo              Unreal Engine __ENGINE__ not found. Set UE_ROOT, e.g.: set "UE_ROOT=D:\Epic Games\UE___ENGINE__"
exit /b 3
