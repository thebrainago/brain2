# Dang ky Task Scheduler cho he 29/11 (chay trong phien dang nhap Administrator, can de MT5 python noi duoc terminal).
$py = "C:\Program Files\Python312\pythonw.exe"; $d = "C:\GrokWork\he_2911"
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew
$a1 = New-ScheduledTaskAction -Execute $py -Argument "$d\he_run.py" -WorkingDirectory $d
$t1 = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERNAME"; $t1.Delay = "PT2M"
Register-ScheduledTask -TaskName "HE2911-Run" -Action $a1 -Trigger $t1 -Settings $set -Force | Out-Null
$a2 = New-ScheduledTaskAction -Execute $py -Argument "$d\he_watch.py" -WorkingDirectory $d
$t2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$t3 = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERNAME"; $t3.Delay = "PT3M"
Register-ScheduledTask -TaskName "HE2911-Watch" -Action $a2 -Trigger @($t2, $t3) -Settings $set -Force | Out-Null
$a3 = New-ScheduledTaskAction -Execute "C:\Program Files\MetaTrader 5\terminal64.exe" -WorkingDirectory "C:\Program Files\MetaTrader 5"
$t4 = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERNAME"; $t4.Delay = "PT1M"
Register-ScheduledTask -TaskName "HE2911-MT5Demo" -Action $a3 -Trigger $t4 -Settings $set -Force | Out-Null
Get-ScheduledTask -TaskName HE2911-* | Select TaskName, State
