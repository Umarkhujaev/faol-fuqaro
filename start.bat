@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Faol Fuqaro bot
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  echo Python topilmadi. https://www.python.org/downloads/ dan o'rnating va "Add python.exe to PATH" belgisini qo'ying.> start.log
  type start.log
  pause
  exit /b
)
echo Python: %PY%> start.log
if not exist .venv\Scripts\python.exe (
  echo Birinchi ishga tushirish: kutubxonalar o'rnatilmoqda...
  %PY% -m venv .venv >> start.log 2>&1
)
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt >> start.log 2>&1
echo pip tugadi: %errorlevel%>> start.log
echo.
echo Bot ishga tushdi. Oynani yopsangiz bot to'xtaydi.
echo Boshqaruv paneli: http://localhost:8080
start "" cmd /c "timeout /t 10 >nul & start http://localhost:8080"
".venv\Scripts\python.exe" bot.py
echo Bot to'xtadi: %errorlevel%>> start.log
pause
