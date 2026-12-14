@echo off
cd /d "%~dp0"
python ada.py --start --voice 
if errorlevel 1 pause
