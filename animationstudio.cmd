@echo off
setlocal
rem AnimationStudio Windows launcher.
rem This starts the lightweight local controller only; all production runs remotely.
set "ROOT=%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%ROOT%local\animationstudio.py" %*
  exit /b %errorlevel%
)

where python >nul 2>nul
if %errorlevel%==0 (
  python "%ROOT%local\animationstudio.py" %*
  exit /b %errorlevel%
)

echo ERROR: Python 3.10 or newer is required for the lightweight controller.
echo Install Python from https://www.python.org/downloads/windows/
exit /b 2
