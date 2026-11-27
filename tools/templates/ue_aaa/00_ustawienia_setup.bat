@echo off
rem 00 Ustawienia: sprawdza silnik, Git LFS i tworzy pliki projektu Visual Studio.
rem 00 Setup: checks the engine, Git LFS and generates the Visual Studio project files.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
echo Silnik / Engine: %UE_ROOT%
where git >nul 2>nul && (git lfs install --local >nul 2>nul && echo Git LFS: OK || echo [UWAGA/WARN] Git LFS niedostepny / not available)
call "%UE_ROOT%\Engine\Build\BatchFiles\Build.bat" -projectfiles -project="%UPROJECT%" -game -engine -progress
if errorlevel 1 (echo [BLAD/ERROR] Nie udalo sie wygenerowac plikow projektu / project files failed & exit /b 1)
echo Gotowe / Done. Nastepny krok / next: 01_kompiluj_build.bat
endlocal
