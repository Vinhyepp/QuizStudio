@echo off
cd /d "%~dp0"
python -X utf8 browser_chat.py
if errorlevel 1 pause
