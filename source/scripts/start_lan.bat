@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
.venv\Scripts\python.exe manage.py check
if errorlevel 1 goto failed
.venv\Scripts\python.exe serve.py --lan
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: start_lan failed. Check the messages above.
exit /b 1
