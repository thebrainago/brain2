param([string]$Src,[string]$Name,[string]$Sym,[string]$From="",[string]$To="")
$dst='D:\cuoi_tuan\mt5_ex'; $w="$dst\xr"
$t=Get-Content $Src
$t=$t -replace '^Symbol=.*',"Symbol=$Sym" -replace '^Report=.*',"Report=X_$Name"
if($From){ $t=$t -replace '^FromDate=.*',"FromDate=$From" }
if($To){ $t=$t -replace '^ToDate=.*',"ToDate=$To" }
$t | Set-Content -Encoding ASCII "$dst\X_$Name.ini"
Start-Process "$dst\terminal64.exe" -ArgumentList "/portable /config:`"$dst\X_$Name.ini`"" -Wait
$h=Get-Content "$dst\X_$Name.htm" -Raw -Encoding Unicode; $x=($h -replace '<[^>]+>',' ' -replace '&nbsp;',' ' -replace '\s+',' ')
function g($k,$n){ $i=$x.IndexOf($k); if($i -lt 0){return ''}; $x.Substring($i+$k.Length,[math]::Min($n,$x.Length-$i-$k.Length)).Trim() }
$q = if($x -match 'Quality: ([\d]+%[^B]*)'){$Matches[1]}else{'?'}
"$Name | $Sym | net $(g 'Total Net Profit:' 12) | PF $(g 'Profit Factor:' 6) | trades $(g 'Total Trades:' 6) | EqDD $(g 'Equity Drawdown Maximal:' 22) | q $q" | Add-Content "$w\summary.txt"
