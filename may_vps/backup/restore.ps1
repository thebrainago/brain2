# restore.ps1 — dung lai cau hinh VPS sau khi dang nhap lai, reboot hoac may moi.
# Idempotent: chay lai an toan. Khong dat lenh, khong dong terminal dang mo, khong reboot.
# Mac dinh phuc hoi tu ban public (khong co token). Dung -FromFull neu co ban Drive day du.
param(
    [string]$Source = '',
    [switch]$FromFull,
    [switch]$RegisterTasks,
    [switch]$InstallPythonPackages,
    [switch]$WhatIf
)
$ErrorActionPreference = 'Continue'
if (-not $PSBoundParameters.ContainsKey('RegisterTasks')) { $RegisterTasks = $true }

function Get-FreeMB {
    $os = Get-CimInstance Win32_OperatingSystem
    return [int][math]::Round($os.FreePhysicalMemory / 1024, 0)
}
function Say($m) { Write-Output $m }

# Resolve source: explicit, or full_staging, or public_staging, or folder of this script
if (-not $Source) {
    $here = Split-Path -Parent $MyInvocation.MyCommand.Path
    if ($FromFull -and (Test-Path 'C:\GrokWork\vps_backup\full_staging\MANIFEST.txt')) {
        $Source = 'C:\GrokWork\vps_backup\full_staging'
    } elseif (Test-Path (Join-Path $here 'grokwork')) {
        $Source = $here
    } elseif (Test-Path 'C:\GrokWork\vps_backup\public_staging\MANIFEST.txt') {
        $Source = 'C:\GrokWork\vps_backup\public_staging'
    } else {
        throw "Khong tim thay thu muc backup. Chi dinh -Source (vi du C:\GrokWork\vps_backup\full_staging hoac may_vps\backup)."
    }
}
$Source = (Resolve-Path $Source).Path
Say "SOURCE=$Source"
Say ("RAM_FREE_MB=" + (Get-FreeMB))
$isFull = $FromFull -or (Test-Path (Join-Path $Source 'GrokWork\secrets\tg_config.json')) -or (Test-Path (Join-Path $Source 'UserGrokWork\tg_config.json'))

function Copy-Tree([string]$s, [string]$d) {
    if (-not (Test-Path $s)) { return 0 }
    if ($WhatIf) { Say "WHATIF copy $s -> $d"; return 0 }
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    robocopy $s $d /E /XO /NFL /NDL /NJH /NJS /NC /NS /NP /R:1 /W:1 | Out-Null
    return 1
}

# --- folders ---
@(
    'C:\GrokWork',
    'C:\Users\Administrator\GrokWork',
    'C:\GrokWork\vps_backup',
    'C:\GrokWork\vps_backup\status',
    'C:\GrokWork\secrets'
) | ForEach-Object { New-Item -ItemType Directory -Force -Path $_ | Out-Null }

# --- GrokWork scripts ---
# public layout: Source\grokwork ; full layout: Source\GrokWork
$gwSrc = $null
if (Test-Path (Join-Path $Source 'GrokWork\he_2911')) { $gwSrc = Join-Path $Source 'GrokWork' }
elseif (Test-Path (Join-Path $Source 'grokwork\he_2911')) { $gwSrc = Join-Path $Source 'grokwork' }
if ($gwSrc) { [void](Copy-Tree $gwSrc 'C:\GrokWork') } else { Say 'WARN missing grokwork in source' }

# user GrokWork
$ugwSrc = $null
if (Test-Path (Join-Path $Source 'UserGrokWork')) { $ugwSrc = Join-Path $Source 'UserGrokWork' }
elseif (Test-Path (Join-Path $Source 'user_grokwork')) { $ugwSrc = Join-Path $Source 'user_grokwork' }
if ($ugwSrc) { [void](Copy-Tree $ugwSrc 'C:\Users\Administrator\GrokWork') }

# secrets from full backup only
if ($isFull) {
    $tg1 = Join-Path $Source 'GrokWork\secrets\tg_config.json'
    $tg2 = Join-Path $Source 'UserGrokWork\tg_config.json'
    if (Test-Path $tg1) {
        New-Item -ItemType Directory -Force -Path 'C:\GrokWork\secrets' | Out-Null
        if (-not $WhatIf) { Copy-Item $tg1 'C:\GrokWork\secrets\tg_config.json' -Force }
    }
    if (Test-Path $tg2) {
        if (-not $WhatIf) { Copy-Item $tg2 'C:\Users\Administrator\GrokWork\tg_config.json' -Force }
    }
} else {
    Say 'NOTE: ban public khong co tg_config. Dien lai bot_token va chat_id (xem RESTORE.md).'
    foreach ($p in @(
        'C:\GrokWork\secrets\tg_config.json',
        'C:\Users\Administrator\GrokWork\tg_config.json',
        'C:\GrokWork\common\tg_routes.json'
    )) {
        if (Test-Path $p) {
            $raw = Get-Content $p -Raw -ErrorAction SilentlyContinue
            if ($raw -match '__REDACTED__') {
                Say "NEED_SECRET $p (con placeholder)"
            }
        } else {
            Say "NEED_SECRET $p (thieu file)"
        }
    }
}

# --- MT5 demo EA + profiles + Common Files ---
$mt5Src = Join-Path $Source 'mt5_demo'
$demoHash = 'D0E8209F77C8CF37AD8BF550E51FF075'
$demoRoot = "C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\$demoHash"
$commonHe = 'C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\Common\Files\he2911'
if (Test-Path $mt5Src) {
    # If demo terminal data folder does not exist yet, leave files in a staging path
    if (Test-Path $demoRoot) {
        [void](Copy-Tree (Join-Path $mt5Src 'MQL5\Experts\he2911') (Join-Path $demoRoot 'MQL5\Experts\he2911'))
        [void](Copy-Tree (Join-Path $mt5Src 'MQL5\Scripts\he2911') (Join-Path $demoRoot 'MQL5\Scripts\he2911'))
        [void](Copy-Tree (Join-Path $mt5Src 'MQL5\Files\he2911') (Join-Path $demoRoot 'MQL5\Files\he2911'))
        [void](Copy-Tree (Join-Path $mt5Src 'Profiles\Charts\Default') (Join-Path $demoRoot 'Profiles\Charts\Default'))
        [void](Copy-Tree (Join-Path $mt5Src 'Profiles\Templates') (Join-Path $demoRoot 'Profiles\Templates'))
    } else {
        $stage = 'C:\GrokWork\vps_backup\mt5_demo_to_copy'
        [void](Copy-Tree $mt5Src $stage)
        Say "NOTE: chua co thu muc terminal demo $demoHash. Mo MetaTrader 5 mot lan, roi copy tu $stage."
    }
    if (Test-Path (Join-Path $mt5Src 'Common\Files\he2911')) {
        [void](Copy-Tree (Join-Path $mt5Src 'Common\Files\he2911') $commonHe)
    }
}

# --- Python packages ---
$py = 'C:\Program Files\Python312\python.exe'
$req = $null
foreach ($c in @((Join-Path $Source 'requirements.txt'), (Join-Path $Source 'inventory\pip_freeze.txt'))) {
    if (Test-Path $c) { $req = $c; break }
}
if ($InstallPythonPackages) {
    if (-not (Test-Path $py)) { Say 'WARN: chua cai Python 3.12 tai C:\Program Files\Python312' }
    elseif ($req) {
        if ($WhatIf) { Say "WHATIF pip install -r $req" }
        else { & $py -m pip install -r $req }
    }
} else {
    Say "NOTE: chay lai voi -InstallPythonPackages de cai pip tu $req"
}

# --- scheduled tasks ---
$taskDir = Join-Path $Source 'tasks'
$skip = { param($n) $n -match '^MicrosoftEdgeUpdate' -or $n -match 'CocCocUpdater' -or $n -eq 'USOCoreWorkerHealth' }
if ($RegisterTasks -and (Test-Path $taskDir)) {
    $xmls = Get-ChildItem $taskDir -Filter *.xml
    foreach ($x in $xmls) {
        $name = [IO.Path]::GetFileNameWithoutExtension($x.Name)
        if (& $skip $name) { Say "SKIP_TASK $name"; continue }
        if ($WhatIf) { Say "WHATIF register $name"; continue }
        try {
            $xml = Get-Content $x.FullName -Raw -Encoding UTF8
            Register-ScheduledTask -TaskName $name -Xml $xml -Force | Out-Null
            Say "TASK $name"
        } catch {
            Say ("TASK_FAIL " + $name + ' :: ' + $_.Exception.Message)
        }
    }
} elseif (-not $RegisterTasks) {
    Say 'NOTE: bo qua dang ky task (RegisterTasks=$false)'
}

# copy restore scripts into C:\GrokWork\vps_backup for next time
foreach ($n in @('restore.ps1','RESTORE.md','export_public.ps1','vps_backup_daily.ps1','install_backup_task.ps1')) {
    foreach ($c in @((Join-Path $Source $n), (Join-Path $Source '..\' + $n))) { }
    $p = Join-Path $Source $n
    if (Test-Path $p) {
        if (-not $WhatIf) { Copy-Item $p "C:\GrokWork\vps_backup\$n" -Force }
    }
}

Say '==== VIEC PHAI LAM TAY ===='
Say '1. Dang nhap Windows bang Administrator (AutoAdminLogon KHONG bat; reboot se dung o man hinh dang nhap).'
Say '2. Cai neu thieu: Python 3.12, MetaTrader 5, MetaTrader 5 EXNESS, XM Global MT5, Grok Bot, Fxaurum Platform, FxaurumRithmicApi.'
Say '3. Dang nhap MT5: ban demo (C:\Program Files\MetaTrader 5) tai khoan Exness demo; ban EXNESS (C:\Program Files\MetaTrader 5 EXNESS) tai khoan that — KHONG dong/sua lenh that; XM neu can.'
Say '4. Mo Fxaurum Platform va FxaurumRithmicApi roi dang nhap. Edge/Grok Bot mo neu can.'
Say '5. Neu restore tu ban public: dien bot_token/chat_id vao C:\GrokWork\secrets\tg_config.json va C:\Users\Administrator\GrokWork\tg_config.json, dien chat_id trong C:\GrokWork\common\tg_routes.json, dien demo_login trong he_config.json neu bi do.'
Say '6. Gan EA BRAIN_XuLiLenh_r5L (MQL5\Experts\he2911) len chart demo, nap profile Default (12 he). Compile neu can.'
Say '7. Bat cac task watchdog / engine khi RAM du (khong bat Strategy Tester tren VPS 4 GB).'
Say '8. KHONG dat, dong hay sua lenh tren tai khoan that.'
Say ("DONE ram_free_mb=" + (Get-FreeMB))
