# install_backup_task.ps1 — dang ky task VPS-Backup chay 03:00 moi ngay (gio may = gio Viet Nam).
# Idempotent. Khong reboot, khong dong app, khong in secret.
$ErrorActionPreference = 'Stop'
$script = 'C:\GrokWork\vps_backup\vps_backup_daily.ps1'
if (-not (Test-Path $script)) { throw "Missing $script" }
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 20) -Priority 8
$pr = New-ScheduledTaskPrincipal -UserId 'Administrator' -LogonType Interactive -RunLevel Limited
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "C:\GrokWork\vps_backup\vps_backup_daily.ps1"' -WorkingDirectory 'C:\GrokWork\vps_backup'
$t = New-ScheduledTaskTrigger -Daily -At '03:00'
Register-ScheduledTask -TaskName 'VPS-Backup' -Action $a -Trigger $t -Principal $pr -Settings $set -Description 'Sao luu public (khong secret) vao C:\GrokWork\vps_backup\public_staging, ghi status. Khong day git/Drive.' -Force | Out-Null
$info = Get-ScheduledTask -TaskName 'VPS-Backup' | Get-ScheduledTaskInfo
Write-Output ("TASK=VPS-Backup State=" + (Get-ScheduledTask -TaskName 'VPS-Backup').State + " Next=" + $info.NextRunTime)
