@echo off
setlocal enabledelayedexpansion
rem ============================================================
rem OpenChamber Desktop with an external WSL server
rem  ----------------------------------------------------------
rem Run the server inside WSL to use Linux paths, history and configuration.
rem
rem Load the bundled UI and use WSL for the API. The desktop bridge rejects
rem IPC from a remote UI, so leave OPENCHAMBER_ELECTRON_LOAD_SERVER_UI unset.
rem
rem Tested with Desktop and server 2.0.2. Check the UI origin if IPC fails.
rem
rem Close any running desktop instance first so it releases the Windows server.
rem
rem One-time WSL prerequisites
rem    npm i -g opencode-ai @openchamber/web
rem ============================================================

set DISTRO=Ubuntu
rem The installer sets PROJECT_DIR and OPENCHAMBER_PORT.
set PROJECT_DIR=/path/to/project
set OPENCHAMBER_PORT=3001
set OC_EXE=%LOCALAPPDATA%\Programs\@openchamberelectron\OpenChamber.exe

if not exist "%OC_EXE%" (
  echo [ERROR] No se encontro OpenChamber.exe en: %OC_EXE%
  goto :end
)

rem ----------------------------------------------------------
rem [0/4] Close the running desktop instance.
rem ----------------------------------------------------------
tasklist /FI "IMAGENAME eq OpenChamber.exe" 2>nul | findstr /i "OpenChamber.exe" >nul
if not errorlevel 1 goto :killit
echo [0/4] Desktop no estaba abierta.
goto :launch

:killit
echo [0/4] Cerrando OpenChamber Desktop abierto (restart)...
taskkill /IM "OpenChamber.exe" /F >nul 2>&1
set /a killtries=0
:killwait
timeout /t 1 /nobreak >nul
tasklist /FI "IMAGENAME eq OpenChamber.exe" 2>nul | findstr /i "OpenChamber.exe" >nul
if errorlevel 1 goto :killed
set /a killtries+=1
if !killtries! lss 10 goto :killwait
:killed
echo       Desktop cerrada.

:launch
rem ----------------------------------------------------------
rem [1/4] Start the WSL server in the background.
rem ----------------------------------------------------------
echo [1/4] Lanzando OpenChamber server en WSL (puerto %OPENCHAMBER_PORT%)...
start "OpenChamber-WSL-Server" /b wsl.exe -d %DISTRO% -e bash -lc "OPENCODE_BINARY=$HOME/.opencode/bin/opencode OPENCHAMBER_OPENCODE_CWD=%PROJECT_DIR% openchamber serve --host 127.0.0.1 --port %OPENCHAMBER_PORT% > /tmp/openchamber-serve.log 2>&1"

rem ----------------------------------------------------------
rem [2/4] Wait for a response from /health.
rem ----------------------------------------------------------
echo [2/4] Esperando al server...
set /a tries=0
:waitloop
timeout /t 1 /nobreak >nul
curl -s -o nul -w "%%{http_code}" http://127.0.0.1:%OPENCHAMBER_PORT%/health 2>nul | findstr /b 200 >nul
if not errorlevel 1 goto :ready
set /a tries+=1
if !tries! lss 30 goto :waitloop
echo [ERROR] El server de WSL no respondio tras 30s.
echo Revisa el log:  wsl.exe -d %DISTRO% -e tail -n 30 /tmp/openchamber-serve.log
goto :cleanup

:ready
echo       Server listo.
rem ----------------------------------------------------------
rem [3/4] Start Desktop in external server mode.
rem ----------------------------------------------------------
echo [3/4] Arrancando OpenChamber Desktop (modo WSL)...
rem Use the bundled UI with the WSL API as described above.
set OPENCHAMBER_SKIP_LOCAL_SERVER=1
set OPENCHAMBER_SERVER_URL=http://localhost:%OPENCHAMBER_PORT%
start /wait "" "%OC_EXE%"

rem ----------------------------------------------------------
rem [4/4] Stop the WSL server when Desktop closes.
rem ----------------------------------------------------------
:cleanup
echo [4/4] Deteniendo el server de WSL...
wsl.exe -d %DISTRO% -e bash -lc "openchamber stop --port %OPENCHAMBER_PORT%" >nul 2>&1

:end
endlocal
