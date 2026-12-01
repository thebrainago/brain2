# cleanup_wu_cache.ps1 — xoa cache tai Windows Update (SoftwareDistribution\Download).
# Tam dung wuauserv/UsoSvc, rd thu muc, tao lai rong, start lai dich vu. Khong reboot.
$ErrorActionPreference = 'Continue'
function Log($m) { Write-Output ('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m) }
function DiskFreeGB() {
  $d = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"
  return [math]::Round($d.FreeSpace/1GB, 2)
}
Log ("START free_GB={0}" -f (DiskFreeGB))
$dl = 'C:\Windows\SoftwareDistribution\Download'
foreach ($s in @('wuauserv','bits','UsoSvc','DoSvc','WaaSMedicSvc')) {
  $svc = Get-Service -Name $s -ErrorAction SilentlyContinue
  if ($svc -and $svc.Status -ne 'Stopped') {
    Log ("Stopping {0}" -f $s)
    Stop-Service -Name $s -Force -ErrorAction SilentlyContinue
    try { $svc.WaitForStatus('Stopped', [TimeSpan]::FromSeconds(30)) } catch {}
  }
}
Start-Sleep -Seconds 2
if (Test-Path $dl) {
  cmd /c "rd /s /q C:\Windows\SoftwareDistribution\Download"
}
if (-not (Test-Path $dl)) {
  New-Item -ItemType Directory -Path $dl -Force | Out-Null
  Log 'Recreated empty Download folder'
} else {
  $left = @(cmd /c "dir /a /s /b C:\Windows\SoftwareDistribution\Download 2>nul")
  Log ("Leftover entries={0}" -f $left.Count)
}
try { Start-Service wuauserv; Log 'started wuauserv' } catch { Log ("wuauserv: {0}" -f $_.Exception.Message) }
try { Start-Service UsoSvc -ErrorAction SilentlyContinue } catch {}
Set-Service bits -StartupType Manual -ErrorAction SilentlyContinue
Log ("DONE free_GB={0}" -f (DiskFreeGB))
