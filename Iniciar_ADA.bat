@echo off
cd /d "%~dp0"
python ada.py --start --voice --mic --wake
if errorlevel 1 pause
