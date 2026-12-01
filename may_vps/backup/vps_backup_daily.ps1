# vps_backup_daily.ps1 — task VPS-Backup 03:00. Chi lam moi ban public local + status.
# Khong day git, khong day Drive, khong in secret, khong zip ban day du.
$ErrorActionPreference = 'Continue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$export = Join-Path $here 'export_public.ps1'
if (-not (Test-Path $export)) { $export = 'C:\GrokWork\vps_backup\export_public.ps1' }
& $export -Dest 'C:\GrokWork\vps_backup\public_staging' -StatusFile 'C:\GrokWork\vps_backup\status\last_backup.json' -MinFreeMB 300
exit $LASTEXITCODE
