@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 run.py %*
) else (
    python run.py %*
)
set "run_status=%errorlevel%"
if "%~1"=="" pause
exit /b %run_status%
