@echo off
rem 08 Zmiana domyslnego gatunku: 08_gatunek_genre.bat <genre_id>   (bez argumentu: pokaz stan)
rem    Gatunki: fps tpp_action rpg strategy racing platformer survival_horror action_adventure
rem 08 Change the default genre (one config value), then rebuild with 01_kompiluj_build.bat.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
set "PY=%UE_ROOT%\Engine\Binaries\ThirdParty\Python3\Win64\python.exe"
if not exist "%PY%" set "PY=python"
if "%~1"=="" ("%PY%" "%~dp0Scripts\ccgs_genre.py" show & exit /b %errorlevel%)
"%PY%" "%~dp0Scripts\ccgs_genre.py" set %1
if errorlevel 1 (echo [BLAD/ERROR] Nieznany gatunek / unknown genre: %1 & exit /b 1)
echo Domyslny gatunek / default genre: %1. Teraz / now: 01_kompiluj_build.bat
endlocal
