# export_public.ps1 — refresh secret-free staging. Safe to run daily at 03:00.
# Never prints secret values. Skips if free RAM < 300 MB.
param(
    [string]$Dest = 'C:\GrokWork\vps_backup\public_staging',
    [string]$StatusFile = 'C:\GrokWork\vps_backup\status\last_backup.json',
    [int]$MinFreeMB = 300
)
$ErrorActionPreference = 'Continue'
$Error.Clear()

function Get-FreeMB {
    $os = Get-CimInstance Win32_OperatingSystem
    return [int][math]::Round($os.FreePhysicalMemory / 1024, 0)
}
function Write-Status([hashtable]$h) {
    $dir = Split-Path $StatusFile
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    $h.when = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz')
    $h.ram_free_mb = Get-FreeMB
    ($h | ConvertTo-Json -Depth 6) | Set-Content -Encoding UTF8 $StatusFile
}

$ram0 = Get-FreeMB
if ($ram0 -lt $MinFreeMB) {
    Write-Output "SKIP ram_free_mb=$ram0 min=$MinFreeMB"
    Write-Status @{ ok = $false; reason = 'low_ram'; ram_free_mb_start = $ram0 }
    exit 2
}

# --- helpers ---
function Test-SecretKeyName([string]$name) {
    $n = $name.ToLower()
    $exact = @('token','bot_token','api_token','password','passwd','secret','api_key','apikey','chat_id','chatid','authorization','login','demo_login','license','license_key')
    if ($exact -contains $n) { return $true }
    if ($n -match '(token|password|passwd|secret|api_key|apikey|chat_id|chatid)$') { return $true }
    return $false
}

function Scrub-JsonObject($obj) {
    if ($null -eq $obj) { return $obj }
    if ($obj -is [System.Collections.IList]) {
        $arr = @()
        foreach ($el in $obj) { $arr += ,(Scrub-JsonObject $el) }
        return $arr
    }
    if ($obj -is [System.Management.Automation.PSCustomObject]) {
        $out = [ordered]@{}
        foreach ($p in $obj.PSObject.Properties) {
            if (Test-SecretKeyName $p.Name) {
                $out[$p.Name] = '__REDACTED__'
            } else {
                $out[$p.Name] = Scrub-JsonObject $p.Value
            }
        }
        return [pscustomobject]$out
    }
    return $obj
}

function Scrub-JsonFile([string]$path) {
    try {
        $raw = Get-Content $path -Raw -Encoding UTF8
        $obj = $raw | ConvertFrom-Json
        $scrubbed = Scrub-JsonObject $obj
        $json = $scrubbed | ConvertTo-Json -Depth 20
        [System.IO.File]::WriteAllText($path, $json)
    } catch {
        # leave file, but if it looks like a secrets file by name, replace with placeholder
        if ((Split-Path $path -Leaf) -match '(?i)tg_config|secrets') {
            '{"_comment":"secret file removed from public export"}' | Set-Content -Encoding UTF8 $path
        }
    }
}

function Scrub-TextFile([string]$path) {
    try {
        $c = [System.IO.File]::ReadAllText($path)
        $c2 = [regex]::Replace($c, '\d{8,}:[A-Za-z0-9_-]{20,}', '[REDACTED_TOKEN]')
        $c2 = [regex]::Replace($c2, '(?i)(bot_token|api_token|password|passwd|secret|api_key)\s*[:=]\s*\S+', '$1=__REDACTED__')
        $c2 = [regex]::Replace($c2, '(?i)(chat_id)("?\s*[:=]\s*)-?\d{6,}', '$1$2__REDACTED__')
        if ($c2 -ne $c) { [System.IO.File]::WriteAllText($path, $c2) }
    } catch {}
}

function Scrub-XmlFile([string]$path) {
    try {
        $c = [System.IO.File]::ReadAllText($path)
        $c2 = [regex]::Replace($c, '(?is)<(Password|PassWord)>[^<]*</\1>', '<$1></$1>')
        $c2 = [regex]::Replace($c2, '\d{8,}:[A-Za-z0-9_-]{20,}', '[REDACTED_TOKEN]')
        if ($c2 -ne $c) { [System.IO.File]::WriteAllText($path, $c2) }
    } catch {}
}

function Copy-DirFiltered([string]$src, [string]$dst, [string[]]$xd, [string[]]$xf) {
    if (-not (Test-Path $src)) { return }
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    $args = @($src, $dst, '/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NC', '/NS', '/NP', '/R:1', '/W:1')
    foreach ($d in $xd) { $args += @('/XD', $d) }
    foreach ($f in $xf) { $args += @('/XF', $f) }
    & robocopy @args | Out-Null
}

# Recreate dest cleanly but keep the folder
if (Test-Path $Dest) {
    Get-ChildItem $Dest -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
}
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
$copied = 0

# --- 1) inventory refresh (light) ---
$inv = Join-Path $Dest 'inventory'
New-Item -ItemType Directory -Force -Path $inv | Out-Null
$srcInv = 'C:\GrokWork\vps_backup\inventory'
if (Test-Path $srcInv) {
    Copy-Item (Join-Path $srcInv '*') $inv -Force -ErrorAction SilentlyContinue
    # do not include json_keys_only (may contain message text) or secret_files_names in public? names are ok
    Remove-Item (Join-Path $inv 'json_keys_only.txt') -Force -ErrorAction SilentlyContinue
}

# current pip freeze + ram
$py = 'C:\Program Files\Python312\python.exe'
if (Test-Path $py) {
    try { & $py -m pip freeze | Set-Content -Encoding UTF8 (Join-Path $inv 'pip_freeze.txt') } catch {}
}
("when=" + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz')) | Set-Content -Encoding UTF8 (Join-Path $inv 'export_when.txt')
("ram_free_mb=" + (Get-FreeMB)) | Add-Content -Encoding UTF8 (Join-Path $inv 'export_when.txt')

# --- 2) scheduled tasks, scrubbed ---
$taskDest = Join-Path $Dest 'tasks'
New-Item -ItemType Directory -Force -Path $taskDest | Out-Null
$skipTaskNames = @()
$tasks = Get-ScheduledTask | Where-Object {
    $_.TaskPath -notlike '\Microsoft*' -and
    $_.TaskName -notmatch '^MicrosoftEdgeUpdate' -and
    $_.TaskPath -notlike '\CocCocUser*' -and
    $_.TaskName -notmatch 'CocCocUpdater'
}
$taskList = @()
foreach ($t in ($tasks | Sort-Object TaskPath, TaskName)) {
    $safe = ($t.TaskName -replace '[\\/:*?"<>|]', '_')
    $out = Join-Path $taskDest ($safe + '.xml')
    try {
        $xml = Export-ScheduledTask -TaskName $t.TaskName -TaskPath $t.TaskPath
        [System.IO.File]::WriteAllText($out, $xml)
        Scrub-XmlFile $out
        $copied++
        $info = $null
        try { $info = $t | Get-ScheduledTaskInfo } catch {}
        $taskList += ("{0}{1} State={2}" -f $t.TaskPath, $t.TaskName, $t.State)
    } catch {}
}
$taskList | Set-Content -Encoding UTF8 (Join-Path $inv 'tasks_list.txt')

# --- 3) GrokWork scripts/configs/state (no feeds tick data, no secrets raw) ---
$gwDest = Join-Path $Dest 'grokwork'
$excludeDirs = @(
    'feeds','vps_backup','__pycache__','.git',
    'backup_20261201_0831_tele','backup_20261201_0833_tele','backup_20261201_0838_tele',
    'backup_20261201_084345_v4','backup_20261201_084952_v6','backup_20261201_085913_v7',
    'backup_20261201_090909_v9','secrets'
)
$excludeFiles = @('*.pyc','*.scid','*.pkl','tg_config.json')
# copy each top-level dir except excluded
Get-ChildItem 'C:\GrokWork' -Directory -ErrorAction SilentlyContinue | ForEach-Object {
    if ($excludeDirs -contains $_.Name) { return }
    if ($_.Name -like 'backup_*') { return }
    Copy-DirFiltered $_.FullName (Join-Path $gwDest $_.Name) @('__pycache__','feeds') $excludeFiles
}
# root-level files in GrokWork
Get-ChildItem 'C:\GrokWork' -File -ErrorAction SilentlyContinue | ForEach-Object {
    if ($_.Name -eq 'tg_config.json') { return }
    if ($_.Length -gt 8MB) { return }
    New-Item -ItemType Directory -Force -Path $gwDest | Out-Null
    Copy-Item $_.FullName (Join-Path $gwDest $_.Name) -Force
}

# feeds: status + logs only (no .scid tick files)
$feedsD = Join-Path $gwDest 'feeds'
New-Item -ItemType Directory -Force -Path $feedsD | Out-Null
Get-ChildItem 'C:\GrokWork\feeds' -File -ErrorAction SilentlyContinue | Where-Object {
    $_.Extension -match '\.(log|json|txt|lock)$' -or $_.Name -match 'status'
} | ForEach-Object { Copy-Item $_.FullName (Join-Path $feedsD $_.Name) -Force }

# scrub json + text in public grokwork
if (Test-Path $gwDest) {
    Get-ChildItem $gwDest -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
        $ext = $_.Extension.ToLower()
        if ($ext -eq '.json') { Scrub-JsonFile $_.FullName }
        elseif ($ext -match '\.(ps1|py|txt|ini|cfg|log|md|xml|yml|yaml)$') { Scrub-TextFile $_.FullName }
        $script:copied++
    }
}

# --- 4) user GrokWork (scripts, not tg_config) ---
$ugw = 'C:\Users\Administrator\GrokWork'
$ugwDest = Join-Path $Dest 'user_grokwork'
New-Item -ItemType Directory -Force -Path $ugwDest | Out-Null
if (Test-Path $ugw) {
    Get-ChildItem $ugw -File -ErrorAction SilentlyContinue | ForEach-Object {
        if ($_.Name -eq 'tg_config.json') { return }
        Copy-Item $_.FullName (Join-Path $ugwDest $_.Name) -Force
        if ($_.Extension -match '\.(json|ps1|log|txt)$') {
            if ($_.Extension -eq '.json') { Scrub-JsonFile (Join-Path $ugwDest $_.Name) }
            else { Scrub-TextFile (Join-Path $ugwDest $_.Name) }
        }
        $copied++
    }
}

# --- 5) MT5 demo: EA, launcher sources, Default profile, Common\Files\he2911 ---
$demoHash = 'D0E8209F77C8CF37AD8BF550E51FF075'
$demoRoot = "C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\$demoHash"
$mt5Dest = Join-Path $Dest 'mt5_demo'
New-Item -ItemType Directory -Force -Path $mt5Dest | Out-Null
@(
    "hash=$demoHash",
    'origin=C:\Program Files\MetaTrader 5',
    'role=demo_exness_he2911'
) | Set-Content -Encoding UTF8 (Join-Path $mt5Dest 'terminal.txt')
# also list all terminals
@(
    'D0E8209F77C8CF37AD8BF550E51FF075|C:\Program Files\MetaTrader 5|demo',
    '53785E099C927DB68A545C249CDBCE06|C:\Program Files\MetaTrader 5 EXNESS|real_exness',
    'BB16F565FAAA6B23A20C26C49416FF05|C:\Program Files\XM Global MT5|xm'
) | Set-Content -Encoding UTF8 (Join-Path $mt5Dest 'terminals.tsv')

function Copy-TreeSmall([string]$s, [string]$d) {
    if (-not (Test-Path $s)) { return }
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    robocopy $s $d /E /NFL /NDL /NJH /NJS /NC /NS /NP /R:1 /W:1 /XF *.pyc /XD __pycache__ | Out-Null
}

Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Experts\he2911') (Join-Path $mt5Dest 'MQL5\Experts\he2911')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Scripts\he2911') (Join-Path $mt5Dest 'MQL5\Scripts\he2911')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Files\he2911') (Join-Path $mt5Dest 'MQL5\Files\he2911')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Profiles\Charts\Default') (Join-Path $mt5Dest 'Profiles\Charts\Default')
Copy-TreeSmall (Join-Path $demoRoot 'MQL5\Profiles\Templates') (Join-Path $mt5Dest 'Profiles\Templates')
# Profiles may live under Profiles not MQL5\Profiles
Copy-TreeSmall (Join-Path $demoRoot 'Profiles\Charts\Default') (Join-Path $mt5Dest 'Profiles\Charts\Default')
Copy-TreeSmall (Join-Path $demoRoot 'Profiles\Templates') (Join-Path $mt5Dest 'Profiles\Templates')
Copy-TreeSmall 'C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\Common\Files\he2911' (Join-Path $mt5Dest 'Common\Files\he2911')
# launcher sources already in grokwork\he_2911\mql5

# --- 6) trimmed logs (last 200 lines, scrubbed) ---
$logDest = Join-Path $Dest 'logs_trimmed'
New-Item -ItemType Directory -Force -Path $logDest | Out-Null
$logFiles = Get-ChildItem 'C:\GrokWork','C:\Users\Administrator\GrokWork' -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object {
        $_.FullName -notmatch '\\vps_backup\\' -and
        ($_.Extension -match '\.(log|out|err)$') -and
        $_.LastWriteTime -gt (Get-Date).AddDays(-7) -and
        $_.Length -lt 20MB
    }
foreach ($lf in $logFiles) {
    $rel = $lf.FullName -replace '^[A-Za-z]:\\','' -replace '[\\/:*?"<>|]', '_'
    if ($rel.Length -gt 140) { $rel = $rel.Substring($rel.Length-140) }
    $out = Join-Path $logDest $rel
    try {
        $lines = Get-Content $lf.FullName -Tail 200 -ErrorAction Stop
        $lines | Set-Content -Encoding UTF8 $out
        Scrub-TextFile $out
    } catch {}
}

# --- 7) requirements ---
if (Test-Path (Join-Path $inv 'pip_freeze.txt')) {
    Copy-Item (Join-Path $inv 'pip_freeze.txt') (Join-Path $Dest 'requirements.txt') -Force
}

# copy restore tooling into staging
foreach ($n in @('restore.ps1','RESTORE.md','export_public.ps1','vps_backup_daily.ps1','install_backup_task.ps1','pack_full.ps1')) {
    $p = Join-Path "C:\GrokWork\vps_backup" $n
    if (Test-Path $p) { Copy-Item $p (Join-Path $Dest $n) -Force }
}
# --- manifest ---
$manifest = @()
$manifest += "public_staging secret-free export"
$manifest += ("when=" + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz'))
$manifest += ("ram_free_mb=" + (Get-FreeMB))
$all = Get-ChildItem $Dest -Recurse -File -ErrorAction SilentlyContinue
$bytes = ($all | Measure-Object Length -Sum).Sum
$manifest += ("files=" + @($all).Count + " bytes=" + $bytes)
$manifest | Set-Content -Encoding UTF8 (Join-Path $Dest 'MANIFEST.txt')

Write-Status @{
    ok = $true
    kind = 'public'
    dest = $Dest
    files = @($all).Count
    bytes = $bytes
    ram_free_mb_start = $ram0
}
Write-Output ("OK files=" + @($all).Count + " bytes=" + $bytes + " ram=" + (Get-FreeMB))
