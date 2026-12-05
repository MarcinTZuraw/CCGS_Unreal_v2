@echo off
rem Double-click launcher: opens the CCGS menu, then Cursor or Claude Code.
rem VS Code opens only after the user answers YES in the CCGS menu (python tools/vsc_attach.py --set yes).
setlocal
cd /d "%~dp0"
set "KIT=%CD%"
set "GUI=%KIT%\studio-gui\index.html"
if not exist "%GUI%" (
  echo CCGS: studio-gui\index.html is missing.
  pause
  exit /b 1
)
where python >nul 2>&1
if errorlevel 1 (
  start "" "%GUI%"
  goto editors
)
netstat -ano | findstr "127.0.0.1:8765" >nul
if errorlevel 1 (
  start "CCGS desk" /min python "%KIT%\tools\ccgs_desk.py" --root "%KIT%" --no-browser
  ping -n 3 127.0.0.1 >nul
)
start "" "http://127.0.0.1:8765/"
:editors

if exist "%LOCALAPPDATA%\Programs\cursor\Cursor.exe" (
  start "" "%LOCALAPPDATA%\Programs\cursor\Cursor.exe" "%KIT%"
  exit /b 0
)
where cursor >nul 2>&1
if not errorlevel 1 (
  start "" cursor "%KIT%"
  exit /b 0
)
where claude >nul 2>&1
if not errorlevel 1 (
  start "" cmd /k "cd /d "%KIT%" && claude"
  exit /b 0
)
where python >nul 2>&1
if not errorlevel 1 (
  python "%KIT%\tools\vsc_attach.py" --allowed --json >nul
  if not errorlevel 1 (
    python "%KIT%\tools\vsc_attach.py" --json
    exit /b 0
  )
)
echo CCGS: VS Code stays off until you answer YES or NO in the CCGS menu.
exit /b 0
