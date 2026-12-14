@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
if exist data\rms.sqlite3 (
    .venv\Scripts\python.exe scripts\storage.py backup
    if errorlevel 1 goto failed
)
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 goto failed
.venv\Scripts\python.exe manage.py collectstatic --noinput
if errorlevel 1 goto failed
echo For a new database run .venv\Scripts\python.exe manage.py createsuperuser OR manage.py demo for testing only.
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: init_database failed. Check the messages above.
exit /b 1
