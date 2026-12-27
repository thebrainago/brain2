# Report filenames with possible leftover secrets. Never print the secret values.
$root = 'C:\GrokWork\vps_backup\public_staging'
$hits = 0
$AcctReal = '263' + '646' + '760'
$AcctDemo = '434' + '592' + '421'
$binExt = @('.png','.jpg','.jpeg','.gif','.webp','.ico','.exe','.dll','.pyd','.so','.bin','.ex5','.ex4')
Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object {
    $rel = $_.FullName.Substring($root.Length)
    $reasons = @()
    if ($_.Name -eq 'BAN_GIAO_PRIVATE.md') { $reasons += 'private_md' }
    if ($_.Name -eq 'tg_config.json') { $reasons += 'tg_config_present' }
    if ($_.Name -eq 'license.key' -or $_.Extension -eq '.dat') { $reasons += 'secret_filename' }
    if ($_.Name -eq 'key.txt') { $reasons += 'secret_filename' }
    if ($rel -match '(?i)gemini_mem\\(memory\\history\\.jsonl|eval\\shadow_reports\\.jsonl)$') { $reasons += 'gemini_mem_private_log' }   # 2026-12-26 GB-100
    if (@('.zip','.gz','.7z','.rar','.scid') -contains $_.Extension.ToLower()) { $reasons += 'feed_or_zip' }
    $ext = $_.Extension.ToLower()
    if ($reasons.Count -eq 0 -and $binExt -notcontains $ext -and $_.Length -le 20MB) {
        $text = $null
        try { $text = [System.IO.File]::ReadAllText($_.FullName) } catch { return }
        if ($text -match '\d{8,}:[A-Za-z0-9_-]{20,}') { $reasons += 'bot_token_pattern' }
        if ($text -match '(?i)bot_token["\s:=]+(?!__REDACTED__)(?!\[REDACTED)[A-Za-z0-9:_-]{10,}') { $reasons += 'bot_token_field' }
        if ($text -match '(?i)chat[_-]?id["\s:=,-]+(?!__REDACTED__)-?\d{6,}') { $reasons += 'chat_id_value' }
        if ($text -match '-100\d{9,13}') { $reasons += 'tg_channel_id' }
        if ($text.Contains($AcctReal)) { $reasons += 'acct_real' }
        if ($text.Contains($AcctDemo)) { $reasons += 'acct_demo' }
        if ($text -match '(?i)(password|passwd)\s*[:=]\s*(?!__REDACTED__)(?!\[REDACTED)\S+') { $reasons += 'password_assign' }
        if ($text -match '[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}') { $reasons += 'email' }
    }
    if ($reasons.Count -gt 0) {
        $hits++
        Write-Output ("HIT " + $rel + " :: " + ($reasons -join ','))
    }
}
Write-Output ("HIT_COUNT=" + $hits)
foreach ($p in @('RESTORE.md','restore.ps1','requirements.txt','tasks\VPS-Backup.xml','tasks\HE2911-Run.xml','mt5_demo\MQL5\Experts\he2911\BRAIN_XuLiLenh_r5L.mq5','inventory\pip_freeze.txt')) {
    $ok = Test-Path (Join-Path $root $p)
    Write-Output ("EXISTS " + $p + "=" + $ok)
}
