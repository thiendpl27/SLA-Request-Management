@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
py -3.12 -c "import platform,sys; assert platform.machine().upper() in ('AMD64','X86_64') and sys.maxsize>2**32"
if errorlevel 1 goto failed
py -3.12 -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --no-index --find-links=wheelhouse -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe manage.py collectstatic --noinput
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: setup_offline failed. Check the messages above.
exit /b 1
