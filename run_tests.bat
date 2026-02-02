@echo off
setlocal
set PYTHONIOENCODING=utf-8
set HEADLESS=0
set WAIT=20
pytest -q -s
pause
