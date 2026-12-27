# Runs a LOCAL LupFut server with an isolated demo database (fake data only) for screen captures.
# Never points at real PG data: DB, files and keys live in $MEDIA_ROOT\demo-db\.
# Usage: powershell -File run_demo_server.ps1   -> http://localhost:4100/dashboard
$ErrorActionPreference = 'Stop'
$root = if ($env:MEDIA_ROOT) { $env:MEDIA_ROOT } else { 'D:\HirthicksVision' }
$demo = Join-Path $root 'demo-db'
# LUPFUT_SERVER = your checkout of the LupFut (PG_Automation) server folder
$server = if ($env:LUPFUT_SERVER) { $env:LUPFUT_SERVER } else { 'C:\Users\hirth\TellOS\PG_Automation\server' }
New-Item -ItemType Directory -Force $demo | Out-Null
$envFile = Join-Path $demo 'demo.env.json'
if (-not (Test-Path $envFile)) {
  $rnd = [byte[]]::new(32); [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($rnd)
  $tok = -join ((48..57 + 97..122) | Get-Random -Count 40 | ForEach-Object { [char]$_ })
  @{ DATA_ENCRYPTION_KEY = [Convert]::ToBase64String($rnd); ADMIN_TOKEN = "demo-$tok" } | ConvertTo-Json | Set-Content $envFile -Encoding utf8
}
$k = Get-Content $envFile -Raw | ConvertFrom-Json
$env:NODE_ENV = 'development'
$env:PORT = '4100'
$env:PGLITE_DIR = "$demo\pglite"
$env:LOCAL_STORAGE_DIR = "$demo\objects"
$env:DATA_ENCRYPTION_KEY = $k.DATA_ENCRYPTION_KEY
$env:ADMIN_TOKEN = $k.ADMIN_TOKEN
$env:DASHBOARD_ORIGIN = 'http://localhost:4100'
$env:PUBLIC_URL = 'http://localhost:4100'
$env:SCHEDULER_ENABLED = 'false'
Set-Location $demo   # server's .data fallback resolves here, never in the repo
& npx --prefix $server tsx (Join-Path $server 'src\index.ts')
