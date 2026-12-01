@echo off
setlocal EnableExtensions

if "%~1"=="--elevated" goto :run_setup

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Requesting administrator permission to configure Odoo 19 and PostgreSQL...
    set "BAT_SELF=%~f0"
    powershell -NoProfile -Command "$p = Start-Process -FilePath $env:BAT_SELF -ArgumentList '--elevated' -Verb RunAs -Wait -PassThru; exit $p.ExitCode"
    exit /b %errorlevel%
)

:run_setup
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup_odoo_windows.ps1" -RepoRoot "%~dp0"
set "RC=%errorlevel%"
echo.
pause
exit /b %RC%
