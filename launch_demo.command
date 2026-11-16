#!/bin/bash
# Double-click this file to open the pathfinding demo on macOS.
cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 was not found. Install it from https://www.python.org/downloads/"
    read -r -p "Press Enter to close."
    exit 1
fi

if ! python3 -c "import matplotlib, numpy" >/dev/null 2>&1; then
    echo "Installing the required libraries, this only happens once..."
    python3 -m pip install -r requirements.txt || {
        echo "Could not install the libraries. Check your internet connection."
        read -r -p "Press Enter to close."
        exit 1
    }
fi

echo "Opening the pathfinding demo. Close the grid window to exit."
python3 main.py || read -r -p "Press Enter to close."
