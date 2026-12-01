# install_tasks.ps1 — đăng ký HE-DailyReport (07:30 giờ máy VPS mỗi ngày) và HE-DailyReport-Watch (5 phút/lần + lúc đăng nhập).
# Máy VPS dùng SE Asia Standard Time, trùng 07:30 Asia/Saigon = 00:30 UTC. Chạy trong phiên Administrator.
# Không đụng task cảnh báo khác. Không in token.
$ErrorActionPreference = 'Stop'
$pyw = 'C:\Program Files\Python312\pythonw.exe'
$d = 'C:\GrokWork\daily_report'
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -MultipleInstances IgnoreNew -StartWhenAvailable
$prin = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

$a1 = New-ScheduledTaskAction -Execute $pyw -Argument "`"$d\daily_report.py`"" -WorkingDirectory $d
$t1 = New-ScheduledTaskTrigger -Daily -At '07:30'
Register-ScheduledTask -TaskName 'HE-DailyReport' -Action $a1 -Trigger $t1 -Settings $set -Principal $prin -Force | Out-Null

$a2 = New-ScheduledTaskAction -Execute $pyw -Argument "`"$d\daily_watch.py`"" -WorkingDirectory $d
$t2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$t3 = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$t3.Delay = 'PT2M'
Register-ScheduledTask -TaskName 'HE-DailyReport-Watch' -Action $a2 -Trigger @($t2, $t3) -Settings $set -Principal $prin -Force | Out-Null

# Ngày cài: không chạy bù ca 07:30 đã qua. Ca chính thức bắt đầu từ sáng hôm sau.
$py = 'C:\Program Files\Python312\python.exe'
& $py -c "import os,sys,json,datetime as dt; p=r'C:\GrokWork\daily_report\state\last_run.json'; os.makedirs(os.path.dirname(p),exist_ok=True); d={}; 
try: d=json.load(open(p,encoding='utf-8'))
except Exception: d={}
if not d.get('first_scheduled'):
    t=dt.datetime.now(); nxt=(t+dt.timedelta(days=1)).strftime('%Y-%m-%d') if (t.hour,t.minute)>=(7,30) else t.strftime('%Y-%m-%d')
    d['first_scheduled']=nxt; d['installed_ts']=t.strftime('%Y-%m-%d %H:%M:%S')
    json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('first_scheduled=', d.get('first_scheduled'))
"

Get-ScheduledTask -TaskName HE-DailyReport,HE-DailyReport-Watch | ForEach-Object {
    $i = $_ | Get-ScheduledTaskInfo
    [PSCustomObject]@{ Task=$_.TaskName; State=$_.State; Next=$i.NextRunTime; Last=$i.LastRunTime }
} | Format-List
