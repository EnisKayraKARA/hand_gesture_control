@echo off
setlocal

if not exist "venv\Scripts\python.exe" (
    echo Sanal ortam bulunamadi. Once setup.bat dosyasini calistirin.
    pause
    exit /b 1
)

cd src
..\venv\Scripts\python.exe main.py
cd ..
pause
