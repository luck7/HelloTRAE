@echo off
setlocal EnableExtensions

rem Force UTF-8 for file reads: pgzero opens main.py with the default
rem encoding, which is GBK on Chinese Windows and cannot decode the
rem Chinese comments in main.py.
set "PYTHONUTF8=1"

rem Always run from the project root so images/sounds/music resolve correctly.
pushd "%~dp0"

set "VENV=.venv"
set "PYTHON=%VENV%\Scripts\python.exe"

if not exist "main.py" (
    echo [ERROR] main.py not found in "%~dp0".
    echo Run this script from the project folder.
    goto :fail
)

rem Pick the host interpreter for bootstrapping (kept outside the block below so
rem that %HOST_PY% is expanded after it has been assigned).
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

rem 2) A moved/copied .venv keeps absolute paths in its launchers and pyvenv.cfg,
rem    so verify the interpreter itself still works.
"%PYTHON%" -c "import sys" >nul 2>nul
if errorlevel 1 (
    echo [ERROR] The virtual environment "%VENV%" is broken or was moved.
    echo Delete the ".venv" folder and run this script again to rebuild it.
    goto :fail
)

rem 3) Install dependencies when pgzero/pygame are missing.
"%PYTHON%" -c "import pgzero, pygame" >nul 2>nul
if errorlevel 1 (
    echo Installing dependencies from requirements.txt ...
    "%PYTHON%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed. See the pip output above.
        goto :fail
    )
    "%PYTHON%" -c "import pgzero, pygame" >nul 2>nul
    if errorlevel 1 (
        echo [ERROR] pgzero/pygame still cannot be imported.
        echo Delete the ".venv" folder and run this script again to rebuild it.
        goto :fail
    )
)

rem 4) Run with "python -m pgzero" instead of pgzrun.exe: the exe launcher
rem    embeds an absolute interpreter path and breaks when the project is moved.
echo Starting Battle City...
"%PYTHON%" -m pgzero "main.py"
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
