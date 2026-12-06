#!/bin/bash
# One-step setup and launch.
# First run: makes a private Python environment in .venv and installs rumps.
# Every run: starts the app in the background so you can close Terminal.
# Use ./run.sh --debug to keep it in the foreground and see errors.

cd "$(dirname "$0")" || exit 1

if [ ! -d .venv ]; then
  echo "First run: setting up (takes about a minute)..."
  python3 -m venv .venv || { echo "python3 not found. Run: xcode-select --install"; exit 1; }
  .venv/bin/pip install --quiet --upgrade pip
  .venv/bin/pip install --quiet -r requirements.txt || exit 1
fi

if [ "$1" = "--debug" ]; then
  .venv/bin/python app.py
else
  nohup .venv/bin/python app.py >/dev/null 2>&1 &
  echo "Chomp is in your menu bar. Quit it from its menu."
fi
