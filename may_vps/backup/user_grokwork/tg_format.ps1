# tg_format.ps1 - mau tin Telegram co dinh (chi dinh dang, khong doi logic tin hieu). Dot-source tu tg_sender.ps1 / tg_sender_idx.ps1.
# Loi bat ky -> sender tu dung ve mau cu (khong bao gio bo tin). Xem C:\GrokWork\TELEGRAM_FORMAT.md
$script:FmtInv = [Globalization.CultureInfo]::InvariantCulture

function Fmt-SymName { $s = Get-Variable -Name Sym -Scope Script -ErrorAction SilentlyContinue; if ($s -and $s.Value) { return [string]$s.Value }; return 'GC' }
function Fmt-Px($v) {
    $d = 0.0
    if (-not [double]::TryParse(([string]$v), [Globalization.NumberStyles]::Float, $script:FmtInv, [ref]$d)) { return 'KHÔNG CÓ' }
    $f = '0.0'; if ((Fmt-SymName) -ne 'GC') { $f = '0.00' }
    return $d.ToString($f, $script:FmtInv)
}
function Fmt-Sign($v) {
    $d = 0.0
    if (-not [double]::TryParse(([string]$v), [Globalization.NumberStyles]::Float, $script:FmtInv, [ref]$d)) { return 'KHÔNG CÓ' }
    if ($d -ge 0) { return '+' + $d.ToString('0.0#', $script:FmtInv) } else { return $d.ToString('0.0#', $script:FmtInv) }
}
function Fmt-SetLetter([string]$atype) { if ($atype -eq 'C_BREAKOUT') { return 'C' } elseif ($atype -eq 'E_SCORE4') { return 'E' } else { return $null } }
function Fmt-Hm([string]$id)  { if ($id -match '^\d{8}(\d{2})(\d{2})\d{2}') { return $Matches[1] + $Matches[2] }; return '????' }
function Fmt-Hms([string]$id) { if ($id -match '^\d{8}(\d{2})(\d{2})(\d{2})') { return ('{0}:{1}:{2}' -f $Matches[1], $Matches[2], $Matches[3]) }; return 'KHÔNG CÓ' }
function Fmt-ShortId([string]$set, [string]$id) { return ('{0}-{1}' -f $set, (Fmt-Hm $id)) }
function Fmt-Dir([string]$d) {
    if (($d).Trim().ToLower() -match '^(long|mua|buy)$') { return @{ Key = 'long'; Label = 'MUA'; Emoji = '🟩' } }
    return @{ Key = 'short'; Label = 'BÁN'; Emoji = '🟥' }
}
function Fmt-Time($s) { $t = [datetime]::MinValue; if ([datetime]::TryParseExact([string]$s, 'yyyy-MM-dd HH:mm:ss', $script:FmtInv, [Globalization.DateTimeStyles]::None, [ref]$t)) { return $t }; return $null }

function Fmt-FindAlert([string]$id) {
    foreach ($r in @(Read-AlertRows)) { if ((Get-RowId $r) -eq $id) { return $r } }
    return $null
}

# Lenh nguoc chieu con mo (chua co event final) cung bo, da duoc day (in_window=1), trong 240 phut
function Fmt-FindOpenOpposite($row) {
    $myId = Get-RowId $row
    $myDir = (Fmt-Dir ([string]$row.direction)).Key
    $now = Fmt-Time $row.time_local
    if (-not $now) { return $null }
    $closed = @{}
    try {
        if ($script:EventsCsvPath -and (Test-Path -LiteralPath $script:EventsCsvPath)) {
            foreach ($e in @((Read-SharedText $script:EventsCsvPath) | ConvertFrom-Csv)) { if ([string]$e.final -eq '1') { $closed[[string]$e.trade_id] = 1 } }
        }
    } catch {}
    $best = $null; $bestT = $null
    foreach ($r in @(Read-AlertRows)) {
        $id = Get-RowId $r
        if ($id -eq $myId) { continue }
        if ([string]$r.add_status -eq 'DUP' -or [string]$r.add_status -eq 'ADD') { continue }
        if ([string]$r.in_window -ne '1') { continue }
        $set = Fmt-SetLetter ([string]$r.alert_type); if (-not $set) { continue }
        if ($set -eq 'E' -and (Get-RowScore $r) -lt 4) { continue }
        if ((Fmt-Dir ([string]$r.direction)).Key -eq $myDir) { continue }
        if ($closed.ContainsKey($id)) { continue }
        $rt = Fmt-Time $r.time_local; if (-not $rt) { continue }
        $age = ($now - $rt).TotalMinutes
        if ($age -lt 0 -or $age -gt 240) { continue }
        if ($null -eq $bestT -or $rt -gt $bestT) { $best = $r; $bestT = $rt }
    }
    return $best
}

function Fmt-Conv($eng) {
    # basis that (OTL khop cung phut) -> doi GC sang CFD; khong co -> gia GC va ghi ro
    $r = @{ Real = $false; Basis = 0.0 }
    if ((Fmt-SymName) -ne 'GC') { return $r }
    try {
        if (Get-Command Get-Basis -ErrorAction SilentlyContinue) {
            $bs = Get-Basis $eng
            if ($bs -and $null -ne $bs.Basis -and [string]$bs.Src -ne 'mặc định' -and [string]$bs.Src -ne 'KHÔNG CÓ') { $r.Real = $true; $r.Basis = [double]$bs.Basis }   # XSD-8
        }
    } catch {}
    return $r
}
function Fmt-PxC($v, $cv) {
    $d = 0.0
    if ((Fmt-SymName) -eq 'GC' -and $cv.Real -and [double]::TryParse(([string]$v), [Globalization.NumberStyles]::Float, $script:FmtInv, [ref]$d)) { return ($d - $cv.Basis).ToString('0.0', $script:FmtInv) }
    return (Fmt-Px $v)
}
$script:FmtCT = '⚠️ NGƯỢC XU HƯỚNG · giảm size, TP nhanh'
function Fmt-StrengthInfo($row) {
    $txt = ([string]$row.($Col.Levels)) + ' ' + ([string]$row.($Col.Signals))
    $g = New-Object System.Collections.Generic.List[string]
    $names = @()
    foreach ($t in ([string]$row.($Col.Signals) -split '[|,]')) {
        $w = ($t.Trim() -split '\s+')[0]; if (-not $w) { continue }
        $w = ($w -replace '_(BUY|SELL|BULL|BEAR)$', '').ToLower() -replace '_', ' '
        if ($names -notcontains $w) { $names += $w }
    }
    $n = 1
    if ($txt -match '(^|[^A-Za-z])(POC|VAH|VAL|VWAP|IB_|PD_)') { $names += 'profile'; $n++ }
    if ($txt -match '(put|call|gex|flip|maxpain|wall|otl|gld|fxa)') { $names += 'options'; $n++ }
    $lab = 'Yếu'; if ($n -ge 3) { $lab = 'Mạnh' } elseif ($n -eq 2) { $lab = 'TB' }
    return @{ Lab = $lab; Src = ($names -join ' + ') }
}
function Fmt-CtLine($dirKey) {
    if ((Fmt-SymName) -ne 'GC') { return $null }
    $bj = Fmt-Bias
    if ($bj) {
        $raw = [string]$bj.raw
        if (($raw -eq 'LONG' -or $raw -eq 'SHORT') -and (($raw -eq 'LONG') -ne ($dirKey -eq 'long'))) { return $script:FmtCT }
    }
    return $null
}

$script:FmtBiasPath = 'C:\GrokWork\watch\bias.json'
function Fmt-Bias {
    # bias hien tai do watchdog ghi moi ~60s; cu >10 phut -> bo qua (khong gan nhan)
    try {
        if (-not (Test-Path -LiteralPath $script:FmtBiasPath)) { return $null }
        $j = (Read-SharedText $script:FmtBiasPath) | ConvertFrom-Json
        $t = [datetime]::MinValue
        if (-not [datetime]::TryParseExact([string]$j.ts, 'yyyy-MM-dd HH:mm:ss', $script:FmtInv, [Globalization.DateTimeStyles]::None, [ref]$t)) { return $null }
        if (((Get-Date) - $t).TotalSeconds -gt 600) { return $null }
        return $j
    } catch { return $null }
}

function Fmt-Hm5([string]$t) { if ($t -match '(\d\d:\d\d)(:\d\d)?\s*$') { return $Matches[1] }; return $t }

function Format-SignalNew($row, $eng) {
    $atype = [string]$row.alert_type
    $set = Fmt-SetLetter $atype
    if (-not $set) { return $null }
    $sym = Fmt-SymName
    $dir = Fmt-Dir ([string]$row.($Col.Direction))
    $id = Get-RowId $row
    $short = Fmt-ShortId $set $id
    $when = [string]$row.($Col.TimeLocal); $hm = Fmt-Hm5 $when
    $entry = [string]$row.($Col.Price); $tp = [string]$row.tp; $sl = [string]$row.sl
    if ($set -eq 'C') { $setTxt = 'Bộ C' } else { $setTxt = ('Bộ E {0}/5' -f [string]$row.($Col.Score)) }
    $cv = Fmt-Conv $eng
    $st = Fmt-StrengthInfo $row
    $lines = New-Object System.Collections.Generic.List[string]
    $isAdd = ([string]$row.add_status -eq 'ADD')
    $symTag = ''; if ($sym -ne 'GC') { $symTag = (' {0} · 🧪' -f $sym) }
    if ($isAdd) {
        $pid0 = [string]$row.parent_id
        $parent = Fmt-FindAlert $pid0
        $pset = $set; if ($parent) { $ps = Fmt-SetLetter ([string]$parent.alert_type); if ($ps) { $pset = $ps } }
        $pdir = $dir; if ($parent) { $pdir = Fmt-Dir ([string]$parent.direction) }
        $lines.Add(('⚠️ CẬP NHẬT {0} · {1} · Dồn lệnh {2}{3} · {4} · {5}' -f (Fmt-ShortId $pset $pid0), $hm, $pdir.Label, $symTag, $setTxt, $st.Lab))
        if ($parent) {
            $lines.Add(('Vào thêm {0} · SL {1}→{2} · TP {3}→{4}' -f (Fmt-PxC $entry $cv), (Fmt-PxC $parent.sl $cv), (Fmt-PxC $sl $cv), (Fmt-PxC $parent.tp $cv), (Fmt-PxC $tp $cv)))
        } else {
            $lines.Add(('Vào thêm {0} · SL {1} · TP {2}' -f (Fmt-PxC $entry $cv), (Fmt-PxC $sl $cv), (Fmt-PxC $tp $cv)))
        }
    } else {
        $rev = Fmt-FindOpenOpposite $row
        if ($rev) {
            $rset = Fmt-SetLetter ([string]$rev.alert_type); $rid = Get-RowId $rev; $rdir = Fmt-Dir ([string]$rev.direction)
            $lines.Add(('⚠️ CẬP NHẬT {0} · {1} · Đảo hướng {2}→{3}' -f (Fmt-ShortId $rset $rid), $hm, $rdir.Label, $dir.Label))
        }
        $lines.Add(('{0} {1}{2} · {3} · {4}' -f $dir.Emoji, $dir.Label, $symTag, $setTxt, $st.Lab))
        $lines.Add(('Vào {0} · SL {1} · TP {2}' -f (Fmt-PxC $entry $cv), (Fmt-PxC $sl $cv), (Fmt-PxC $tp $cv)))
    }
    $lines.Add(('Nguồn: {0}' -f $st.Src))
    $ct = Fmt-CtLine $dir.Key
    if ($ct) { $lines.Add($ct) }
    if ($sym -eq 'GC' -and -not $cv.Real) { $lines.Add('KHÔNG CÓ basis CFD · giá GC') }
    $lines.Add(('{0} · {1}' -f $short, $hm))
    return ($lines -join "`n")
}

function Format-EventNew($row, $eng) {
    $kind = [string]$row.event
    $set = Fmt-SetLetter ([string]$row.alert_type)
    if (-not $set) { return $null }
    $sym = Fmt-SymName
    $dir = Fmt-Dir ([string]$row.direction)
    $tid = [string]$row.trade_id
    $short = Fmt-ShortId $set $tid
    $label = @{
        'TP' = @('✅', 'Chạm TP'); 'SL' = @('❌', 'Chạm SL'); 'BE' = @('🛡️', 'Đạt +1R'); 'TIME' = @('⏱️', 'Hết giờ theo dõi')
        'CUT' = @('⚠️', 'Cân nhắc cắt'); 'WARN' = @('⚠️', 'Cảnh báo dòng lệnh ngược'); 'HOLD' = @('👍', 'Giữ'); 'END' = @('🏁', 'Kết thúc theo dõi')
    }
    $m = $label[$kind]; if (-not $m) { $m = @('📍', $kind) }
    $final = ([string]$row.final -eq '1')
    $hm = Fmt-Hm5 ([string]$row.time_local)
    $cv = Fmt-Conv $eng
    $orig = $null; try { $orig = Fmt-FindAlert $tid } catch {}
    $changed = @()
    if ($orig) {
        if ((Fmt-Px $orig.sl) -ne (Fmt-Px $row.sl)) { $changed += ('SL {0}→{1}' -f (Fmt-PxC $orig.sl $cv), (Fmt-PxC $row.sl $cv)) }
        if ((Fmt-Px $orig.tp) -ne (Fmt-Px $row.tp)) { $changed += ('TP {0}→{1}' -f (Fmt-PxC $orig.tp $cv), (Fmt-PxC $row.tp $cv)) }
    }
    $symTag = ''; if ($sym -ne 'GC') { $symTag = (' {0}' -f $sym) }
    $lines = New-Object System.Collections.Generic.List[string]
    $lines.Add(('⚠️ CẬP NHẬT {0} {1}{5} · {2} · {3} {4}' -f $short, $dir.Label, $hm, $m[0], $m[1], $symTag))
    $l2 = ('Giá {0} · P/L {1} điểm · {2}R' -f (Fmt-PxC $row.price $cv), (Fmt-Sign $row.pnl_pts), (Fmt-Sign $row.pnl_R))
    if ($changed.Count -gt 0) { $l2 += (' · ' + ($changed -join ' · ')) }
    if ($final) { $l2 += ' · đóng' }
    $lines.Add($l2)
    if ($sym -eq 'GC' -and -not $cv.Real) { $lines.Add('KHÔNG CÓ basis CFD · giá GC') }
    return ($lines -join "`n")
}

function Format-OutboxText([string]$path) {
    $t = [System.IO.File]::ReadAllText($path, (New-Object System.Text.UTF8Encoding $false))
    return $t
}
