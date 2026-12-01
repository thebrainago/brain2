# install_snap.ps1 (VPS 01/12/2026; 09:06 them gio DST: Au 13:00 khi London mua he, My 18:30 khi New York mua he - script tu bo lan chay sai gio qua common\sess_times.py) - task tin VUNG/BIAS truoc phien (gio VN): A 06:30, AU 14:00, MY 19:30, cho XAU (zone_snapshot.py -> tg_outbox -> tg_sender.ps1)
# va US500 (idx_zone_snapshot.py --sym ES -> idx_send/tg_route). Script tu bo qua cuoi tuan va khi lech lich > 45 phut.
$py = 'C:\Program Files\Python312\pythonw.exe'
$pr = New-ScheduledTaskPrincipal -UserId 'Administrator' -LogonType Interactive -RunLevel Limited
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -Priority 7
$L = @(
  @{N='VPS-ZoneSnap-Asia'; S='C:\GrokWork\zone_snapshot\zone_snapshot.py'; A='--session asia'; T=@('06:30')},
  @{N='VPS-ZoneSnap-EU';   S='C:\GrokWork\zone_snapshot\zone_snapshot.py'; A='--session eu';   T='13:00','14:00'},
  @{N='VPS-ZoneSnap-US';   S='C:\GrokWork\zone_snapshot\zone_snapshot.py'; A='--session us';   T='18:30','19:30'},
  @{N='VPS-IdxSnap-Asia';  S='C:\GrokWork\idx_alerts\idx_zone_snapshot.py'; A='--session asia --sym ES'; T=@('06:30')},
  @{N='VPS-IdxSnap-EU';    S='C:\GrokWork\idx_alerts\idx_zone_snapshot.py'; A='--session eu --sym ES';   T='13:00','14:00'},
  @{N='VPS-IdxSnap-US';    S='C:\GrokWork\idx_alerts\idx_zone_snapshot.py'; A='--session us --sym ES';   T='18:30','19:30'}
)
foreach ($x in $L) {
  $a = New-ScheduledTaskAction -Execute $py -Argument ('"{0}" {1}' -f $x.S, $x.A) -WorkingDirectory (Split-Path $x.S)
  $t = @($x.T | % { New-ScheduledTaskTrigger -Daily -At $_ })
  Register-ScheduledTask -TaskName $x.N -Action $a -Trigger $t -Principal $pr -Settings $set -Description 'Tin vung/bias truoc phien (VPS). Khong dat lenh.' -Force | Out-Null
  Write-Output ('task ' + $x.N + ' ' + ($x.T -join ','))
}
