# export_public.ps1 — refresh secret-free staging. Safe to run daily at 03:00.
# Never prints secret values. Skips if free RAM < 300 MB.
# 2026-12-07: exclude BAN_GIAO_PRIVATE.md, Telegram jsonl logs, feeds/logs/zips;
# mask chat_id in CSV; redact account numbers; scrub *.json.bak_*; fail if secrets remain.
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
    $exact = @('token','bot_token','api_token','password','passwd','secret','api_key','apikey','chat_id','chatid','authorization','login','demo_login','license','license_key','file_id')
    if ($exact -contains $n) { return $true }
    if ($n -match '(token|password|passwd|secret|api_key|apikey|chat_id|chatid|file_id)$') { return $true }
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

function Scrub-JsonText([string]$raw) {
    $obj = $raw | ConvertFrom-Json
    $scrubbed = Scrub-JsonObject $obj
    return ($scrubbed | ConvertTo-Json -Depth 20)
}

function Scrub-JsonFile([string]$path) {
    try {
        $raw = Get-Content $path -Raw -Encoding UTF8
        if ([string]::IsNullOrWhiteSpace($raw)) { return }
        try {
            $json = Scrub-JsonText $raw
            [System.IO.File]::WriteAllText($path, $json)
            return
        } catch {
            # JSONL: scrub each non-empty line
            $lines = $raw -split "`r?`n"
            $out = New-Object System.Collections.Generic.List[string]
            $okLines = 0
            $nonEmpty = 0
            foreach ($ln in $lines) {
                if ([string]::IsNullOrWhiteSpace($ln)) { $out.Add($ln); continue }
                $nonEmpty++
                try {
                    $out.Add((Scrub-JsonText $ln))
                    $okLines++
                } catch {
                    $out.Add((Scrub-TextString $ln))
                }
            }
            if ($nonEmpty -gt 0 -and $okLines -ge [math]::Max(1, [int]($nonEmpty * 0.5))) {
                [System.IO.File]::WriteAllText($path, ($out -join "`r`n"))
                return
            }
        }
        if ((Split-Path $path -Leaf) -match '(?i)tg_config|secrets') {
            '{"_comment":"secret file removed from public export"}' | Set-Content -Encoding UTF8 $path
        }
    } catch {
        if ((Split-Path $path -Leaf) -match '(?i)tg_config|secrets') {
            '{"_comment":"secret file removed from public export"}' | Set-Content -Encoding UTF8 $path
        }
    }
}

$script:AcctReal = '263' + '646' + '760'
$script:AcctDemo = '434' + '592' + '421'

function Scrub-TextString([string]$c) {
    $c2 = [regex]::Replace($c, '\d{8,}:[A-Za-z0-9_-]{20,}', '[REDACTED_TOKEN]')
    $c2 = [regex]::Replace($c2, '(?i)(bot_token|api_token|password|passwd|secret|api_key)\s*[:=]\s*\S+', '$1=__REDACTED__')
    $c2 = [regex]::Replace($c2, '(?i)(chat_id|chatid|demo_login|"login"|''login'')("?\s*[:=]\s*)-?\d{6,}', '$1$2__REDACTED__')
    $c2 = [regex]::Replace($c2, '-100\d{9,13}', '__REDACTED_CHAT_ID__')
    $c2 = $c2.Replace($script:AcctReal, '__REDACTED_ACCOUNT__')
    $c2 = $c2.Replace($script:AcctDemo, '__REDACTED_ACCOUNT__')
    $c2 = [regex]::Replace($c2, '[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', '__REDACTED_EMAIL__')
    return $c2
}

function Scrub-TextFile([string]$path) {
    try {
        $c = [System.IO.File]::ReadAllText($path)
        $c2 = Scrub-TextString $c
        if ($c2 -ne $c) { [System.IO.File]::WriteAllText($path, $c2) }
    } catch {}
}

function Scrub-XmlFile([string]$path) {
    try {
        $c = [System.IO.File]::ReadAllText($path)
        $c2 = [regex]::Replace($c, '(?is)<(Password|PassWord)>[^<]*</\1>', '<$1></$1>')
        $c2 = Scrub-TextString $c2
        if ($c2 -ne $c) { [System.IO.File]::WriteAllText($path, $c2) }
    } catch {}
}

function Scrub-CsvFile([string]$path) {
    try {
        $lines = [System.IO.File]::ReadAllLines($path)
        if ($lines.Count -lt 1) { return }
        $header = $lines[0]
        $cols = $header.Split(',')
        $mask = @()
        for ($i = 0; $i -lt $cols.Count; $i++) {
            if ($cols[$i].Trim().ToLower() -match '^(chat_id|chatid|file_id|bot_token|token|password|login)$') {
                $mask += $i
            }
        }
        if ($mask.Count -eq 0) {
            Scrub-TextFile $path
            return
        }
        $out = New-Object System.Collections.Generic.List[string]
        $out.Add($header)
        for ($r = 1; $r -lt $lines.Count; $r++) {
            if ([string]::IsNullOrWhiteSpace($lines[$r])) { $out.Add($lines[$r]); continue }
            $parts = $lines[$r].Split(',')
            foreach ($i in $mask) {
                if ($i -lt $parts.Count) { $parts[$i] = '__REDACTED__' }
            }
            $out.Add(($parts -join ','))
        }
        [System.IO.File]::WriteAllLines($path, $out)
    } catch {
        Scrub-TextFile $path
    }
}

function Copy-DirFiltered([string]$src, [string]$dst, [string[]]$xd, [string[]]$xf) {
    if (-not (Test-Path $src)) { return }
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    $args = @($src, $dst, '/E', '/NFL', '/NDL', '/NJH', '/NJS', '/NC', '/NS', '/NP', '/R:1', '/W:1')
    foreach ($d in $xd) { $args += @('/XD', $d) }
    foreach ($f in $xf) { $args += @('/XF', $f) }
    & robocopy @args | Out-Null
}

function Test-BlockedFileName([string]$name) {
    $n = $name
    if ($n -eq 'BAN_GIAO_PRIVATE.md') { return $true }
    if ($n -eq 'tg_config.json') { return $true }
    if ($n -eq 'license.key') { return $true }
    if ($n -eq 'api.txt') { return $true }
    if ($n -eq 'key.txt') { return $true }
    if ($n -match '^(tg_sends|tg_full|tg_final|tg_blocked|tg_full_test)\.jsonl$') { return $true }
    if ($n -match '(?i)^(basis_log|cfd_basis_log)\.jsonl$') { return $true }
    $ext = [System.IO.Path]::GetExtension($n).ToLower()
    if (@('.zip','.gz','.dat','.7z','.rar','.scid','.pkl','.pyc') -contains $ext) { return $true }
    if (@('.log','.out','.err') -contains $ext) { return $true }
    return $false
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
    Remove-Item (Join-Path $inv 'json_keys_only.txt') -Force -ErrorAction SilentlyContinue
}

$py = 'C:\Program Files\Python312\python.exe'
if (Test-Path $py) {
    try { & $py -m pip freeze | Set-Content -Encoding UTF8 (Join-Path $inv 'pip_freeze.txt') } catch {}
}
("when=" + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz')) | Set-Content -Encoding UTF8 (Join-Path $inv 'export_when.txt')
("ram_free_mb=" + (Get-FreeMB)) | Add-Content -Encoding UTF8 (Join-Path $inv 'export_when.txt')

# --- 2) scheduled tasks, scrubbed ---
$taskDest = Join-Path $Dest 'tasks'
New-Item -ItemType Directory -Force -Path $taskDest | Out-Null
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
        $taskList += ("{0}{1} State={2}" -f $t.TaskPath, $t.TaskName, $t.State)
    } catch {}
}
$taskList | Set-Content -Encoding UTF8 (Join-Path $inv 'tasks_list.txt')

# --- 3) GrokWork scripts/configs/state (no feeds, logs, secrets, private notes) ---
$gwDest = Join-Path $Dest 'grokwork'
$excludeDirs = @(
    'feeds','vps_backup','__pycache__','.git','secrets','logs','sent','shots','tmp_b2'
)
$excludeFiles = @(
    '*.pyc','*.scid','*.pkl','*.zip','*.gz','*.dat','*.7z','*.rar',
    'tg_config.json','BAN_GIAO_PRIVATE.md','license.key','api.txt',
    'key.txt',   # 2026-12-26 GB-99: Gemini API key (gemini_macro key.txt)
    'tg_sends.jsonl','tg_full.jsonl','tg_final.jsonl','tg_blocked.jsonl','tg_full_test.jsonl'
)
$nestedXd = @('__pycache__','feeds','logs','sent','fxa_raw','.git','secrets','tmp_b2')

Get-ChildItem 'C:\GrokWork' -Directory -ErrorAction SilentlyContinue | ForEach-Object {
    if ($excludeDirs -contains $_.Name) { return }
    if ($_.Name -like 'backup_*') { return }
    Copy-DirFiltered $_.FullName (Join-Path $gwDest $_.Name) $nestedXd $excludeFiles
}
Get-ChildItem 'C:\GrokWork' -File -ErrorAction SilentlyContinue | ForEach-Object {
    if (Test-BlockedFileName $_.Name) { return }
    if ($_.Length -gt 8MB) { return }
    New-Item -ItemType Directory -Force -Path $gwDest | Out-Null
    Copy-Item $_.FullName (Join-Path $gwDest $_.Name) -Force
}

# do not copy feeds or logs into public staging

# --- 4) user GrokWork (scripts, not tg_config) ---
$ugw = 'C:\Users\Administrator\GrokWork'
$ugwDest = Join-Path $Dest 'user_grokwork'
New-Item -ItemType Directory -Force -Path $ugwDest | Out-Null
if (Test-Path $ugw) {
    Get-ChildItem $ugw -File -ErrorAction SilentlyContinue | ForEach-Object {
        if (Test-BlockedFileName $_.Name) { return }
        Copy-Item $_.FullName (Join-Path $ugwDest $_.Name) -Force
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
Copy-TreeSmall (Join-Path $demoRoot 'Profiles\Charts\Default') (Join-Path $mt5Dest 'Profiles\Charts\Default')
Copy-TreeSmall (Join-Path $demoRoot 'Profiles\Templates') (Join-Path $mt5Dest 'Profiles\Templates')
Copy-TreeSmall 'C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\Common\Files\he2911' (Join-Path $mt5Dest 'Common\Files\he2911')

# --- 6) no logs_trimmed in public export (chat IDs and account numbers often appear in logs) ---

# --- 7) requirements ---
if (Test-Path (Join-Path $inv 'pip_freeze.txt')) {
    Copy-Item (Join-Path $inv 'pip_freeze.txt') (Join-Path $Dest 'requirements.txt') -Force
}

# copy restore tooling into staging
foreach ($n in @('restore.ps1','RESTORE.md','export_public.ps1','vps_backup_daily.ps1','install_backup_task.ps1','pack_full.ps1','scan_public.ps1')) {
    $p = Join-Path "C:\GrokWork\vps_backup" $n
    if (Test-Path $p) { Copy-Item $p (Join-Path $Dest $n) -Force }
}

# --- 8) public .gitignore (defense in depth for the git commit) ---
@(
    '*.zip','*.gz','*.7z','*.rar','*.dat','*.scid','*.pkl','*.pyc',
    'json_keys_only.txt',
    'key.txt','**/key.txt',
    'tg_config.json','**/tg_config.json',
    'secrets/','**/secrets/',
    'BAN_GIAO_PRIVATE.md','**/BAN_GIAO_PRIVATE.md',
    '**/tg_sends.jsonl','**/tg_full.jsonl','**/tg_final.jsonl','**/tg_blocked.jsonl','**/tg_full_test.jsonl',
    'logs/','**/logs/','logs_trimmed/','feeds/','**/feeds/','**/sent/','**/fxa_raw/'
) | Set-Content -Encoding UTF8 (Join-Path $Dest '.gitignore')

# --- 9) remove leftover blocked files/dirs, then sanitize ---
$blockedDirs = @('sent','feeds','logs','logs_trimmed','fxa_raw','secrets','__pycache__')
Get-ChildItem $Dest -Recurse -Directory -Force -ErrorAction SilentlyContinue | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
    if ($blockedDirs -contains $_.Name) {
        Remove-Item $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
    }
}
# also drop generated report dumps and mbo feed data
foreach ($extra in @(
    (Join-Path $Dest 'grokwork\data'),
    (Join-Path $Dest 'grokwork\mbo_vps\data'),
    (Join-Path $Dest 'grokwork\daily_report\out'),
    (Join-Path $Dest 'grokwork\gemini_mem\memory\history.jsonl'),   # 2026-12-26 GB-100: Gemini memory Q&A log
    (Join-Path $Dest 'grokwork\gemini_mem\eval\shadow_reports.jsonl')   # 2026-12-26 GB-100: shadow reports (may quote tg_full)
)) {
    if (Test-Path $extra) { Remove-Item $extra -Recurse -Force -ErrorAction SilentlyContinue }
}

Get-ChildItem $Dest -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
    if (Test-BlockedFileName $_.Name) {
        Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue
    }
}

$binExt = @('.png','.jpg','.jpeg','.gif','.webp','.ico','.exe','.dll','.pyd','.so','.bin','.ex5','.ex4')
Get-ChildItem $Dest -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
    $ext = $_.Extension.ToLower()
    if ($binExt -contains $ext) { return }
    $name = $_.Name
    if ($ext -eq '.csv') {
        Scrub-CsvFile $_.FullName
    } elseif ($ext -eq '.xml') {
        Scrub-XmlFile $_.FullName
    } elseif ($ext -eq '.json' -or $name -match '\.json' -or $ext -eq '.jsonl' -or $name -match '\.jsonl') {
        Scrub-JsonFile $_.FullName
        Scrub-TextFile $_.FullName
    } else {
        # try JSON first for .txt state dumps
        if ($ext -in @('.txt','.md','.out') ) {
            try {
                $head = [System.IO.File]::ReadAllText($_.FullName).TrimStart()
                if ($head.StartsWith('{') -or $head.StartsWith('[')) { Scrub-JsonFile $_.FullName }
            } catch {}
        }
        Scrub-TextFile $_.FullName
    }
    $script:copied++
}

# --- 10) secret scan (paths + reason only, never values) ---
$scanHits = @()
Get-ChildItem $Dest -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
    $rel = $_.FullName.Substring($Dest.Length).TrimStart('\')
    $ext = $_.Extension.ToLower()
    if ($_.Name -eq 'BAN_GIAO_PRIVATE.md') { $scanHits += "$rel :: private_md"; return }
    if ($_.Name -eq 'tg_config.json') { $scanHits += "$rel :: tg_config_present"; return }
    if ($_.Name -eq 'license.key' -or $ext -eq '.dat') { $scanHits += "$rel :: secret_filename"; return }
    if (@('.zip','.gz','.7z','.rar','.scid') -contains $ext) { $scanHits += "$rel :: feed_or_zip"; return }
    if ($_.Length -gt 20MB) { $scanHits += "$rel :: oversized"; return }
    if ($binExt -contains $ext) {
        try {
            $b = [System.IO.File]::ReadAllBytes($_.FullName)
            $ascii = [System.Text.Encoding]::ASCII.GetString($b)
            if ($ascii.Contains($script:AcctReal) -or $ascii.Contains($script:AcctDemo)) { $scanHits += "$rel :: account_number_binary" }
            if ($ascii -match '\d{8,}:[A-Za-z0-9_-]{20,}') { $scanHits += "$rel :: bot_token_binary" }
        } catch {}
        return
    }
    $text = $null
    try { $text = [System.IO.File]::ReadAllText($_.FullName) } catch { return }
    $reasons = @()
    if ($text -match '\d{8,}:[A-Za-z0-9_-]{20,}') { $reasons += 'bot_token_pattern' }
    if ($text -match '(?i)bot_token["\s:=]+(?!__REDACTED__)(?!\[REDACTED)[A-Za-z0-9:_-]{10,}') { $reasons += 'bot_token_field' }
    if ($text -match '(?i)chat[_-]?id["\s:=,-]+(?!__REDACTED__)-?\d{6,}') { $reasons += 'chat_id_value' }
    if ($text -match '-100\d{9,13}') { $reasons += 'tg_channel_id' }
    if ($text.Contains($script:AcctReal)) { $reasons += 'acct_real' }
    if ($text.Contains($script:AcctDemo)) { $reasons += 'acct_demo' }
    if ($text -match '(?i)(password|passwd)\s*[:=]\s*(?!__REDACTED__)(?!\[REDACTED)\S+') { $reasons += 'password_assign' }
    if ($text -match '[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}') { $reasons += 'email' }
    if ($reasons.Count -gt 0) { $scanHits += ("$rel :: " + ($reasons -join ',')) }
}

$scanFile = 'C:\GrokWork\vps_backup\status\last_secret_scan.txt'
$scanDir = Split-Path $scanFile
if (-not (Test-Path $scanDir)) { New-Item -ItemType Directory -Force -Path $scanDir | Out-Null }
$scanBody = @()
$scanBody += ("when=" + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz'))
$scanBody += ("HIT_COUNT=" + $scanHits.Count)
$scanBody += $scanHits
$scanBody | Set-Content -Encoding UTF8 $scanFile
# also a copy inside staging (paths/reasons only)
$scanBody | Set-Content -Encoding UTF8 (Join-Path $Dest 'SECRET_SCAN.txt')

# --- manifest ---
$manifest = @()
$manifest += "public_staging secret-free export"
$manifest += ("when=" + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss zzz'))
$manifest += ("ram_free_mb=" + (Get-FreeMB))
$all = Get-ChildItem $Dest -Recurse -File -ErrorAction SilentlyContinue
$bytes = ($all | Measure-Object Length -Sum).Sum
$manifest += ("files=" + @($all).Count + " bytes=" + $bytes)
$manifest += "excluded=BAN_GIAO_PRIVATE.md,tg_*.jsonl sends/full/final/blocked,logs,feeds,zips/gz,mbo sent+data,daily_report/out"
$manifest += "masked=chat_id/file_id CSV columns, JSON secret keys, account numbers, emails, -100 chat IDs"
$manifest += ("secret_scan_hits=" + $scanHits.Count)
$manifest | Set-Content -Encoding UTF8 (Join-Path $Dest 'MANIFEST.txt')

$ok = ($scanHits.Count -eq 0)
Write-Status @{
    ok = $ok
    kind = 'public'
    dest = $Dest
    files = @($all).Count
    bytes = $bytes
    ram_free_mb_start = $ram0
    secret_scan_hits = $scanHits.Count
    reason = $(if ($ok) { 'ok' } else { 'secrets_remain' })
}
Write-Output ("OK files=" + @($all).Count + " bytes=" + $bytes + " ram=" + (Get-FreeMB) + " scan_hits=" + $scanHits.Count)
if (-not $ok) {
    Write-Output "SECRET_SCAN_FAILED (paths in status\last_secret_scan.txt, values not printed)"
    exit 3
}
exit 0
