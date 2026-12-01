@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo ============================================
echo   HotelFlow Odoo 19 - Docker Launcher
echo ============================================
echo.

where docker >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH.
    echo         Install Docker Desktop or use setup_other_pc.bat with local Odoo 19.
    pause
    exit /b 1
)

docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker daemon is not running. Start Docker Desktop and try again.
    pause
    exit /b 1
)

echo [1/2] Starting PostgreSQL 17 + Odoo 19 containers...
docker compose up -d
if errorlevel 1 (
    echo [ERROR] docker compose up failed.
    pause
    exit /b 1
)

echo [2/2] Waiting for Odoo on http://localhost:8069 ...
powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(120); $ok=$false; while((Get-Date) -lt $deadline){ try { $r=Invoke-WebRequest -Uri 'http://127.0.0.1:8069/web/login' -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop; if($r.StatusCode -lt 500){ $ok=$true; break } } catch { if($_.Exception.Response){ $ok=$true; break } Start-Sleep -Seconds 2 } }; if(-not $ok){ exit 1 }"
if errorlevel 1 (
    echo [ERROR] Odoo did not respond in time. Run "docker compose logs -f" to inspect.
    pause
    exit /b 1
)

echo [SUCCESS] Opening http://localhost:8069 ...
start "" "http://localhost:8069"
timeout /t 3 /nobreak >nul
exit /b 0
