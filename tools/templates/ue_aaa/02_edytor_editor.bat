@echo off
rem 02 Otwiera projekt w edytorze. / Opens the project in the editor.
setlocal
call "%~dp0_silnik_engine.bat" || exit /b 3
start "" "%UE_EDITOR%" "%UPROJECT%"
endlocal
