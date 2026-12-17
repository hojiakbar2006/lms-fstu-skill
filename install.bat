@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title LMS-FSTU o'rnatish

echo.
echo === LMS-FSTU skill: o'rnatish ===
echo.

set "PY="
py -3 --version >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if defined PY goto :have_py
python --version >nul 2>nul
if not errorlevel 1 set "PY=python"
if defined PY goto :have_py
python3 --version >nul 2>nul
if not errorlevel 1 set "PY=python3"
if defined PY goto :have_py

if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if defined PY goto :have_py
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if defined PY goto :have_py
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
if defined PY goto :have_py

where winget >nul 2>nul
if errorlevel 1 goto :no_py

echo Python topilmadi. Winget orqali ornatilmoqda...
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if defined PY goto :have_py
py -3 --version >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if defined PY goto :have_py
goto :no_py

:no_py
echo.
echo XATO: Python topilmadi.
echo 1) https://www.python.org/downloads/ dan Python 3.12 ni ornating.
echo 2) Ornatishda "Add python.exe to PATH" katagini belgilang.
echo 3) Terminalni qayta ochib, install.bat ni yana ishga tushiring.
pause
exit /b 1

:have_py
echo Python: %PY%
%PY% --version
echo.
echo Kutubxonalar ornatilmoqda...
%PY% -m pip install --upgrade pip >nul 2>nul
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto :pip_fail

if exist "%PROGRAMFILES%\Google\Chrome\Application\chrome.exe" goto :setup
if exist "%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe" goto :setup
if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" goto :setup
echo Chrome topilmadi. Chromium ornatilmoqda (bu biroz vaqt oladi)...
%PY% -m playwright install chromium

:setup
echo.
echo === Sozlash: login, parol, obuna kaliti ===
%PY% scripts\lms_setup.py
if errorlevel 1 goto :setup_fail

echo.
echo === TAYYOR ===
echo Endi:
echo   %PY% scripts\lms_open.py
echo   %PY% scripts\lms_read.py 16171
echo.
pause
exit /b 0

:pip_fail
echo.
echo XATO: kutubxonalar ornatilmadi (pip install ishlamadi).
echo Internetni tekshirib, install.bat ni yana ishga tushiring.
pause
exit /b 1

:setup_fail
echo.
echo XATO: sozlash tugamadi. Kalit yoki login xato bolishi mumkin.
echo Tuzatib, install.bat ni yana ishga tushiring.
pause
exit /b 1
