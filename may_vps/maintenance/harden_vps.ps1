# harden_vps.ps1 — tat dich vu thua, High performance, chan Windows Update tu reboot.
# An toan de chay lai. Khong reboot, khong dong Fxaurum/Rithmic/Edge/Grok Bot/MT5, khong in secret.
$ErrorActionPreference = 'Continue'
function Log($m) { Write-Output ('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m) }

Log '--- Disable unused services ---'
$toDisable = @('SysMain','Spooler','DiagTrack','RemoteRegistry','PcaSvc','DPS','WMPNetworkSvc','MapsBroker','XblAuthManager','XblGameSave','XboxGipSvc','XboxNetApiSvc','Fax','WbioSrvc','dmwappushservice')
foreach ($n in $toDisable) {
  $s = Get-Service -Name $n -ErrorAction SilentlyContinue
  if (-not $s) { Log ("SVC skip missing {0}" -f $n); continue }
  if ($s.Status -eq 'Running') {
    try { Stop-Service -Name $s.Name -Force -ErrorAction Stop; Log ("SVC stopped {0}" -f $s.Name) }
    catch { Log ("SVC stop fail {0}: {1}" -f $s.Name, $_.Exception.Message) }
  }
  try {
    Set-Service -Name $s.Name -StartupType Disabled -ErrorAction Stop
    $s2 = Get-Service -Name $s.Name
    Log ("SVC {0} Status={1} Start={2}" -f $s2.Name, $s2.Status, $s2.StartType)
  } catch { Log ("SVC disable fail {0}: {1}" -f $s.Name, $_.Exception.Message) }
}
foreach ($n in @('edgeupdate','edgeupdatem','bits')) {
  $s = Get-Service -Name $n -ErrorAction SilentlyContinue
  if ($s) {
    try {
      if ($s.Status -eq 'Running' -and $n -ne 'bits') { Stop-Service -Name $s.Name -Force -ErrorAction SilentlyContinue }
      Set-Service -Name $s.Name -StartupType Manual -ErrorAction Stop
      Log ("SVC {0} set Manual" -f $s.Name)
    } catch { Log ("SVC {0} manual fail: {1}" -f $s.Name, $_.Exception.Message) }
  }
}

Log '--- Startup ---'
$run = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run'
try {
  if ((Get-ItemProperty $run -ErrorAction SilentlyContinue).AzureArcSetup) {
    Remove-ItemProperty -Path $run -Name 'AzureArcSetup' -Force
    Log 'Removed HKLM Run AzureArcSetup'
  }
} catch { Log ("AzureArcSetup: {0}" -f $_.Exception.Message) }
$cu = 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run'
try {
  $props = Get-ItemProperty $cu -ErrorAction SilentlyContinue
  $names = @($props.PSObject.Properties | Where-Object { $_.Name -like 'CocCocUpdater*' } | ForEach-Object { $_.Name })
  foreach ($name in $names) {
    Remove-ItemProperty -Path $cu -Name $name -Force
    Log ("Removed HKCU Run {0}" -f $name)
  }
} catch { Log ("CocCoc Run: {0}" -f $_.Exception.Message) }
Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -like '*CocCoc*' } | ForEach-Object {
  try { Disable-ScheduledTask -InputObject $_ | Out-Null; Log ("Disabled task {0}{1}" -f $_.TaskPath, $_.TaskName) }
  catch { Log ("Disable CocCoc task fail: {0}" -f $_.Exception.Message) }
}

Log '--- Edge StartupBoost policy (khong xoa profile/cookie) ---'
$edgePol = 'HKLM:\SOFTWARE\Policies\Microsoft\Edge'
if (-not (Test-Path $edgePol)) { New-Item -Path $edgePol -Force | Out-Null }
Set-ItemProperty -Path $edgePol -Name 'StartupBoostEnabled' -Type DWord -Value 0 -Force
Log 'StartupBoostEnabled=0'

Log '--- Power plan High performance ---'
$hp = '8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c'
powercfg /setactive $hp | Out-Null
powercfg /change standby-timeout-ac 0
powercfg /change standby-timeout-dc 0
powercfg /change hibernate-timeout-ac 0
powercfg /change hibernate-timeout-dc 0
powercfg /change monitor-timeout-ac 0
Log ((powercfg /getactivescheme) | Out-String).Trim()

Log '--- Windows Update: no auto-reboot, active hours 00-23, defer quality 7 ngay ---'
$au = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'
$wu = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate'
$ux = 'HKLM:\SOFTWARE\Microsoft\WindowsUpdate\UX\Settings'
if (-not (Test-Path $au)) { New-Item -Path $au -Force | Out-Null }
if (-not (Test-Path $wu)) { New-Item -Path $wu -Force | Out-Null }
if (-not (Test-Path $ux)) { New-Item -Path $ux -Force | Out-Null }
Set-ItemProperty -Path $au -Name 'NoAutoRebootWithLoggedOnUsers' -Type DWord -Value 1 -Force
Set-ItemProperty -Path $au -Name 'AUOptions' -Type DWord -Value 3 -Force
Set-ItemProperty -Path $au -Name 'AlwaysAutoRebootAtScheduledTime' -Type DWord -Value 0 -Force
Set-ItemProperty -Path $wu -Name 'DeferQualityUpdates' -Type DWord -Value 1 -Force
Set-ItemProperty -Path $wu -Name 'DeferQualityUpdatesPeriodInDays' -Type DWord -Value 7 -Force
Set-ItemProperty -Path $ux -Name 'IsActiveHoursEnabled' -Type DWord -Value 1 -Force
Set-ItemProperty -Path $ux -Name 'ActiveHoursStart' -Type DWord -Value 0 -Force
Set-ItemProperty -Path $ux -Name 'ActiveHoursEnd' -Type DWord -Value 23 -Force
Log 'NoAutoRebootWithLoggedOnUsers=1 AUOptions=3 ActiveHours=00-23 DeferQuality=7d'

$auto = (Get-CimInstance Win32_ComputerSystem).AutomaticManagedPagefile
Log ("Pagefile AutomaticManaged={0} (khong doi; doi can reboot)" -f $auto)
Log 'DONE'
