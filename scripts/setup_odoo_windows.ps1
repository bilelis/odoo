param(
    [Parameter(Mandatory = $true)]
    [string]$RepoRoot,
    [switch]$Upgrade,
    [switch]$NoLaunch
)

$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path $RepoRoot).Path.TrimEnd('\')
$AddonsDir = Join-Path $RepoRoot 'odoo_addons'

if (-not (Test-Path (Join-Path $AddonsDir 'hotel_flow\__manifest__.py'))) {
    throw "Could not find hotel_flow addon inside '$AddonsDir'."
}

function Find-OdooDirectory {
    $candidates = @()
    foreach ($base in @('C:\Program Files', 'C:\Program Files (x86)', 'C:\')) {
        if (Test-Path $base) {
            $candidates += Get-ChildItem -Path $base -Directory -Filter 'Odoo*' -ErrorAction SilentlyContinue |
                Sort-Object Name -Descending
        }
    }
    foreach ($dir in $candidates) {
        $py = Join-Path $dir.FullName 'python\python.exe'
        $bin = Join-Path $dir.FullName 'server\odoo-bin'
        $conf = Join-Path $dir.FullName 'server\odoo.conf'
        if ((Test-Path $py) -and (Test-Path $bin) -and (Test-Path $conf)) {
            return $dir.FullName
        }
    }
    return $null
}

function Find-PgBinDirectory {
    param([string]$OdooDir)
    $searchRoots = @(
        (Join-Path $OdooDir 'PostgreSQL\bin')
    )
    foreach ($pgBase in @('C:\Program Files\PostgreSQL', 'C:\Program Files (x86)\PostgreSQL')) {
        if (Test-Path $pgBase) {
            Get-ChildItem -Path $pgBase -Directory -ErrorAction SilentlyContinue |
                Sort-Object Name -Descending |
                ForEach-Object { $searchRoots += (Join-Path $_.FullName 'bin') }
        }
    }
    foreach ($binDir in $searchRoots) {
        if ((Test-Path (Join-Path $binDir 'psql.exe')) -and (Test-Path (Join-Path $binDir 'pg_isready.exe'))) {
            return $binDir
        }
    }
    return $null
}

function Read-IniOptions {
    param([string]$Path)
    $map = [ordered]@{}
    foreach ($line in (Get-Content -Path $Path -Encoding UTF8)) {
        if ($line -match '^\s*([^;#\[=]+?)\s*=\s*(.*)$') {
            $map[$matches[1].Trim()] = $matches[2].Trim()
        }
    }
    return $map
}

function Set-IniOption {
    param(
        [string]$Path,
        [string]$Key,
        [string]$Value
    )
    $lines = Get-Content -Path $Path -Encoding UTF8
    $updated = $false
    $pattern = '^\s*' + [regex]::Escape($Key) + '\s*='
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match $pattern) {
            $lines[$i] = "$Key = $Value"
            $updated = $true
            break
        }
    }
    if (-not $updated) {
        $lines += "$Key = $Value"
    }
    $utf8NoBom = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllLines($Path, $lines, $utf8NoBom)
}

function Test-OdooPgConnection {
    param(
        [string]$PythonExe,
        [string]$DbHost,
        [string]$DbPort,
        [string]$DbUser,
        [string]$DbPassword,
        [string]$DbName = 'postgres'
    )
    if (-not $DbHost) { $DbHost = 'localhost' }
    if (-not $DbPort) { $DbPort = '5432' }
    if (-not $DbUser) { return $false }

    $env:ODOO_TEST_HOST = $DbHost
    $env:ODOO_TEST_PORT = $DbPort
    $env:ODOO_TEST_USER = $DbUser
    $env:ODOO_TEST_PASS = $DbPassword
    $env:ODOO_TEST_DB = $DbName
    try {
        & $PythonExe -c "import os, psycopg2; c=psycopg2.connect(host=os.environ['ODOO_TEST_HOST'], port=int(os.environ['ODOO_TEST_PORT']), user=os.environ['ODOO_TEST_USER'], password=os.environ['ODOO_TEST_PASS'], dbname=os.environ['ODOO_TEST_DB']); c.close()" 2>$null
        return ($LASTEXITCODE -eq 0)
    } finally {
        Remove-Item Env:ODOO_TEST_HOST, Env:ODOO_TEST_PORT, Env:ODOO_TEST_USER, Env:ODOO_TEST_PASS, Env:ODOO_TEST_DB -ErrorAction SilentlyContinue
    }
}

function Get-FreePort {
    param([int[]]$Preferred = @(5433, 5434, 5435, 5436))
    $used = @{}
    Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | ForEach-Object { $used[$_.LocalPort] = $true }
    foreach ($p in $Preferred) {
        if (-not $used.ContainsKey($p)) { return $p }
    }
    throw "No free port available among $($Preferred -join ', ')."
}

function Find-ServiceByPrefix {
    param([string[]]$NamesOrWildcards)
    foreach ($pat in $NamesOrWildcards) {
        $svc = Get-Service -Name $pat -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($svc) { return $svc }
    }
    return $null
}

Write-Host "=== HotelFlow Odoo 19 - Windows PC Setup ===" -ForegroundColor Cyan

$OdooDir = Find-OdooDirectory
if (-not $OdooDir) {
    $manual = Read-Host "Odoo 19 was not auto-detected. Enter full path to Odoo 19 folder (or press Enter to abort)"
    if ($manual -and (Test-Path (Join-Path $manual 'server\odoo-bin'))) {
        $OdooDir = $manual.TrimEnd('\')
    } else {
        throw "Odoo 19 installation not found. Install Odoo 19 Community first, or run start_docker.bat with Docker Desktop."
    }
}
Write-Host "[1/6] Odoo directory: $OdooDir"

$OdooPython = Join-Path $OdooDir 'python\python.exe'
$OdooBin = Join-Path $OdooDir 'server\odoo-bin'
$OdooConf = Join-Path $OdooDir 'server\odoo.conf'
$OdooBaseAddons = Join-Path $OdooDir 'server\odoo\addons'

$PgBinDir = Find-PgBinDirectory -OdooDir $OdooDir
if (-not $PgBinDir) {
    throw "PostgreSQL binaries (psql.exe / pg_isready.exe) were not found. Install PostgreSQL or Odoo All-In-One."
}
Write-Host "[2/6] PostgreSQL tools: $PgBinDir"

$opts = Read-IniOptions -Path $OdooConf
$dbHost = if ($opts['db_host']) { $opts['db_host'] } else { 'localhost' }
$dbPort = if ($opts['db_port']) { $opts['db_port'] } else { '5432' }
$dbUser = if ($opts['db_user']) { $opts['db_user'] } else { 'openpg' }
$dbPass = if ($opts['db_password']) { $opts['db_password'] } else { '' }

$pgService = Find-ServiceByPrefix @('PostgreSQL_For_Odoo', 'postgresql-x64-*')
$odooService = Find-ServiceByPrefix @('odoo-server-19.0', 'odoo-server-*')

if ($pgService -and $pgService.Status -ne 'Running') {
    Write-Host "      Starting service $($pgService.Name)..."
    Start-Service -Name $pgService.Name
}

$pgConnected = Test-OdooPgConnection -PythonExe $OdooPython -DbHost $dbHost -DbPort $dbPort -DbUser $dbUser -DbPassword $dbPass
if (-not $pgConnected -and $dbUser -eq 'openpg' -and $dbPass -eq '') {
    if (Test-OdooPgConnection -PythonExe $OdooPython -DbHost $dbHost -DbPort $dbPort -DbUser 'openpg' -DbPassword 'openpgpwd') {
        $dbPass = 'openpgpwd'
        $pgConnected = $true
    }
}

if (-not $pgConnected) {
    $dedicatedSvc = Get-Service -Name 'PostgreSQL_For_Odoo' -ErrorAction SilentlyContinue
    if ($dedicatedSvc) {
        if ($dedicatedSvc.Status -ne 'Running') { Start-Service -Name 'PostgreSQL_For_Odoo' }
        $dedData = Join-Path $OdooDir 'PostgreSQL\data\postgresql.conf'
        if (Test-Path $dedData) {
            $portMatch = Select-String -Path $dedData -Pattern '^\s*port\s*=\s*(\d+)' | Select-Object -First 1
            if ($portMatch) { $dbPort = $portMatch.Matches[0].Groups[1].Value }
        }
        $dbHost = 'localhost'
        $dbUser = 'openpg'
        $dbPass = 'openpgpwd'
        $pgConnected = Test-OdooPgConnection -PythonExe $OdooPython -DbHost $dbHost -DbPort $dbPort -DbUser $dbUser -DbPassword $dbPass
        $pgService = $dedicatedSvc
    }
}

if (-not $pgConnected) {
    $initdbExe = Join-Path $PgBinDir 'initdb.exe'
    $pgCtlExe = Join-Path $PgBinDir 'pg_ctl.exe'
    $psqlExe = Join-Path $PgBinDir 'psql.exe'
    if (-not ((Test-Path $initdbExe) -and (Test-Path $pgCtlExe))) {
        throw "Could not connect to PostgreSQL and initdb/pg_ctl were not found in '$PgBinDir'."
    }
    $newPort = Get-FreePort
    $dataDir = Join-Path $OdooDir 'PostgreSQL\data'
    if (Test-Path $dataDir) {
        throw "Dedicated PostgreSQL directory '$dataDir' already exists, but authentication failed. Check PostgreSQL credentials in '$OdooConf'."
    }
    Write-Host "[3/6] Creating dedicated PostgreSQL cluster for Odoo on port $newPort..."
    New-Item -ItemType Directory -Path $dataDir -Force | Out-Null
    $me = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    & icacls.exe $dataDir /grant "*${me}:(OI)(CI)F" /grant "*S-1-5-18:(OI)(CI)F" /grant "*S-1-5-32-544:(OI)(CI)F" /grant "*S-1-3-0:(OI)(CI)F" | Out-Null

    $pwFile = Join-Path $env:TEMP ("pgpw_" + [guid]::NewGuid().ToString('N') + '.tmp')
    Set-Content -Path $pwFile -Value 'openpgpwd' -NoNewline -Encoding Ascii
    $pgRoot = Split-Path $PgBinDir -Parent
    Push-Location $pgRoot
    try {
        & $initdbExe --pgdata="$dataDir" --username=postgres --encoding=UTF8 --locale=C --pwfile="$pwFile" --auth=scram-sha-256
        if ($LASTEXITCODE -ne 0) { throw "initdb.exe failed with code $LASTEXITCODE" }
    } finally {
        Pop-Location
        Remove-Item $pwFile -Force -ErrorAction SilentlyContinue
    }

    $pgConf = Join-Path $dataDir 'postgresql.conf'
    $lines = Get-Content $pgConf
    $lines = $lines -replace '^#?listen_addresses\s*=.*', "listen_addresses = '*'" `
                    -replace '^#?port\s*=.*', "port = $newPort" `
                    -replace '^#?log_destination\s*=.*', "log_destination = 'stderr'" `
                    -replace '^#?logging_collector\s*=.*', 'logging_collector = on' `
                    -replace '^#?log_line_prefix\s*=.*', "log_line_prefix = '%t '"
    Set-Content -Path $pgConf -Value $lines -Encoding Ascii
    New-Item -ItemType Directory -Path (Join-Path $dataDir 'log') -Force | Out-Null

    & $pgCtlExe register -N 'PostgreSQL_For_Odoo' -D "$dataDir" -S auto
    if ($LASTEXITCODE -ne 0) { throw "pg_ctl.exe register failed with code $LASTEXITCODE" }
    Start-Service -Name 'PostgreSQL_For_Odoo'
    & (Join-Path $PgBinDir 'pg_isready.exe') -h localhost -p $newPort | Out-Null

    $env:PGPASSWORD = 'openpgpwd'
    try {
        & $psqlExe -w -U postgres -h localhost -p $newPort -d postgres -c "CREATE ROLE openpg WITH CREATEDB NOSUPERUSER NOCREATEROLE LOGIN PASSWORD 'openpgpwd';"
        if ($LASTEXITCODE -ne 0) { throw "CREATE ROLE openpg failed." }
    } finally {
        Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
    }

    $dbHost = 'localhost'
    $dbPort = "$newPort"
    $dbUser = 'openpg'
    $dbPass = 'openpgpwd'
    $pgService = Get-Service -Name 'PostgreSQL_For_Odoo'
    $pgConnected = Test-OdooPgConnection -PythonExe $OdooPython -DbHost $dbHost -DbPort $dbPort -DbUser $dbUser -DbPassword $dbPass
    if (-not $pgConnected) { throw "PostgreSQL authentication verification failed after cluster creation." }
} else {
    Write-Host "[3/6] Verified PostgreSQL connection ($dbUser@${dbHost}:$dbPort)."
}

# Update addons_path cleanly (keep base addons + existing valid dirs + this repo's odoo_addons)
$existingPaths = @()
if ($opts['addons_path']) {
    foreach ($p in ($opts['addons_path'] -split ',')) {
        $trimmed = $p.Trim()
        if (-not $trimmed) { continue }
        if ($trimmed -ieq $AddonsDir) { continue }
        if (($trimmed -like '*\odoo_addons') -and -not (Test-Path $trimmed)) { continue }
        if (Test-Path $trimmed) { $existingPaths += $trimmed }
    }
}
if (-not ($existingPaths | Where-Object { $_ -ieq $OdooBaseAddons })) {
    $existingPaths = @($OdooBaseAddons) + $existingPaths
}
$finalAddonsPath = ($existingPaths + @($AddonsDir)) -join ','

Write-Host "[4/6] Updating $OdooConf..."
Set-IniOption -Path $OdooConf -Key 'addons_path' -Value $finalAddonsPath
Set-IniOption -Path $OdooConf -Key 'pg_path' -Value $PgBinDir
Set-IniOption -Path $OdooConf -Key 'db_host' -Value $dbHost
Set-IniOption -Path $OdooConf -Key 'db_port' -Value $dbPort
Set-IniOption -Path $OdooConf -Key 'db_user' -Value $dbUser
Set-IniOption -Path $OdooConf -Key 'db_password' -Value $dbPass
if (-not $opts['admin_passwd']) {
    Set-IniOption -Path $OdooConf -Key 'admin_passwd' -Value 'admin'
}

if ($odooService -and $pgService) {
    & sc.exe config $odooService.Name depend= $pgService.Name | Out-Null
}

# Check if 'hotel' database exists and has hotel_flow installed
$env:ODOO_TEST_HOST = $dbHost
$env:ODOO_TEST_PORT = $dbPort
$env:ODOO_TEST_USER = $dbUser
$env:ODOO_TEST_PASS = $dbPass
try {
    $pyCheck = @'
import os, psycopg2
c = psycopg2.connect(
    host=os.environ['ODOO_TEST_HOST'],
    port=int(os.environ['ODOO_TEST_PORT']),
    user=os.environ['ODOO_TEST_USER'],
    password=os.environ['ODOO_TEST_PASS'],
    dbname='postgres',
)
cur = c.cursor()
cur.execute('SELECT 1 FROM pg_database WHERE datname = %s', ('hotel',))
has_db = cur.fetchone() is not None
c.close()
if not has_db:
    print('MISSING_DB')
else:
    c2 = psycopg2.connect(
        host=os.environ['ODOO_TEST_HOST'],
        port=int(os.environ['ODOO_TEST_PORT']),
        user=os.environ['ODOO_TEST_USER'],
        password=os.environ['ODOO_TEST_PASS'],
        dbname='hotel',
    )
    cur2 = c2.cursor()
    cur2.execute('SELECT state FROM ir_module_module WHERE name = %s', ('hotel_flow',))
    row = cur2.fetchone()
    c2.close()
    print('MODULE:' + (row[0] if row else 'none'))
'@
    $dbState = (($pyCheck | & $OdooPython -) | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or -not $dbState) {
        throw "Failed to inspect PostgreSQL database state."
    }
} finally {
    Remove-Item Env:ODOO_TEST_HOST, Env:ODOO_TEST_PORT, Env:ODOO_TEST_USER, Env:ODOO_TEST_PASS -ErrorAction SilentlyContinue
}

if ($dbState -eq 'MISSING_DB') {
    Write-Host "[5/6] Creating database 'hotel' and installing hotel_flow (this takes ~20-40s)..."
    & $OdooPython $OdooBin -c $OdooConf -d hotel -i hotel_flow --stop-after-init
    if ($LASTEXITCODE -ne 0) { throw "Failed to initialize database 'hotel' with hotel_flow." }
} elseif ($dbState -ne 'MODULE:installed') {
    Write-Host "[5/6] Installing hotel_flow in existing 'hotel' database..."
    & $OdooPython $OdooBin -c $OdooConf -d hotel -i hotel_flow --stop-after-init
    if ($LASTEXITCODE -ne 0) { throw "Failed to install hotel_flow in 'hotel'." }
} elseif ($Upgrade) {
    Write-Host "[5/6] Upgrading hotel_flow in 'hotel' database..."
    & $OdooPython $OdooBin -c $OdooConf -d hotel -u hotel_flow --stop-after-init
    if ($LASTEXITCODE -ne 0) { throw "Failed to upgrade hotel_flow in 'hotel'." }
} else {
    Write-Host "[5/6] Database 'hotel' already has hotel_flow installed."
}

if (-not $NoLaunch -and $odooService) {
    Write-Host "[6/6] Restarting $($odooService.Name)..."
    if ((Get-Service -Name $odooService.Name).Status -eq 'Running') {
        Restart-Service -Name $odooService.Name -Force
    } else {
        Start-Service -Name $odooService.Name
    }
    $httpPort = if ($opts['http_port']) { $opts['http_port'] } else { '8069' }
    $deadline = (Get-Date).AddSeconds(45)
    $ready = $false
    while ((Get-Date) -lt $deadline) {
        try {
            $tcp = New-Object System.Net.Sockets.TcpClient('127.0.0.1', [int]$httpPort)
            $tcp.Close()
            $ready = $true
            break
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    if ($ready) {
        Write-Host "[SUCCESS] Odoo is running at http://localhost:$httpPort (default login if newly initialized: admin / admin)" -ForegroundColor Green
        Start-Process "http://localhost:$httpPort"
    } else {
        Write-Warning "Odoo service started, but port $httpPort did not respond within 45s. Check $OdooDir\server\odoo.log."
    }
} else {
    Write-Host "[6/6] Setup verification complete." -ForegroundColor Green
}
