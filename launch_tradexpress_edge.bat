@echo off
setlocal
set EDGE_PROFILE=%LOCALAPPDATA%\HummingBird\EdgeCDPProfile
if not exist "%EDGE_PROFILE%" mkdir "%EDGE_PROFILE%"

echo Launching Microsoft Edge with local CDP (port 9222) for TradeXpress...
echo Log in manually to H9210 on https://itrade.lbsbd.com (never automated).

set EDGE_EXE=
if exist "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" set "EDGE_EXE=C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if exist "C:\Program Files\Microsoft\Edge\Application\msedge.exe" set "EDGE_EXE=C:\Program Files\Microsoft\Edge\Application\msedge.exe"

if "%EDGE_EXE%"=="" (
    echo Microsoft Edge executable not found.
    pause
    exit /b 1
)

start "" "%EDGE_EXE%" ^
  --remote-debugging-port=9222 ^
  --user-data-dir="%EDGE_PROFILE%" ^
  --disable-blink-features=AutomationControlled ^
  --no-first-run ^
  https://itrade.lbsbd.com
