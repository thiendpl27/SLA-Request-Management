@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
.venv\Scripts\python.exe scripts\storage.py restore
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: restore_data failed. Check the messages above.
exit /b 1
