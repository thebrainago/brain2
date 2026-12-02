# tele_watch.ps1 (VPS 01/12/2026) - canh cac thanh phan Telegram trong tele_components.json (task VPS-TeleWatch, 5 phut/lan).
# Thanh phan enabled ma khong co process python chay script do -> chay lai task cua no, CHI KHI RAM du (free >= min_free_mb va commit <= max_commit_pct).
# Process song nhung file trang thai cu hon stale_s -> ghi log (khong tu kill). Khong dung Fxaurum, terminal MT5, token. Khong gui tin.
$ErrorActionPreference = 'Continue'
$cfgPath = 'C:\GrokWork\common\tele_components.json'
$log = 'C:\GrokWork\common\tele_watch.log'
function W($m) { try { if ((Test-Path $log) -and (Get-Item $log).Length -gt 500000) { Move-Item $log ($log + '.1') -Force }; Add-Content -Path $log -Value ((Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + ' ' + $m) -Encoding UTF8 } catch {} }
try { $cfg = Get-Content $cfgPath -Raw -Encoding UTF8 | ConvertFrom-Json } catch { W ('doc cau hinh loi: ' + $_.Exception.Message); exit 1 }
$os = Get-CimInstance Win32_OperatingSystem
$free = [int]($os.FreePhysicalMemory / 1024)
$commit = [math]::Round(100.0 * ($os.TotalVirtualMemorySize - $os.FreeVirtualMemory) / $os.TotalVirtualMemorySize, 1)
$ramOk = ($free -ge [int]$cfg.min_free_mb) -and ($commit -le [double]$cfg.max_commit_pct)
$procs = @(Get-CimInstance Win32_Process -Filter "Name like 'python%'" | % { [string]$_.CommandLine })
foreach ($c in $cfg.components) {
    if (-not $c.enabled) { continue }
    $alive = @($procs | ? { $_ -like ('*' + $c.script + '*') }).Count -gt 0
    if (-not $alive -and $c.fresh_alive_s -and $c.status -and (Test-Path $c.status)) {   # vd gia CFD do he_run ghi -> coi la song
        if (((Get-Date) - (Get-Item $c.status).LastWriteTime).TotalSeconds -lt [double]$c.fresh_alive_s) { continue }
    }
    if ($alive) {
        if ($c.status -and (Test-Path $c.status)) {
            $age = ((Get-Date) - (Get-Item $c.status).LastWriteTime).TotalSeconds
            if ($age -gt [double]$c.stale_s) { W ('{0}: process song nhung trang thai cu {1}s' -f $c.name, [int]$age) }
        }
        continue
    }
    if (-not $ramOk) { W ('{0}: khong chay, KHONG bat lai vi RAM free {1} MB commit {2}%' -f $c.name, $free, $commit); continue }
    try { Start-ScheduledTask -TaskName $c.task; W ('{0}: khong chay -> bat lai task {1} (free {2} MB, commit {3}%)' -f $c.name, $c.task, $free, $commit) } catch { W ('{0}: bat lai loi ' -f $c.name + $_.Exception.Message) }
    Start-Sleep -Seconds 5
}
