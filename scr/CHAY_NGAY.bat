@echo off
setlocal
cd /d "%~dp0"
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" main.py
    goto done
)
where py >nul 2>nul
if not errorlevel 1 (
    py main.py
    goto done
)
where python >nul 2>nul
if not errorlevel 1 (
    python main.py
    goto done
)
echo Khong tim thay Python. Hay cai Python 3.10 tro len.
:done
pause
