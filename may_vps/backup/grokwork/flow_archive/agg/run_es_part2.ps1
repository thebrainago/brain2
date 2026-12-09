Set-Location C:\GrokWork\flow_archive\agg
while (Get-Process -Id 8748 -ErrorAction SilentlyContinue) { Start-Sleep -Seconds 20 }
& "C:\Program Files\Python312\python.exe" agg_pull.py ES 2026-09-14 2026-10-26 *> C:\GrokWork\flow_archive\agg\es_part2.out
