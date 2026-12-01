@echo off
setlocal EnableExtensions

set "ODOO_URL=http://localhost:8069"

if "%~1"=="--services-only" goto :manage_services

echo ============================================
echo   HotelFlow - Start PostgreSQL and Odoo 19
echo ============================================
echo.

net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [1/3] Requesting administrator permission to manage Windows services...
    set "BAT_SELF=%~f0"
    powershell -NoProfile -Command "$p = Start-Process -FilePath $env:BAT_SELF -ArgumentList '--services-only' -Verb RunAs -Wait -PassThru; exit $p.ExitCode"
    if errorlevel 1 (
        echo [ERROR] Service startup failed or administrator permission was cancelled.
        pause
        exit /b 1
    )
) else (
    call :manage_services
    if errorlevel 1 (
        pause
        exit /b 1
    )
)

echo [2/3] Waiting for Odoo web server on port 8069...
powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(45); $ok=$false; while((Get-Date) -lt $deadline){ try { $c=New-Object System.Net.Sockets.TcpClient('127.0.0.1',8069); $c.Close(); $ok=$true; break } catch { Start-Sleep -Seconds 1 } }; if(-not $ok){ exit 1 }"
if errorlevel 1 (
    echo [ERROR] Odoo did not respond on %ODOO_URL% within 45 seconds.
    pause
    exit /b 1
)

echo [3/3] Opening %ODOO_URL% ...
start "" "%ODOO_URL%"
timeout /t 3 /nobreak >nul
exit /b 0

:manage_services
powershell -NoProfile -Command "$pg = Get-Service PostgreSQL_For_Odoo, 'postgresql-x64-*' -ErrorAction SilentlyContinue | Select-Object -First 1; if($pg -and $pg.Status -ne 'Running'){ Write-Host ('Starting ' + $pg.Name + '...'); Start-Service $pg.Name }; $odoo = Get-Service 'odoo-server-19.0', 'odoo-server-*' -ErrorAction SilentlyContinue | Select-Object -First 1; if(-not $odoo){ Write-Error 'Odoo Windows service not found. Run setup_other_pc.bat first.'; exit 1 }; if($odoo.Status -eq 'Running'){ Write-Host ('Restarting ' + $odoo.Name + '...'); Restart-Service $odoo.Name -Force } else { Write-Host ('Starting ' + $odoo.Name + '...'); Start-Service $odoo.Name }"
exit /b %errorlevel%
