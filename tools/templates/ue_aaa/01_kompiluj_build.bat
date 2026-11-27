@echo off
rem 01 Kompilacja edytora (Development). Argument: Shipping lub DebugGame buduje gre zamiast edytora.
rem 01 Build the editor target (Development). Argument Shipping or DebugGame builds the game target instead.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
set "TARGET=__N__Editor"
set "CONFIG=Development"
if /i "%~1"=="Shipping" (set "TARGET=__N__" & set "CONFIG=Shipping")
if /i "%~1"=="DebugGame" (set "TARGET=__N__" & set "CONFIG=DebugGame")
set "PY=%UE_ROOT%\Engine\Binaries\ThirdParty\Python3\Win64\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%~dp0Scripts\ccgs_genre.py" sync
if errorlevel 1 (echo [BLAD/ERROR] DefaultGenre w Config\DefaultGame.ini / check DefaultGenre & exit /b 1)
call "%UE_ROOT%\Engine\Build\BatchFiles\Build.bat" %TARGET% Win64 %CONFIG% -Project="%UPROJECT%" -WaitMutex
if errorlevel 1 (echo [BLAD/ERROR] Kompilacja nieudana / build failed & exit /b 1)
echo Kompilacja OK / Build OK: %TARGET% %CONFIG%
endlocal
