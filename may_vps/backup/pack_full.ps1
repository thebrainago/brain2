# pack_full.ps1 — build full staging (includes secrets) then zip at low priority.
# Never prints secret values. Does not reboot, does not close apps, does not touch orders.
# Skips if free RAM < 300 MB. Zip written under user home for CopyToBox.
param(
    [string]$FullDest = 'C:\GrokWork\vps_backup\full_staging',
    [string]$ZipPath = '',
    [int]$MinFreeMB = 300
)
$ErrorActionPreference = 'Continue'
function Get-FreeMB {
    $os = Get-CimInstance Win32_OperatingSystem
    return [int][math]::Round($os.FreePhysicalMemory / 1024, 0)
}
function Get-DateStamp { Get-Date -Format 'yyyyMMdd_HHmm' }

$ram0 = Get-FreeMB
if ($ram0 -lt $MinFreeMB) {
    Write-Output "SKIP ram_free_mb=$ram0 min=$MinFreeMB"
    exit 2
}
if (-not $ZipPath) {
    $ZipPath = "C:\Users\Administrator\vps_backup_xfer\VPS_WIN-2A331NBQ5CQ_$(Get-DateStamp).zip"
}

if (Test-Path $FullDest) {
    Get-ChildItem $FullDest -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
}
New-Item -ItemType Directory -Force -Path $FullDest | Out-Null

function Copy-DirFiltered([string]$src, [string]$dst, [string[]]$xd, [string[]]$xf) {
    if (-not (Test-Path $src)) { return }
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    $args = @($src, $dst, '/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NC', '/NS', '/NP', '/R:1', '/W:1')
    foreach ($d in $xd) { $args += @('/XD', $d) }
    foreach ($f in $xf) { $args += @('/XF', $f) }
    & robocopy @args | Out-Null
}

# 1) GrokWork almost complete, no feeds tick, no vps_backup recursion, no old tele backups
Get-ChildItem 'C:\GrokWork' -Directory -ErrorAction SilentlyContinue | ForEach-Object {
    if ($_.Name -eq 'vps_backup') { return }
    if ($_.Name -eq 'feeds') { return }
    if ($_.Name -like 'backup_*') { return }
    Copy-DirFiltered $_.FullName (Join-Path $FullDest "GrokWork\$($_.Name)") @('__pycache__') @('*.pyc','*.scid')
}
Get-ChildItem 'C:\GrokWork' -File -ErrorAction SilentlyContinue | ForEach-Object {
    if ($_.Length -gt 8MB) { return }
    New-Item -ItemType Directory -Force -Path (Join-Path $FullDest 'GrokWork') | Out-Null
    Copy-Item $_.FullName (Join-Path $FullDest "GrokWork\$($_.Name)") -Force
}
# feeds status/logs only
$feedsD = Join-Path $FullDest 'GrokWork\feeds'
New-Item -ItemType Directory -Force -Path $feedsD | Out-Null
Get-ChildItem 'C:\GrokWork\feeds' -File -ErrorAction SilentlyContinue | Where-Object {
    $_.Extension -match '\.(log|json|txt|lock)$'
} | ForEach-Object { Copy-Item $_.FullName (Join-Path $feedsD $_.Name) -Force }

# 2) user GrokWork including tg_config
Copy-DirFiltered 'C:\Users\Administrator\GrokWork' (Join-Path $FullDest 'UserGrokWork') @() @()

# 3) secrets already under GrokWork\secrets if copied; double-check
if (Test-Path 'C:\GrokWork\secrets') {
    Copy-DirFiltered 'C:\GrokWork\secrets' (Join-Path $FullDest 'GrokWork\secrets') @() @()
}

# 4) MT5 demo EA/profiles/he2911 + terminal list
$demoHash = 'D0E8209F77C8CF37AD8BF550E51FF075'
$demoRoot = "C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\$demoHash"
$mt5Dest = Join-Path $FullDest 'mt5_demo'
New-Item -ItemType Directory -Force -Path $mt5Dest | Out-Null
@(
    "hash=$demoHash",
    'origin=C:\Program Files\MetaTrader 5',
    'role=demo_exness_he2911',
    'EXNESS_real=53785E099C927DB68A545C249CDBCE06|C:\Program Files\MetaTrader 5 EXNESS',
    'XM=BB16F565FAAA6B23A20C26C49416FF05|C:\Program Files\XM Global MT5'
) | Set-Content -Encoding UTF8 (Join-Path $mt5Dest 'terminals.txt')
function Copy-TreeSmall([string]$s, [string]$d) {
    if (-not (Test-Path $s)) { return }
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    robocopy $s $d /E /NFL /NDL /NJH /NJS /NC /NS /NP /R:1 /W:1 | Out-Null
}
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Experts\he2911') (Join-Path $mt5Dest 'MQL5\Experts\he2911')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Scripts\he2911') (Join-Path $mt5Dest 'MQL5\Scripts\he2911')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Files\he2911') (Join-Path $mt5Dest 'MQL5\Files\he2911')
Copy-TreeSmall (Join-Path $demoRoot 'Profiles\Charts\Default') (Join-Path $mt5Dest 'Profiles\Charts\Default')
Copy-TreeSmall (Join-Path $demoRoot 'Profiles\Templates') (Join-Path $mt5Dest 'Profiles\Templates')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Profiles\Charts\Default') (Join-Path $mt5Dest 'Profiles\Charts\Default')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Profiles\Templates') (Join-Path $mt5Dest 'Profiles\Templates')
Copy-TreeSmall 'C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\Common\Files\he2911' (Join-Path $mt5Dest 'Common\Files\he2911')

# 5) small Fxaurum / Rithmic user settings (no TickDb / cache / runtime)
$fxaDest = Join-Path $FullDest 'fxaurum_rithmic_settings'
New-Item -ItemType Directory -Force -Path $fxaDest | Out-Null
$pref = 'C:\Users\Administrator\AppData\Roaming\fxaurum-platform'
foreach ($name in @('Preferences','windows.json','Local State')) {
    $p = Join-Path $pref $name
    if (Test-Path $p) { Copy-Item $p $fxaDest -Force -ErrorAction SilentlyContinue }
}
if (Test-Path 'C:\Users\Administrator\AppData\Roaming\fxaurum-platform_bak_vps') {
    Copy-DirFiltered 'C:\Users\Administrator\AppData\Roaming\fxaurum-platform_bak_vps' (Join-Path $fxaDest 'fxaurum-platform_bak_vps') @('Cache','Code Cache','GPUCache','DawnGraphiteCache','DawnWebGPUCache') @()
}
Copy-DirFiltered 'C:\Users\Administrator\AppData\Roaming\RithmicUI' (Join-Path $fxaDest 'RithmicUI') @() @()
# license.key only from Local FxaurumRithmic (not TickDb/BarDb/FlowDb)
$lic = 'C:\Users\Administrator\AppData\Local\FxaurumRithmic\license.key'
if (Test-Path $lic) {
    New-Item -ItemType Directory -Force -Path (Join-Path $fxaDest 'FxaurumRithmic') | Out-Null
    Copy-Item $lic (Join-Path $fxaDest 'FxaurumRithmic\license.key') -Force
}

# 6) scheduled task XMLs (unscrubbed — may include only principal user, still pack)
$taskDest = Join-Path $FullDest 'tasks'
New-Item -ItemType Directory -Force -Path $taskDest | Out-Null
if (Test-Path 'C:\GrokWork\vps_backup\tasks') {
    Copy-Item 'C:\GrokWork\vps_backup\tasks\*.xml' $taskDest -Force
}
# re-export current
Get-ScheduledTask | Where-Object { $_.TaskPath -notlike '\Microsoft*' } | ForEach-Object {
    $safe = ($_.TaskName -replace '[\\/:*?"<>|]', '_')
    try {
        $xml = Export-ScheduledTask -TaskName $_.TaskName -TaskPath $_.TaskPath
        [System.IO.File]::WriteAllText((Join-Path $taskDest ($safe + '.xml')), $xml)
    } catch {}
}

# 7) inventory
Copy-DirFiltered 'C:\GrokWork\vps_backup\inventory' (Join-Path $FullDest 'inventory') @() @()

# 8) copy public restore scripts if already in vps_backup
foreach ($n in @('restore.ps1','RESTORE.md','export_public.ps1','vps_backup_daily.ps1','install_backup_task.ps1','requirements.txt')) {
    $p = Join-Path 'C:\GrokWork\vps_backup' $n
    if (Test-Path $p) { Copy-Item $p $FullDest -Force }
}

# manifest without listing secret values
$all = Get-ChildItem $FullDest -Recurse -File -ErrorAction SilentlyContinue
$bytes = ($all | Measure-Object Length -Sum).Sum
$man = @()
$man += 'FULL staging (contains secrets: tg_config, tg_routes chat_id, license.key, logins in he_config)'
$man += ("when=" + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz'))
$man += ("files=" + @($all).Count + " bytes=" + $bytes)
$man += ("ram_free_mb=" + (Get-FreeMB))
$man += 'NOT included: feeds/*.scid tick data, Fxaurum TickDb/BarDb/FlowDb, RithmicUI Local runtime, Grok Bot AppData (sand-secrets), FxaurumRithmicApi exe (124MB), MT5 history/bases, MT5 EXNESS/XM chart history, Windows AutoLogon (not enabled)'
$man | Set-Content -Encoding UTF8 (Join-Path $FullDest 'MANIFEST.txt')
Write-Output ("FULL_STAGED files=" + @($all).Count + " bytes=" + $bytes + " ram=" + (Get-FreeMB))

# 9) zip at idle priority, one archive
$zipDir = Split-Path $ZipPath
if (-not (Test-Path $zipDir)) { New-Item -ItemType Directory -Force -Path $zipDir | Out-Null }
if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }

$ram1 = Get-FreeMB
if ($ram1 -lt $MinFreeMB) {
    Write-Output "SKIP_ZIP ram_free_mb=$ram1"
    exit 3
}

# Use tar.exe (bsd/libarchive) — typically lighter than Compress-Archive
$tar = "$env:WINDIR\System32\tar.exe"
if (Test-Path $tar) {
    Push-Location $FullDest
    try {
        # start at below-normal via cmd start /LOW if possible; run tar directly
        $p = Start-Process -FilePath $tar -ArgumentList @('-a','-cf', $ZipPath, '.') -WorkingDirectory $FullDest -PassThru -WindowStyle Hidden
        try { $p.PriorityClass = 'Idle' } catch {}
        $p.WaitForExit()
        Write-Output ("ZIP_EXIT=" + $p.ExitCode)
    } finally { Pop-Location }
} else {
    # fallback
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::CreateFromDirectory($FullDest, $ZipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)
    Write-Output 'ZIP_DOTNET_OK'
}

if (Test-Path $ZipPath) {
    $zs = (Get-Item $ZipPath).Length
    Write-Output ("ZIP=" + $ZipPath)
    Write-Output ("ZIP_BYTES=" + $zs)
} else {
    Write-Output 'ZIP_MISSING'
    exit 4
}
Write-Output ("RAM_FREE_AFTER=" + (Get-FreeMB))
