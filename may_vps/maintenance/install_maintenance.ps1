# install_maintenance.ps1 — dang ky task VPS-LogRotate chay 03:30 moi ngay (sau VPS-Backup 03:00).
# Gio may = gio Viet Nam. Idempotent. Khong reboot, khong dong app, khong in secret.
$ErrorActionPreference = 'Stop'
$script = 'C:\GrokWork\maintenance\rotate_logs.ps1'
if (-not (Test-Path $script)) { throw "Missing $script" }
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "C:\GrokWork\maintenance\rotate_logs.ps1"' -WorkingDirectory 'C:\GrokWork\maintenance'
$trigger = New-ScheduledTaskTrigger -Daily -At '03:30'
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1)
$principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName 'VPS-LogRotate' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description 'Xoay/nen log GrokWork (30 ngay). Khong xoa state, secret, vps_backup, file feed .scid.' -Force | Out-Null
$t = Get-ScheduledTask -TaskName 'VPS-LogRotate'
$i = $t | Get-ScheduledTaskInfo
Write-Output ("TASK=VPS-LogRotate State=" + $t.State + " Next=" + $i.NextRunTime)
