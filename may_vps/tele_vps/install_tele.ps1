# install_tele.ps1 (VPS 01/12/2026) - tao task cho cac thanh phan Telegram (AtLogOn Administrator + AtStartup, pythonw, BelowNormal) va VPS-TeleWatch.
# Dung: powershell -ExecutionPolicy Bypass -File install_tele.ps1 [-Only cfd,zonewatch,...]
# Task chi TAO; bat thanh phan = dat enabled=true trong C:\GrokWork\common\tele_components.json roi Start-ScheduledTask.
param([string[]]$Only)
$py = 'C:\Program Files\Python312\pythonw.exe'
$user = "$env:COMPUTERNAME\Administrator"
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -Priority 7
$pr = New-ScheduledTaskPrincipal -UserId 'Administrator' -LogonType Interactive -RunLevel Limited
$cfg = Get-Content 'C:\GrokWork\common\tele_components.json' -Raw -Encoding UTF8 | ConvertFrom-Json
$i = 0
foreach ($c in $cfg.components) {
    $i++
    if ($Only -and ($Only -notcontains $c.name)) { continue }
    $a = New-ScheduledTaskAction -Execute $py -Argument ('"{0}"' -f $c.script) -WorkingDirectory (Split-Path $c.script)
    $t1 = New-ScheduledTaskTrigger -AtLogOn -User $user; $t1.Delay = ('PT{0}M' -f (2 + $i))
    Register-ScheduledTask -TaskName $c.task -Action $a -Trigger @($t1) -Principal $pr -Settings $set -Description ('Telegram VPS: ' + $c.name + ' (tele_components.json). Khong dat lenh.') -Force | Out-Null
    Write-Output ('task ' + $c.task)
}
if (-not $Only -or ($Only -contains 'telewatch')) {
    $a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "C:\GrokWork\common\tele_watch.ps1"'
    $t1 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
    $t2 = New-ScheduledTaskTrigger -AtLogOn -User $user; $t2.Delay = 'PT10M'
    $s2 = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 4) -Priority 7
    Register-ScheduledTask -TaskName 'VPS-TeleWatch' -Action $a -Trigger @($t1, $t2) -Principal $pr -Settings $s2 -Description 'Canh thanh phan Telegram VPS (tele_watch.ps1), chi bat lai khi RAM du.' -Force | Out-Null
    Write-Output 'task VPS-TeleWatch'
}
