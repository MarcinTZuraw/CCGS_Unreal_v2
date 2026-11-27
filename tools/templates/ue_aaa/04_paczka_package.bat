@echo off
rem 04 Paczka Windows (pak + IoStore, prerekwizyty VC++). Argument: Development (domyslnie) lub Shipping.
rem    Shipping jest blokowany, gdy jakikolwiek zasob ma licencje licencja_nieznana (Scripts\ccgs_licence_check.py).
rem 04 Windows package (pak + IoStore, VC++ prerequisites). Argument: Development (default) or Shipping.
rem    Shipping is refused when any asset is tagged licencja_nieznana.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
set "CONFIG=Development"
if /i "%~1"=="Shipping" set "CONFIG=Shipping"
python "%~dp0Scripts\ccgs_licence_check.py" --config %CONFIG% --project "%~dp0."
if errorlevel 1 (echo [BLAD/ERROR] Kontrola licencji nie przeszla / licence check failed & exit /b 1)
call "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%UPROJECT%" -platform=Win64 -clientconfig=%CONFIG% -build -cook -stage -pak -iostore -prereqs -archive -archivedirectory="%~dp0Paczki\%CONFIG%" -utf8output -unattended -nop4
if errorlevel 1 (echo [BLAD/ERROR] Pakowanie nieudane / packaging failed & exit /b 1)
echo Paczka / Package: %~dp0Paczki\%CONFIG%\Windows
endlocal
