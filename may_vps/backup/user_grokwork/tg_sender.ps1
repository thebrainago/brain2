# XAUUSD Telegram sender
# Watches engine_alerts.csv and pushes new high-score alerts to Telegram.
# Does not write the CSV (the engine owns it). Never logs the bot token.
# Errors are caught and logged; this script must not crash.

param(
    [switch]$Shadow13,   # v1.3 shadow instance: reads C:\GrokWork\shadow_v13\<sym>, own state/log/mutex
    [switch]$OnceTest
)

# --- configurable paths and column mapping ---
$ConfigPath      = 'C:\Users\Administrator\GrokWork\tg_config.json'
$CsvPath         = 'C:\GrokWork\engine_alerts.csv'
$EngineStatePath = 'C:\GrokWork\engine_state.json'
$StatePath       = 'C:\Users\Administrator\GrokWork\tg_sender_state.json'
$LogPath         = 'C:\Users\Administrator\GrokWork\tg_sender.log'
$TestResultPath  = 'C:\Users\Administrator\GrokWork\tg_test_result.json'
$PollSeconds     = 4
$MinScore        = 4
$SlBuffer        = 1.0   # points beyond the level for derived SL
$MutexName       = 'Local\XAU_TgSender'
# v1.4 live vs v1.3 shadow: version prefix on every Telegram message
$VerTag = 'v1.4'
if ($Shadow13) {
    $VerTag          = 'v1.3'
    $ShDir           = "C:\GrokWork\shadow_v13\GC"
    $CsvPath         = "$ShDir\engine_alerts.csv"
    $EngineStatePath = "$ShDir\engine_state.json"
    $StatePath       = "C:\Users\Administrator\GrokWork\tg_sender_shadow13_state.json"
    $LogPath         = "C:\Users\Administrator\GrokWork\tg_sender_shadow13.log"
    $TestResultPath  = "C:\Users\Administrator\GrokWork\tg_test_result_shadow13.json"
    $MutexName       = $MutexName + '_Shadow13'
}

# Map CSV header names. Adjust here if the engine header changes.
$Col = @{
    AlertId    = 'alert_id'
    TimeLocal  = 'time_local'
    Direction  = 'direction'
    Price      = 'price'
    Score      = 'score'
    State      = 'state'
    Levels     = 'levels'
    Signals    = 'signals'
    Sent       = 'sent'
}

$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
try { . 'C:\Users\Administrator\GrokWork\tg_format.ps1' } catch { }   # 20/11/2026 mau tin co dinh

function Get-LocalNow {
    return [DateTime]::Now
}

function Format-LocalStamp([DateTime]$t = $(Get-LocalNow)) {
    return $t.ToString('yyyy-MM-dd HH:mm:ss') + ' UTC+7'
}

function Write-Log([string]$msg, [string]$level = 'INFO') {
    try {
        $line = '{0} [{1}] {2}' -f (Format-LocalStamp), $level, $msg
        $dir = Split-Path -Parent $LogPath
        if (-not (Test-Path -LiteralPath $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
        Add-Content -LiteralPath $LogPath -Value $line -Encoding UTF8
    } catch {}
}

function Protect-Secret([string]$text, [string]$token) {
    if ([string]::IsNullOrEmpty($text)) { return $text }
    if (-not [string]::IsNullOrEmpty($token)) {
        $text = $text.Replace($token, '***')
    }
    return [regex]::Replace($text, '\d{8,10}:[A-Za-z0-9_-]{30,}', '***')
}

function Read-SharedText([string]$path) {
    $fs = [System.IO.File]::Open($path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    try {
        $sr = New-Object System.IO.StreamReader($fs, [System.Text.Encoding]::UTF8, $true)
        try { return $sr.ReadToEnd() } finally { $sr.Close() }
    } finally { $fs.Close() }
}

function Read-Config {
    if (-not (Test-Path -LiteralPath $ConfigPath)) {
        throw "Missing config file"
    }
    $raw = Read-SharedText $ConfigPath
    $obj = $raw | ConvertFrom-Json
    $token = [string]$obj.bot_token
    $chat  = [string]$obj.chat_id
    if ([string]::IsNullOrWhiteSpace($token) -or [string]::IsNullOrWhiteSpace($chat)) {
        throw "Config is missing bot_token or chat_id"
    }
    return @{ Token = $token; ChatId = $chat }
}

function Write-JsonFile([string]$path, [object]$obj) {
    $json = $obj | ConvertTo-Json -Depth 6 -Compress
    $tmp = $path + '.tmp'
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($tmp, $json, $utf8)
    Move-Item -LiteralPath $tmp -Destination $path -Force
}

function Read-SenderState {
    $today = (Get-LocalNow).ToString('yyyy-MM-dd')
    $state = [ordered]@{ day = $today; sent_ids = @(); initialized = $false }
    if (Test-Path -LiteralPath $StatePath) {
        try {
            $obj = (Read-SharedText $StatePath) | ConvertFrom-Json
            $day = [string]$obj.day
            $ids = @()
            if ($obj.sent_ids) { $ids = @($obj.sent_ids | ForEach-Object { [string]$_ }) }
            if ($day -ne $today) {
                # keep ids across day rollover (clearing them resent every old in-window row at 00:00); cap size
                if ($ids.Count -gt 2000) { $ids = @($ids | Select-Object -Last 2000) }
                $state = [ordered]@{ day = $today; sent_ids = $ids; initialized = [bool]$obj.initialized }
            } else {
                $state = [ordered]@{ day = $day; sent_ids = $ids; initialized = [bool]$obj.initialized }
            }
        } catch {
            Write-Log ("Could not read state file: " + $_.Exception.Message) 'WARN'
        }
    }
    return $state
}

function Save-SenderState($state) {
    Write-JsonFile $StatePath $state
}

function Load-EngineState {
    if (-not (Test-Path -LiteralPath $EngineStatePath)) { return $null }
    try {
        return (Read-SharedText $EngineStatePath) | ConvertFrom-Json
    } catch {
        Write-Log ("engine_state.json not readable: " + $_.Exception.Message) 'WARN'
        return $null
    }
}

function Get-LevelCatalog($eng) {
    $list = @()
    if (-not $eng) { return $list }
    foreach ($prop in @('levels_above', 'levels_below')) {
        $arr = $eng.$prop
        if ($arr) {
            foreach ($l in @($arr)) {
                if ($l.name -and $l.price) {
                    $list += [pscustomobject]@{ Name = [string]$l.name; Price = [double]$l.price }
                }
            }
        }
    }
    if ($eng.today) {
        $t = $eng.today
        foreach ($pair in @(
            @{ N = 'POC'; P = $t.poc },
            @{ N = 'VAH'; P = $t.vah },
            @{ N = 'VAL'; P = $t.val },
            @{ N = 'VWAP'; P = $t.vwap },
            @{ N = 'SESSION_HIGH'; P = $t.high },
            @{ N = 'SESSION_LOW'; P = $t.low }
        )) {
            if ($null -ne $pair.P) {
                $list += [pscustomobject]@{ Name = $pair.N; Price = [double]$pair.P }
            }
        }
        if ($t.vwap_bands) {
            $b = $t.vwap_bands
            if ($null -ne $b.'+1') { $list += [pscustomobject]@{ Name = 'VWAP+1SD'; Price = [double]$b.'+1' } }
            if ($null -ne $b.'-1') { $list += [pscustomobject]@{ Name = 'VWAP-1SD'; Price = [double]$b.'-1' } }
            if ($null -ne $b.'+2') { $list += [pscustomobject]@{ Name = 'VWAP+2SD'; Price = [double]$b.'+2' } }
            if ($null -ne $b.'-2') { $list += [pscustomobject]@{ Name = 'VWAP-2SD'; Price = [double]$b.'-2' } }
        }
    }
    if ($eng.prior_day) {
        $p = $eng.prior_day
        foreach ($pair in @(
            @{ N = 'PD_POC'; P = $p.poc },
            @{ N = 'PD_VAH'; P = $p.vah },
            @{ N = 'PD_VAL'; P = $p.val },
            @{ N = 'PD_HIGH'; P = $p.high },
            @{ N = 'PD_LOW'; P = $p.low }
        )) {
            if ($null -ne $pair.P) {
                $list += [pscustomobject]@{ Name = $pair.N; Price = [double]$pair.P }
            }
        }
    }
    if ($eng.ib) {
        if ($eng.ib.london -and $null -ne $eng.ib.london.high) {
            $list += [pscustomobject]@{ Name = 'IB_LONDON_H'; Price = [double]$eng.ib.london.high }
            if ($null -ne $eng.ib.london.low) {
                $list += [pscustomobject]@{ Name = 'IB_LONDON_L'; Price = [double]$eng.ib.london.low }
            }
        }
        if ($eng.ib.ny -and $null -ne $eng.ib.ny.high) {
            $list += [pscustomobject]@{ Name = 'IB_NY_H'; Price = [double]$eng.ib.ny.high }
            if ($null -ne $eng.ib.ny.low) {
                $list += [pscustomobject]@{ Name = 'IB_NY_L'; Price = [double]$eng.ib.ny.low }
            }
        }
    }
    # unique by name, last write wins
    $map = @{}
    foreach ($l in $list) { $map[$l.Name] = $l }
    return @($map.Values)
}

function Get-SlTp([string]$direction, [double]$price, [string]$levelsField, $eng) {
    $result = @{
        SL = $null; SLNote = $null
        TP = $null; TPNote = $null
        ZoneText = $levelsField
    }
    $isLong = $direction -match '^(long|mua|buy)$'

    $names = @()
    if (-not [string]::IsNullOrWhiteSpace($levelsField)) {
        $names = @($levelsField -split '[|,;/]+' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    }

    $catalog = @(Get-LevelCatalog $eng)
    $zonePrices = @()
    $zoneBits = @()
    foreach ($n in $names) {
        $hit = $catalog | Where-Object { $_.Name -eq $n } | Select-Object -First 1
        if ($hit) {
            $zonePrices += [double]$hit.Price
            $zoneBits += ('{0} {1}' -f $hit.Name, ('{0:0.#}' -f $hit.Price))
        } else {
            $zoneBits += $n
        }
    }
    if ($zoneBits.Count -gt 0) { $result.ZoneText = ($zoneBits -join ' | ') }

    $slBase = $price
    if ($zonePrices.Count -gt 0) {
        if ($isLong) { $slBase = ($zonePrices | Measure-Object -Minimum).Minimum }
        else { $slBase = ($zonePrices | Measure-Object -Maximum).Maximum }
    }

    $eps = 0.6
    if ($isLong) {
        $result.SL = [math]::Round($slBase - $script:SlBuffer, 1)
        if ($zonePrices.Count -gt 0) {
            $result.SLNote = "suy ra tu engine_state: {0} diem duoi vung" -f $script:SlBuffer
        } else {
            $result.SLNote = "suy ra tu gia canh bao: {0} diem duoi" -f $script:SlBuffer
        }
        $next = $catalog |
            Where-Object { $_.Price -gt ($price + $eps) } |
            Sort-Object Price |
            Select-Object -First 1
        if ($next) {
            $result.TP = [math]::Round([double]$next.Price, 1)
            $result.TPNote = "moc ke tu engine_state: {0}" -f $next.Name
        } else {
            $result.TPNote = "chua co moc ke trong engine_state"
        }
    } else {
        $result.SL = [math]::Round($slBase + $script:SlBuffer, 1)
        if ($zonePrices.Count -gt 0) {
            $result.SLNote = "suy ra tu engine_state: {0} diem tren vung" -f $script:SlBuffer
        } else {
            $result.SLNote = "suy ra tu gia canh bao: {0} diem tren" -f $script:SlBuffer
        }
        $next = $catalog |
            Where-Object { $_.Price -lt ($price - $eps) } |
            Sort-Object Price -Descending |
            Select-Object -First 1
        if ($next) {
            $result.TP = [math]::Round([double]$next.Price, 1)
            $result.TPNote = "moc ke tu engine_state: {0}" -f $next.Name
        } else {
            $result.TPNote = "chua co moc ke trong engine_state"
        }
    }

    # Restore Vietnamese diacritics in notes (avoid encoding issues in some hosts)
    $result.SLNote = $result.SLNote.
        Replace('suy ra tu', 'suy ra từ').
        Replace('diem duoi vung', 'điểm dưới vùng').
        Replace('diem duoi', 'điểm dưới').
        Replace('diem tren vung', 'điểm trên vùng').
        Replace('diem tren', 'điểm trên')
    $result.TPNote = $result.TPNote.
        Replace('moc ke tu engine_state', 'mốc kế từ engine_state').
        Replace('chua co moc ke trong engine_state', 'chưa có mốc kế trong engine_state')
    return $result
}

function Convert-Direction([string]$dir) {
    $d = ($dir).Trim().ToLower()
    if ($d -match '^(long|mua|buy)$') { return @{ Key = 'long'; Label = 'MUA'; Emoji = '🟢' } }
    return @{ Key = 'short'; Label = 'BÁN'; Emoji = '🔴' }
}

function Build-AlertTextOld($row, $eng) {
    $dir  = Convert-Direction ([string]$row.($Col.Direction))
    $price = 0.0
    [void][double]::TryParse(([string]$row.($Col.Price)), [ref]$price)
    $score = [string]$row.($Col.Score)
    $state = [string]$row.($Col.State)
    $levels = [string]$row.($Col.Levels)
    $signals = [string]$row.($Col.Signals)
    $when = [string]$row.($Col.TimeLocal)
    if ([string]::IsNullOrWhiteSpace($when)) { $when = (Get-LocalNow).ToString('yyyy-MM-dd HH:mm:ss') }

    $sltp = Get-SlTp $dir.Key $price $levels $eng
    $sigText = $signals
    if ($sigText) { $sigText = ($sigText -replace '\|', ', ') }

    $lines = New-Object System.Collections.Generic.List[string]
    $head = '{0} {1}' -f $dir.Emoji, $dir.Label
    if ($score) { $head += '  ·  ' + $score + '/5' }
    if ($state) { $head += '  ·  ' + $state }
    $lines.Add($head)
    $lines.Add(('Giá GC: {0}' -f $price))
    if ($sltp.ZoneText) { $lines.Add(('Vùng: {0}' -f $sltp.ZoneText)) }
    if ($null -ne $sltp.SL) {
        $lines.Add(('SL: {0} ({1})' -f $sltp.SL, $sltp.SLNote))
    } else {
        $lines.Add('SL: chưa có')
    }
    if ($null -ne $sltp.TP) {
        $lines.Add(('TP: {0} ({1})' -f $sltp.TP, $sltp.TPNote))
    } else {
        $lines.Add(('TP: {0}' -f $sltp.TPNote))
    }
    if ($sigText) { $lines.Add(('Tín hiệu: {0}' -f $sigText)) }
    $lines.Add(('Giờ: {0} UTC+7' -f $when))
    $units = $null
    if ($eng -and $eng.price_units) { $units = [string]$eng.price_units }
    if ($units) { $lines.Add(('Đơn vị: {0}' -f $units)) }
    return ($lines -join "`n")
}

$Inv = [Globalization.CultureInfo]::InvariantCulture
function ConvertTo-Num($v) {
    $d = 0.0
    if ([double]::TryParse(([string]$v), [Globalization.NumberStyles]::Float, $Inv, [ref]$d)) { return $d }
    return $null
}
function Format-Px($v) { if ($null -eq $v) { return '?' }; return ([double]$v).ToString('0.0', $Inv) }

function Get-Basis($eng) {
    # XSD-8 28/11/2026: basis = GC engine - XM MT5 GOLD.i# mid cung thoi diem (quote <=60s), tu C:\GrokWork\idx_alerts\mt5_quotes.json.
    # OTL cfd-ohlcv bi cam (handoff brain2). Khong co -> Basis $null, Src 'KHÔNG CÓ' (khong uoc luong).
    try {
        $q = ((Read-SharedText 'C:\GrokWork\idx_alerts\mt5_quotes.json') | ConvertFrom-Json)
        $bb = $q.basis.XAU   # VPS 01/12: basis do tung lan = GC scid live - mid Exness XAUUSDm
        if ($bb -and $bb.ok -and $null -ne $bb.basis) {
            $tb = [datetime]::ParseExact([string]$bb.t, 'yyyy-MM-dd HH:mm:ss', $Inv)
            if (((Get-Date) - $tb).TotalSeconds -le 60) { return @{ Basis = [double]$bb.basis; Src = [string]$bb.src } }
        }
        $x = $q.quotes.XAU
        $e = $eng; if (-not $e) { $e = (Read-SharedText 'C:\GrokWork\engine_state.json') | ConvertFrom-Json }
        $now = Get-Date
        $tq = [datetime]::ParseExact([string]$x.t, 'yyyy-MM-dd HH:mm:ss', $Inv)
        $tt = [datetime]::ParseExact(([string]$e.last_tick_local).Substring(0,19).Replace('T',' '), 'yyyy-MM-dd HH:mm:ss', $Inv)
        if ($q.connected -and $x.ok -and $x.px -and ($now - $tq).TotalSeconds -le 60 -and ($now - $tt).TotalSeconds -le 60 -and [math]::Abs(($tq - $tt).TotalSeconds) -le 60) {
            $b = [math]::Round(([double]$e.last_price - [double]$x.px), 2)
            if ($b -ge -20 -and $b -le 80) { return @{ Basis = $b; Src = ('Exness ' + [string]$x.symbol + ' ' + $tq.ToString('HH:mm:ss')) } }   # VPS 01/12: nguon Exness demo
        }
    } catch {
        Write-Log ("Exness basis read failed: " + $_.Exception.GetType().Name) 'WARN'
    }
    return @{ Basis = $null; Src = 'KHÔNG CÓ' }
}

function Build-AlertTextLegacy($row, $eng) {
    $atype = [string]$row.alert_type
    if ([string]::IsNullOrWhiteSpace($atype)) { return Build-AlertTextOld $row $eng }
    $dir = Convert-Direction ([string]$row.($Col.Direction))
    $price = ConvertTo-Num $row.($Col.Price)
    $sl = ConvertTo-Num $row.sl
    $tp = ConvertTo-Num $row.tp
    $risk = ConvertTo-Num $row.risk_pts
    $score = [string]$row.($Col.Score)
    $when = [string]$row.($Col.TimeLocal)
    $bs = Get-Basis $eng
    $b = [double]$bs.Basis
    $cfd = { param($x) if ($null -eq $bs.Basis) { 'KHÔNG CÓ' } elseif ($null -eq $x) { '?' } else { Format-Px ($x - $b) } }   # XSD-8
    if ($atype -eq 'C_BREAKOUT') { $tl = 'Bộ C · breakout (stacked imbalance sau phá IB/PD)' } else { $tl = 'Bộ E (alert điểm ≥4)' }
    $lines = New-Object System.Collections.Generic.List[string]
    if ([string]$row.add_status -eq 'ADD') {
        $pid0 = [string]$row.parent_id; $ph = '?'
        if ($pid0 -match '^\d{8}(\d{2})(\d{2})') { $ph = '{0}:{1}' -f $Matches[1], $Matches[2] }
        $lines.Add(('➕ Dồn lệnh vào lệnh {0} {1}: {2}' -f $dir.Label, $ph, [string]$row.add_reason))
    }
    $lines.Add(('{0} {1} · {2} · điểm {3}/5' -f $dir.Emoji, $dir.Label, $tl, $score))
    $lines.Add(('Giá GC: {0} | CFD ≈ {1}' -f (Format-Px $price), (& $cfd $price)))
    $lines.Add(('SL: GC {0} | CFD ≈ {1}  (rủi ro {2} điểm)' -f (Format-Px $sl), (& $cfd $sl), (Format-Px $risk)))
    $lines.Add(('TP 2R: GC {0} | CFD ≈ {1}' -f (Format-Px $tp), (& $cfd $tp)))
    $zone = (Get-SlTp $dir.Key ([double]$price) ([string]$row.($Col.Levels)) $eng).ZoneText
    if ($zone) { $lines.Add(('Vùng: {0}' -f $zone)) }
    $sig = [string]$row.($Col.Signals)
    if ($sig) { $lines.Add(('Tín hiệu: {0}' -f ($sig -replace '\|', ', '))) }
    if ($null -eq $bs.Basis) { $lines.Add('Basis GC−CFD: KHÔNG CÓ') } else { $lines.Add(('Basis GC−CFD: {0} ({1})' -f $b.ToString('0.0#', $Inv), $bs.Src)) }
    $lines.Add(('Giờ: {0} UTC+7' -f $when))
    return ($lines -join "`n")
}

function Get-TgRoute([string]$Symbol = 'XAU') {
    $out = @{ ChatId = $null; ThreadId = $null; UsedFallback = $true }
    $path = 'C:\GrokWork\common\tg_routes.json'
    if (-not (Test-Path -LiteralPath $path)) { return $out }
    try {
        $raw = Read-SharedText $path
        $obj = $raw | ConvertFrom-Json
        $r = $null
        if ($obj.routes) { $r = $obj.routes.$Symbol }
        if ($r -and $r.chat_id -and ([string]$r.chat_id).Trim() -ne '') {
            $out.ChatId = [string]$r.chat_id
            $out.UsedFallback = $false
            if ($null -ne $r.message_thread_id -and [string]$r.message_thread_id -ne '') {
                $tid = 0
                if ([int]::TryParse([string]$r.message_thread_id, [ref]$tid)) { $out.ThreadId = $tid }
            }
        }
    } catch {
        Write-Log ('Get-TgRoute failed, using fallback chat: ' + $_.Exception.Message) 'WARN'
    }
    return $out
}

# --- 24/11/2026 (anh duyet 14:28): alert_fmt — mau gon + icon bias + chan tin thieu gia. Loi -> gui mau cu (fail-open). ---
$AlertFmtPy  = 'C:\GrokWork\common\alert_fmt.py'
$AlertFmtExe = 'C:\Program Files\Python312\python.exe'
$AlertFmtSym = 'XAU'
function Invoke-AlertFmt([string]$text) {
    $ErrorActionPreference = 'Continue'
    $r = @{ Text = $text; Blocked = $false; Res = $null }
    try {
        if (-not (Test-Path -LiteralPath $AlertFmtPy) -or -not (Test-Path -LiteralPath $AlertFmtExe)) { return $r }
        $tmp = Join-Path $env:TEMP ('afmt_' + [guid]::NewGuid().ToString('N'))
        $enc = New-Object System.Text.UTF8Encoding $false
        [System.IO.File]::WriteAllText($tmp + '.in', $text, $enc)
        & $AlertFmtExe $AlertFmtPy render --symbol $AlertFmtSym --in ($tmp + '.in') --out ($tmp + '.json') --origin ps 2>$null | Out-Null
        $code = $LASTEXITCODE
        Remove-Item -LiteralPath ($tmp + '.in') -ErrorAction SilentlyContinue
        if ($code -eq 3) {
            $r.Blocked = $true
            Remove-Item -LiteralPath ($tmp + '.json'), ($tmp + '.json.txt') -ErrorAction SilentlyContinue
        } elseif ($code -eq 0 -and (Test-Path -LiteralPath ($tmp + '.json.txt'))) {
            $t = [System.IO.File]::ReadAllText($tmp + '.json.txt', $enc)
            if (-not [string]::IsNullOrWhiteSpace($t)) { $r.Text = $t; $r.Res = $tmp + '.json' }
        } else {
            Write-Log ('alert_fmt exit ' + $code + ', gui mau cu') 'WARN'
        }
    } catch { Write-Log ('alert_fmt loi, gui mau cu: ' + $_.Exception.Message) 'WARN' }
    return $r
}
function Complete-AlertFmt($fx, $resp) {
    $ErrorActionPreference = 'Continue'
    try {
        if (-not $fx -or -not $fx.Res) { return }
        $mid = ''
        if ($resp -and $resp.result) { $mid = [string]$resp.result.message_id }
        & $AlertFmtExe $AlertFmtPy commit --res $fx.Res --mid $mid 2>$null | Out-Null
        Remove-Item -LiteralPath $fx.Res, ($fx.Res + '.txt') -ErrorAction SilentlyContinue
    } catch {}
}

# 07/12/2026: ghi moi lan gui TRUC TIEP (Scalp Bot) vao tg_sends.jsonl cung file voi tg_route - KHONG ghi chat_id / token / noi dung tin
$TgSendsLog = 'C:\GrokWork\common\tg_sends.jsonl'
function Write-TgSendLog([bool]$ok, $resp, [string]$err, [int]$textLen) {
    try {
        $mid = $null; if ($resp -and $resp.result) { $mid = $resp.result.message_id }
        $knd = 'scalp'; if ($Shadow13) { $knd = 'scalp_shadow13' }
        $t = Get-Date; if (Get-Command Get-LocalNow -ErrorAction SilentlyContinue) { $t = Get-LocalNow }
        $rec = [ordered]@{ symbol = [string]('XAU'); kind = $knd; mode = 'direct_ps'; dry_run = $false; text_len = $textLen; ok = $ok; error = $err; message_id = $mid; sender = 'tg_sender.ps1'; ts = $t.ToString('yyyy-MM-dd HH:mm:ss') }
        [System.IO.File]::AppendAllText($TgSendsLog, (($rec | ConvertTo-Json -Compress) + "`n"), (New-Object System.Text.UTF8Encoding $false))
    } catch {}
}

function Send-Telegram([string]$token, [string]$chatId, [string]$text) {
    $uri = "https://api.telegram.org/bot$token/sendMessage"
    if ($text.StartsWith('[NOPREFIX]')) { $text = $text.Substring(10).TrimStart() } else { $text = "$VerTag | $text" }
    $fx = Invoke-AlertFmt $text
    if ($fx.Blocked) {
        $one = ($text -replace "`r?`n", ' / '); if ($one.Length -gt 160) { $one = $one.Substring(0, 160) }
        Write-Log ('BLOCKED by alert_fmt (thieu gia / debounce bias), khong gui: ' + $one) 'WARN'
        return @{ Ok = $true; Response = $null; Error = $null; Blocked = $true }
    }
    $text = $fx.Text
    $route = Get-TgRoute 'XAU'
    if (-not $route.UsedFallback -and $route.ChatId) { $chatId = $route.ChatId }
    $payload = @{ chat_id = $chatId; text = $text; disable_web_page_preview = $true }
    if ($null -ne $route.ThreadId) { $payload.message_thread_id = [int]$route.ThreadId }
    $json = $payload | ConvertTo-Json -Compress
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
    try {
        $resp = Invoke-RestMethod -Uri $uri -Method Post -Body $bytes -ContentType 'application/json; charset=utf-8'
        if ($resp.ok) { Complete-AlertFmt $fx $resp }
        Write-TgSendLog ([bool]$resp.ok) $resp $null $text.Length
        return @{ Ok = [bool]$resp.ok; Response = $resp; Error = $null }
    } catch {
        $safe = Protect-Secret ($_.Exception.Message + ' ' + $_) $token
        Write-TgSendLog $false $null ([string]$safe).Substring(0, [Math]::Min(300, ([string]$safe).Length)) $text.Length
        return @{ Ok = $false; Response = $null; Error = $safe }
    }
}

function Read-AlertRows {
    if (-not (Test-Path -LiteralPath $CsvPath)) { return @() }
    $text = Read-SharedText $CsvPath
    if ([string]::IsNullOrWhiteSpace($text)) { return @() }
    $rows = $text | ConvertFrom-Csv
    if (-not $rows) { return @() }
    return @($rows)
}

function Get-RowId($row) {
    $id = [string]$row.($Col.AlertId)
    if (-not [string]::IsNullOrWhiteSpace($id)) { return $id.Trim() }
    # fallback if a row has no id
    $dir = [string]$row.($Col.Direction)
    $price = [string]$row.($Col.Price)
    $when = [string]$row.($Col.TimeLocal)
    return ('fallback|{0}|{1}|{2}' -f $dir, $price, $when)
}

function Get-RowScore($row) {
    $s = 0
    [void][int]::TryParse(([string]$row.($Col.Score)), [ref]$s)
    return $s
}

function Invoke-TestSend($cfg) {
    $stamp = Format-LocalStamp
    $text = "✅ Test XAUUSD Scalp Bot: kết nối Telegram OK – $stamp"
    $result = Send-Telegram $cfg.Token $cfg.ChatId $text
    $out = [ordered]@{
        ok = [bool]$result.Ok
        time_local = $stamp
        error = $result.Error
    }
    if ($result.Response -and $result.Response.result) {
        $out.message_id = $result.Response.result.message_id
    }
    Write-JsonFile $TestResultPath $out
    if ($result.Ok) {
        Write-Log 'Test message sent, Telegram ok=true'
        Write-Output 'TEST_OK=true'
        return 0
    } else {
        Write-Log ("Test message failed: " + $result.Error) 'ERROR'
        Write-Output 'TEST_OK=false'
        return 1
    }
}

# --- v1.2: post-alert trade monitor events ---
$EventsCsvPath   = 'C:\GrokWork\engine_trade_events.csv'
$EventsStatePath = 'C:\Users\Administrator\GrokWork\tg_sender_events_state.json'
if ($Shadow13) {
    $EventsCsvPath   = "$ShDir\engine_trade_events.csv"
    $EventsStatePath = "C:\Users\Administrator\GrokWork\tg_sender_shadow13_events_state.json"
}

function Read-EventsState {
    $ids = New-Object System.Collections.Generic.List[string]
    if (Test-Path -LiteralPath $EventsStatePath) {
        try { $o = (Read-SharedText $EventsStatePath) | ConvertFrom-Json; foreach ($x in @($o.sent_ids)) { if ($x) { [void]$ids.Add([string]$x) } } } catch {}
    }
    return ,$ids
}

function Build-EventTextLegacy($row, $eng) {
    $kind = [string]$row.event
    $map = @{
        'TP'   = @('✅', 'Chạm TP');           'SL'   = @('❌', 'Chạm SL')
        'BE'   = @('🛡️', 'Đạt +1R'); 'TIME' = @('⏱️', 'Time stop')
        'CUT'  = @('⚠️', 'Nên cân nhắc cắt');  'WARN' = @('⚠️', 'Cảnh báo: dòng lệnh ngược (tham khảo)')
        'HOLD' = @('👍', 'Giữ');               'END'  = @('🏁', 'Kết thúc theo dõi')
    }
    $m = $map[$kind]; if (-not $m) { $m = @('📍', $kind) }
    $dir = Convert-Direction ([string]$row.direction)
    $hhmm = ''
    if ($row.trade_id -match '^\d{8}(\d{2})(\d{2})') { $hhmm = $Matches[1] + ':' + $Matches[2] }
    $set = 'E'; if ([string]$row.alert_type -eq 'C_BREAKOUT') { $set = 'C' }
    $px = ConvertTo-Num $row.price; $pnl = ConvertTo-Num $row.pnl_pts; $r = ConvertTo-Num $row.pnl_R
    $bs = Get-Basis $eng; $b = [double]$bs.Basis
    $cfdTxt = '?'; if ($null -eq $bs.Basis) { $cfdTxt = 'KHÔNG CÓ' } elseif ($null -ne $px) { $cfdTxt = Format-Px ($px - $b) }   # XSD-8
    $sign = { param($x) if ($null -eq $x) { '?' } elseif ($x -ge 0) { '+' + $x.ToString('0.0#', $Inv) } else { $x.ToString('0.0#', $Inv) } }
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add(('📍 Theo dõi lệnh {0} {1} ({2}) | {3} {4}' -f $dir.Label, $hhmm, $set, $m[0], $m[1]))
    $lines.Add(('GC {0} | CFD ≈ {1} | P/L {2} điểm ({3}R)' -f (Format-Px $px), $cfdTxt, (& $sign $pnl), (& $sign $r)))
    $lines.Add(('Lý do: {0}' -f [string]$row.reason))
    $lines.Add(('Vào {0} · SL {1} · TP {2} · MFE {3} / MAE {4} điểm · basis {5} ({6})' -f $row.entry, $row.sl, $row.tp, $row.mfe_pts, $row.mae_pts, $b.ToString('0.0#', $Inv), $bs.Src))
    $lines.Add(('Giờ: {0} UTC+7' -f [string]$row.time_local))
    return ($lines -join "`n")
}

function Invoke-TradeEvents($cfg) {
    try {
        if (-not (Test-Path -LiteralPath $EventsCsvPath)) { return }
        $text = Read-SharedText $EventsCsvPath
        if ([string]::IsNullOrWhiteSpace($text)) { return }
        $rows = @($text | ConvertFrom-Csv)
        $sent = Read-EventsState
        $changed = $false; $eng = $null
        foreach ($row in $rows) {
            $id = [string]$row.event_id
            if ([string]::IsNullOrWhiteSpace($id) -or $sent.Contains($id)) { continue }
            if ([string]$row.push -ne '1') {
                [void]$sent.Add($id); $changed = $true
                Write-Log ("Event logged only (stale/backfill): $id")
                continue
            }
            if (-not $eng) { $eng = Load-EngineState }
            $msg = Build-EventText $row $eng
            $res = Send-Telegram $cfg.Token $cfg.ChatId $msg
            if ($res.Ok) { [void]$sent.Add($id); $changed = $true; Write-Log ("Sent event $id") }
            else { Write-Log ("Send failed for event $id : " + $res.Error) 'ERROR' }
        }
        if ($changed) {
            if ($sent.Count -gt 500) { $sent.RemoveRange(0, $sent.Count - 500) }
            Write-JsonFile $EventsStatePath ([ordered]@{ sent_ids = @($sent.ToArray()) })
        }
    } catch {
        Write-Log ('Trade events error: ' + (Protect-Secret $_.Exception.Message $cfg.Token)) 'ERROR'
    }
}

function Invoke-WatchLoop($cfg) {
    Write-Log 'Sender v1.3 started, watching engine_alerts.csv'
    $state = Read-SenderState
    while ($true) {
        try {
            $state = Read-SenderState
            $rows = Read-AlertRows
            $idsNow = @($rows | ForEach-Object { Get-RowId $_ })

            if (-not $state.initialized) {
                $state.sent_ids = @($idsNow | Where-Object { $_ })
                $state.initialized = $true
                Save-SenderState $state
                Write-Log ("Initialized; marked {0} existing alert(s) as already seen (no backlog)" -f $state.sent_ids.Count)
            } else {
                $eng = $null
                $sentChanged = $false
                foreach ($row in $rows) {
                    $id = Get-RowId $row
                    if ([string]::IsNullOrWhiteSpace($id)) { continue }
                    if ($state.sent_ids -contains $id) { continue }
                    $score = Get-RowScore $row
                    $atype = [string]$row.alert_type
                    $inw = [string]$row.in_window
                    if (-not [string]::IsNullOrWhiteSpace($inw) -and $inw.Trim() -ne '1') {
                        $state.sent_ids += $id
                        $sentChanged = $true
                        Write-Log ("Logged only, outside push window: $id type=$atype score=$score")
                        continue
                    }
                    if ([string]$row.add_status -eq 'DUP') {
                        $state.sent_ids += $id
                        $sentChanged = $true
                        Write-Log ("Logged only, same-direction duplicate without new evidence: $id parent=" + [string]$row.parent_id)
                        continue
                    }
                    # 18/11/2026: stale guard - never push an alert first seen more than 15 min after its time
                    $whenS = [string]$row.($Col.TimeLocal); $whenT = [datetime]::MinValue
                    if ([datetime]::TryParseExact($whenS, 'yyyy-MM-dd HH:mm:ss', $Inv, [Globalization.DateTimeStyles]::None, [ref]$whenT)) {
                        if (((Get-LocalNow) - $whenT).TotalMinutes -gt 15) {
                            $state.sent_ids += $id
                            $sentChanged = $true
                            Write-Log ("Logged only, stale alert (>15 min old when first seen): $id")
                            continue
                        }
                    }
                    if ($score -lt $MinScore -and $atype -ne 'C_BREAKOUT') {
                        $state.sent_ids += $id
                        $sentChanged = $true
                        Write-Log ("Skip $id score=$score (< $MinScore)")
                        continue
                    }
                    if (-not $eng) { $eng = Load-EngineState }
                    $text = Build-AlertText $row $eng
                    # 18/11/2026: Asia-session tag (push window temporarily opened before 14:00 UTC+7)
                    if ($whenT -ne [datetime]::MinValue -and $whenT.Hour -lt 14 -and $whenT.Hour -ge 6) { $text = "🌏 Phiên Á: C/E yếu hơn London, cân nhắc giảm khối lượng`n" + $text }
                    $result = Send-Telegram $cfg.Token $cfg.ChatId $text
                    if ($result.Ok) {
                        $state.sent_ids += $id
                        $sentChanged = $true
                        Write-Log ("Sent $id score=$score")
                    } else {
                        Write-Log ("Send failed for $id : " + $result.Error) 'ERROR'
                        # leave id unsent so we retry next loop
                    }
                }
                if ($sentChanged) { Save-SenderState $state }
            }
            Invoke-TradeEvents $cfg
            Invoke-Outbox $cfg
        } catch {
            $safe = Protect-Secret $_.Exception.Message $cfg.Token
            Write-Log $safe 'ERROR'
        }
        Start-Sleep -Seconds $PollSeconds
    }
}

# --- 20/11/2026: mau tin co dinh (tg_format.ps1). Loi dinh dang -> dung mau cu, khong bo tin ---
function Build-AlertText($row, $eng) {
    try {
        if (Get-Command Format-SignalNew -ErrorAction SilentlyContinue) {
            $t = Format-SignalNew $row $eng
            if ($t -and $t.Length -gt 30 -and $t -match 'TP' -and $t -match 'SL') { return $t }
        }
    } catch { Write-Log ('Format-SignalNew loi, dung mau cu: ' + $_.Exception.Message) 'WARN' }
    return Build-AlertTextLegacy $row $eng
}
function Build-EventText($row, $eng) {
    try {
        if (Get-Command Format-EventNew -ErrorAction SilentlyContinue) {
            $t = Format-EventNew $row $eng
            if ($t -and $t.Length -gt 30) { return $t }
        }
    } catch { Write-Log ('Format-EventNew loi, dung mau cu: ' + $_.Exception.Message) 'WARN' }
    return Build-EventTextLegacy $row $eng
}

# --- 20/11/2026: hop thu di (tg_outbox) cho ban tom tat vung truoc phien (zone_snapshot.py). Chi ban GC chinh (khong shadow). ---
$OutboxDir = 'C:\GrokWork\tg_outbox'
function Invoke-Outbox($cfg) {
    if ($Shadow13) { return }
    try {
        if (-not (Test-Path -LiteralPath $OutboxDir)) { return }
        foreach ($f in @(Get-ChildItem -LiteralPath $OutboxDir -Filter '*.txt' -File | Sort-Object Name)) {
            if (((Get-Date) - $f.LastWriteTime).TotalMinutes -gt 60) {
                Move-Item -LiteralPath $f.FullName -Destination ($f.FullName + '.expired') -Force
                Write-Log ('Outbox expired (>60 min), not sent: ' + $f.Name) 'WARN'; continue
            }
            $text = [System.IO.File]::ReadAllText($f.FullName, (New-Object System.Text.UTF8Encoding $false))
            if ([string]::IsNullOrWhiteSpace($text)) { Move-Item -LiteralPath $f.FullName -Destination ($f.FullName + '.empty') -Force; continue }
            $res = Send-Telegram $cfg.Token $cfg.ChatId $text
            if ($res.Ok) {
                $mid = ''; if ($res.Response -and $res.Response.result) { $mid = [string]$res.Response.result.message_id }
                Move-Item -LiteralPath $f.FullName -Destination ($f.FullName + '.sent') -Force
                Write-Log ('Outbox sent ' + $f.Name + ' ok=true message_id=' + $mid)
            } else {
                Write-Log ('Outbox send failed ' + $f.Name + ' : ' + $res.Error) 'ERROR'; break
            }
        }
    } catch { Write-Log ('Outbox error: ' + (Protect-Secret $_.Exception.Message $cfg.Token)) 'ERROR' }
}


# --- main ---
$exitCode = 0
try {
    $cfg = Read-Config
    if ($OnceTest) {
        $exitCode = Invoke-TestSend $cfg
    } else {
        $created = $false
        $mutex = New-Object System.Threading.Mutex($false, $MutexName, [ref]$created)
        $owned = $false
        try {
            $owned = $mutex.WaitOne(0)
        } catch {
            $owned = $false
        }
        if (-not $owned) {
            Write-Log 'Another sender instance is already running; exiting'
            Write-Output 'ALREADY_RUNNING'
            if ($mutex) { $mutex.Dispose() }
            exit 0
        }
        try {
            Invoke-WatchLoop $cfg
        } finally {
            try { $mutex.ReleaseMutex() } catch {}
            $mutex.Dispose()
        }
    }
} catch {
    Write-Log ("Fatal: " + $_.Exception.Message) 'ERROR'
    Write-Output ('FATAL=' + $_.Exception.Message)
    $exitCode = 1
}
exit $exitCode
