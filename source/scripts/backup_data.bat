@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
.venv\Scripts\python.exe scripts\storage.py backup
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: backup_data failed. Check the messages above.
exit /b 1
