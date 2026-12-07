# Install daily VPS-LogRotate at 03:30 (after planned 03:00 backup)
$ErrorActionPreference = 'Stop'
$script = 'C:\GrokWork\maintenance\rotate_logs.ps1'
if (-not (Test-Path $script)) { throw "Missing $script" }
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$script`""
$trigger = New-ScheduledTaskTrigger -Daily -At 03:30
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 1)
$principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName 'VPS-LogRotate' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
$t = Get-ScheduledTask -TaskName 'VPS-LogRotate'
$i = $t | Get-ScheduledTaskInfo
Write-Host ("Installed {0} State={1} Next={2}" -f $t.TaskName, $t.State, $i.NextRunTime)
