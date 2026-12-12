@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
py -3.12 -m pip download --only-binary=:all: --platform win_amd64 --python-version 312 --implementation cp --abi cp312 -r requirements.txt -d wheelhouse
if errorlevel 1 goto failed
exit /b 0
:failed
echo ERROR: prepare_offline failed. Check the messages above.
exit /b 1
