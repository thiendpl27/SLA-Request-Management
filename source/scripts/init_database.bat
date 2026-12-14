@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 goto failed
.venv\Scripts\python.exe manage.py collectstatic --noinput
if errorlevel 1 goto failed
echo For a new database run .venv\Scripts\python.exe manage.py createsuperuser to create an administrator.
echo For demonstration templates run .venv\Scripts\python.exe manage.py demo_templates.
echo Alternatively, on an empty test database only, run .venv\Scripts\python.exe manage.py demo.
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: init_database failed. Check the messages above.
exit /b 1
