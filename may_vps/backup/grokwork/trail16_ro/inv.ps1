$ErrorActionPreference='SilentlyContinue'
foreach($f in 'C:\GrokWork\feeds\ESZ6.CME.scid','C:\GrokWork\feeds\ESH7.CME.scid','C:\GrokWork\feeds\GCG7.COMEX.scid'){
  $fs=[IO.File]::Open($f,'Open','Read','ReadWrite'); $b=New-Object byte[] 96; [void]$fs.Read($b,0,96); $hs=[BitConverter]::ToInt32($b,4); $rs=[BitConverter]::ToInt32($b,8)
  $n=[int](($fs.Length-$hs)/$rs); $r=New-Object byte[] $rs
  $fs.Position=$hs; [void]$fs.Read($r,0,$rs); $t0=[BitConverter]::ToInt64($r,0)
  $fs.Position=$hs+($n-1)*$rs; [void]$fs.Read($r,0,$rs); $t1=[BitConverter]::ToInt64($r,0); $fs.Close()
  $ep=[datetime]'1899-12-30'
  "{0}: {1:N1} MB, {2} records, {3} .. {4} (SCDateTime, not converted TZ)" -f (Split-Path $f -Leaf), ((Get-Item $f).Length/1MB), $n, $ep.AddMicroseconds($t0), $ep.AddMicroseconds($t1)
}
foreach($p in 'C:\GrokWork\data\fxa_raw','C:\GrokWork\data\flow_archive','C:\GrokWork\mbo_vps','C:\GrokWork\data\fxa_flow','C:\GrokWork\data\fxa_levels_hist'){ if(Test-Path $p){ $s=(Get-ChildItem $p -Recurse -File | Measure-Object Length -Sum); $fs=Get-ChildItem $p -Recurse -File | Sort LastWriteTime; "{0}: {1} files, {2:N1} MB, {3} .. {4}" -f $p,$s.Count,($s.Sum/1MB),$fs[0].LastWriteTime,$fs[-1].LastWriteTime; Get-ChildItem $p | Select -First 8 Name,Length | Format-Table -AutoSize | Out-String } }
Get-ChildItem 'C:\Program Files\MetaTrader 5\Bases' -Directory | Select Name | Out-String
Get-ChildItem 'C:\Program Files\MetaTrader 5\Bases\*\ticks\*' -Directory | % { $s=(Get-ChildItem $_.FullName -File | Measure -Sum Length); "{0}: {1} files {2:N1} MB; {3}" -f $_.FullName, $s.Count, ($s.Sum/1MB), ((Get-ChildItem $_.FullName -File | Sort Name | % Name) -join ',') } 
Get-ChildItem 'C:\Program Files\MetaTrader 5\Bases\*\history\*' -Directory | % { $s=(Get-ChildItem $_.FullName -File | Measure -Sum Length); "{0}: {1} files {2:N1} MB" -f $_.FullName, $s.Count, ($s.Sum/1MB) }
