for($pass=1;$pass -le 3;$pass++){
  while(Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | ? { $_.CommandLine -like '*bts\worker.ps1*' }){ Start-Sleep 10 }
  $jobs=Import-Csv D:\cuoi_tuan\bts\jobs.csv; $bad=@()
  foreach($j in $jobs){ $c="D:\cuoi_tuan\bts\res\$($j.name).csv"; if(-not (Test-Path $c) -or (Get-Content $c | Measure-Object).Count -lt 3){ $bad+=$j.name } }
  "pass $pass bad: $($bad -join ',')" | Add-Content D:\cuoi_tuan\bts\rerun.txt
  if($bad.Count -eq 0){ break }
  foreach($b in $bad){ Remove-Item "D:\cuoi_tuan\bts\res\$b.claim","D:\cuoi_tuan\bts\res\$b.csv" -EA SilentlyContinue }
  $n=[math]::Min(4,$bad.Count)
  1..$n | % { Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File D:\cuoi_tuan\bts\worker.ps1 -N $_" -WindowStyle Hidden; Start-Sleep 20 }
  Start-Sleep 15
}
"RERUN DONE $(Get-Date -f HH:mm:ss)" | Add-Content D:\cuoi_tuan\bts\rerun.txt
