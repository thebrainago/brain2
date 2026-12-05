param([int]$N)
$q="E:\mt5_tester\q$N"; $R='D:\cuoi_tuan\bts\res'
$jobs=Import-Csv D:\cuoi_tuan\bts\jobs.csv
foreach($j in $jobs){
  $claim="$R\$($j.name).claim"
  try { New-Item -ItemType File -Path $claim -ErrorAction Stop | Out-Null } catch { continue }
  "$N $(Get-Date -f HH:mm:ss) $($j.name)" | Add-Content $claim
  $base=Get-Content "$q\MQL5\Profiles\Tester\$($j.set).set"
  if($j.ovr){ $k,$v=$j.ovr -split '='; $base=$base | % { if($_ -match "^$k="){ "$k=$v" } else { $_ } } }
  $base | Set-Content -Encoding ASCII "$q\MQL5\Profiles\Tester\bt_$($j.name).set"
@"
[Tester]
Expert=BRAIN\BRAIN_XuLiLenh_r5.ex5
ExpertParameters=bt_$($j.name).set
Symbol=$($j.sym)
Period=M1
Model=4
ExecutionMode=0
Optimization=0
OptimizationCriterion=0
FromDate=2026.06.01
ToDate=2026.11.27
ForwardMode=0
Deposit=30000
Currency=USD
Leverage=1:500
Report=bt_$($j.name)
ReplaceReport=1
ShutdownTerminal=1
Visual=0
"@ | Set-Content -Encoding ASCII "$q\bt_$($j.name).ini"
  $t0=Get-Date
  Start-Process "$q\terminal64.exe" -ArgumentList "/portable /config:`"$q\bt_$($j.name).ini`"" -Wait
  $h="$q\bt_$($j.name).htm"
  if(Test-Path $h){ Move-Item $h "$R\bt_$($j.name).htm" -Force; $o=python D:\cuoi_tuan\bts\parse_deals.py "$R\bt_$($j.name).htm" "$R\$($j.name).csv" 2>&1 } else { $o='NO REPORT' }
  "$N $($j.name) $([int]((Get-Date)-$t0).TotalSeconds)s $o" | Add-Content D:\cuoi_tuan\bts\done.txt
  Get-ChildItem $q -Filter "bt_*.png" | Remove-Item -Force -EA SilentlyContinue
}
"$N FINISHED $(Get-Date -f HH:mm:ss)" | Add-Content D:\cuoi_tuan\bts\done.txt
