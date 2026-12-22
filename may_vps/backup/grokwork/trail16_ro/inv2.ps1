foreach($f in 'C:\GrokWork\feeds\ESZ6.CME.scid','C:\GrokWork\feeds\ESH7.CME.scid','C:\GrokWork\feeds\GCG7.COMEX.scid'){
 try {
  $fs=[IO.File]::Open($f,'Open','Read','ReadWrite'); $b=New-Object byte[] 96; [void]$fs.Read($b,0,96); $hs=[BitConverter]::ToInt32($b,4); $rs=[BitConverter]::ToInt32($b,8)
  $n=[int](($fs.Length-$hs)/$rs); $r=New-Object byte[] $rs
  $fs.Position=$hs; [void]$fs.Read($r,0,$rs); $t0=[BitConverter]::ToInt64($r,0)
  $fs.Position=$hs+($n-1)*$rs; [void]$fs.Read($r,0,$rs); $t1=[BitConverter]::ToInt64($r,0); $fs.Close()
  $ep=[datetime]'1899-12-30'
  "{0}: {1:N1} MB, {2} records, {3} .. {4} (SCDateTime raw)" -f (Split-Path $f -Leaf), ((Get-Item $f).Length/1MB), $n, $ep.AddMicroseconds($t0), $ep.AddMicroseconds($t1)
 } catch { "ERR $f $_" }
}
Get-ChildItem "$env:APPDATA\MetaQuotes\Terminal" -Directory | % { $base=Join-Path $_.FullName 'bases'; Get-ChildItem $base -Directory | % { $srv=$_.Name
  foreach($sub in 'ticks','history'){ $d=Join-Path $_.FullName $sub; Get-ChildItem $d -Directory | ? { $_.Name -match 'XAU|US500|SPX|GOLD' } | % { $files=Get-ChildItem $_.FullName -File | Sort Name; $s=($files | Measure -Sum Length).Sum; "{0} | {1} | {2}: {3} files {4:N1} MB; {5} .. {6}" -f $srv,$sub,$_.Name,$files.Count,($s/1MB),$files[0].Name,$files[-1].Name } } } }
