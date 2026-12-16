@echo off
setlocal EnableExtensions

rem Always run from the project root so images/sounds/music resolve correctly.
pushd "%~dp0"

set "VENV=.venv"
set "PYTHON=%VENV%\Scripts\python.exe"
set "PGZRUN=%VENV%\Scripts\pgzrun.exe"

if not exist "main.py" (
    echo [ERROR] main.py not found in "%~dp0".
    echo Run this script from the project folder.
    goto :fail
)

rem Pick the host interpreter for bootstrapping (outside the block below so that
rem %HOST_PY% is expanded after it has been assigned).
where py >nul 2>nul && (set "HOST_PY=py -3") || (set "HOST_PY=python")

rem 1) Create the virtual environment on first run.
if not exist "%PYTHON%" (
    echo Creating virtual environment in "%VENV%" ...
    %HOST_PY% -m venv "%VENV%"
    if errorlevel 1 (
        echo [ERROR] Failed to create the virtual environment.
        echo Install Python 3.10+ and make sure "python" is on PATH, then retry.
        goto :fail
    )
)

rem 2) Install dependencies only when pgzrun is missing.
if not exist "%PGZRUN%" (
    echo Installing dependencies from requirements.txt ...
    "%PYTHON%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed. See the pip output above.
        goto :fail
    )
)

if not exist "%PGZRUN%" (
    echo [ERROR] pgzrun is still missing after installation.
    goto :fail
)

rem 3) Launch through the venv's own pgzrun.exe (do not rely on PATH).
echo Starting Battle City...
"%PGZRUN%" "main.py"
set "RC=%ERRORLEVEL%"

if not "%RC%"=="0" (
    echo [ERROR] Game exited with code %RC%.
    goto :fail
)

popd
exit /b 0

:fail
echo.
pause
popd
exit /b 1
