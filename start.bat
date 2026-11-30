@echo off
rem Start Ark on a Windows laptop. Double-click this file.
rem First run sets things up (needs internet once, unless a wheels folder is present).
cd /d "%~dp0"
title Ark offline library

set "PY="
where py >nul 2>nul
if %errorlevel%==0 set "PY=py -3"
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY goto nopython

if not exist venv\Scripts\python.exe (
  echo First run: setting up, one time...
  %PY% -m venv venv
  if errorlevel 1 goto nopython
)

venv\Scripts\python -c "import libzim" 2>nul
if errorlevel 1 (
  if exist wheels venv\Scripts\python -m pip install -q --no-index --find-links wheels libzim
  venv\Scripts\python -c "import libzim" 2>nul
  if errorlevel 1 venv\Scripts\python -m pip install -q libzim
)

if "%ARK_PORT%"=="" set ARK_PORT=8000
if "%ARK_HOST%"=="" set ARK_HOST=127.0.0.1
set OPEN=--open
if not "%ARK_NO_BROWSER%"=="" set OPEN=
:run
venv\Scripts\python -m ark --host %ARK_HOST% --port %ARK_PORT% %OPEN%
if %errorlevel%==3 (
  echo Restarting Ark after an update...
  set OPEN=
  goto run
)
if "%ARK_NO_BROWSER%"=="" pause
exit /b 0

:nopython
echo.
echo Python 3 is needed. Install it from python.org (tick "Add python.exe to PATH"),
echo or use the Python installer in Ark's Software Vault, then double-click start.bat again.
echo.
pause
exit /b 1
