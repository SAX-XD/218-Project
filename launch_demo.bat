@echo off
rem Double-click this file to open the pathfinding demo on Windows.
cd /d "%~dp0"

set PY=python
where python >nul 2>nul
if errorlevel 1 set PY=py
where %PY% >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install it from https://www.python.org/downloads/
    echo and tick "Add Python to PATH" during the installation.
    pause
    exit /b 1
)

%PY% -c "import matplotlib, numpy" >nul 2>nul
if errorlevel 1 (
    echo Installing the required libraries, this only happens once...
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Could not install the libraries. Check your internet connection.
        pause
        exit /b 1
    )
)

echo Opening the pathfinding demo. Close the grid window to exit.
%PY% main.py
if errorlevel 1 pause
