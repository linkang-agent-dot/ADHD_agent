@echo off
chcp 65001 >nul
set PYTHONUTF8=1
title Gemini Agy Dispatch
python -X utf8 -u "%~dp0agy_chat.py" %*
if errorlevel 1 pause
