# install_macro.ps1 (VPS 01/12/2026) - macro_filter LOG-ONLY: lay du lieu vi mo 05:30 va 13:00 gio VN, ghi C:\GrokWork\data\macro_filter.
# Khong gui Telegram, khong doi plan/diem. Dong macro trong tin truoc phien bi short_msg bo, nen khong ra kenh.
$py = 'C:\Program Files\Python312\pythonw.exe'
$pr = New-ScheduledTaskPrincipal -UserId 'Administrator' -LogonType Interactive -RunLevel Limited
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -Priority 7
$a = New-ScheduledTaskAction -Execute $py -Argument '"C:\GrokWork\macro_filter\macro_filter.py"' -WorkingDirectory 'C:\GrokWork\macro_filter'
Register-ScheduledTask -TaskName 'VPS-MacroFilter' -Action $a -Trigger @((New-ScheduledTaskTrigger -Daily -At '05:30'), (New-ScheduledTaskTrigger -Daily -At '13:00')) -Principal $pr -Settings $set -Description 'macro_filter log-only (VPS). Khong gui Telegram.' -Force | Out-Null
Write-Output 'task VPS-MacroFilter 05:30 13:00'
