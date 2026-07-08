@echo off
setlocal

echo === El Hareketleriyle Fare/Klavye Kontrolu - Kurulum ===
echo.

py -3.10 --version >nul 2>&1
if errorlevel 1 (
    echo HATA: Bilgisayarinizda Python 3.10 bulunamadi.
    echo.
    echo Bu proje mediapipe kutuphanesi nedeniyle Python 3.10 gerektirir
    echo ^(daha yeni surumlerle - 3.11+ - uyumlu olmayabilir^).
    echo.
    echo Lutfen https://www.python.org/downloads/release/python-31011/ adresinden
    echo Python 3.10'u indirip kurun, ardindan bu betigi tekrar calistirin.
    pause
    exit /b 1
)

echo Python 3.10 bulundu, sanal ortam olusturuluyor...
py -3.10 -m venv venv

echo Bagimliliklar kuruluyor ^(bu birkac dakika surebilir^)...
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt

echo.
echo === Kurulum tamamlandi! ===
echo Uygulamayi baslatmak icin run.bat dosyasini calistirabilirsiniz.
pause
