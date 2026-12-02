# XAU-FxaAutoOpen 24/11/2026 (user duyet 09:59 "Bat tu mo lai Fxaurum khi rot").
# Mo lai FxaurumRithmicApi + bam "Open Platform" MOT LAN moi lan gateway rot. Khong bao gio in/ghi text cua so (co the chua key).
# Tham so: -DryRun (chi in quyet dinh, khong lam gi)  -SimulateDown (gia lap gateway rot, dung cung -DryRun)  -Once (1 vong)
param([switch]$DryRun, [switch]$SimulateDown, [switch]$Once, [int]$StartDelay = 120, [string]$GatewayLog = 'C:\Users\Administrator\AppData\Local\FxaurumRithmic\gateway.log', [string]$MarkerPath = '')
$ErrorActionPreference = 'Continue'
$EXE   = 'C:\Users\Administrator\Desktop\FxaurumRithmicApi_v1.13.5.exe'
$GLOG  = $GatewayLog
$DIR   = 'C:\GrokWork\fxa\autoopen'
$MARK  = if ($MarkerPath) { $MarkerPath } else { Join-Path $DIR 'attempt_marker.json' }
$LOG   = Join-Path $DIR 'autoopen.log'
$WDLOG = 'C:\GrokWork\logs\watchdog.log'
$STOP  = Join-Path $DIR 'STOP'
$DOWN_S = 180; $HEALTHY_CLEAR_S = 300; $INTERVAL = 60

function Log($m) { $l = '{0} {1}' -f (Get-Date -f 'yyyy-MM-dd HH:mm:ss'), $m; if ($DryRun) { Write-Output "[DRY] $l" } else { Add-Content -Path $LOG -Value $l -Encoding UTF8 } }
function WdLog($m) { if (-not $DryRun) { Add-Content -Path $WDLOG -Value ('{0} fxa_autoopen {1}' -f (Get-Date -f 'yyyy-MM-dd HH:mm:ss'), $m) -Encoding UTF8 } }
function ApiProc { Get-Process -Name 'FxaurumRithmicApi*' -EA 0 | Select-Object -First 1 }
function PlatProc { Get-Process -Name 'Fxaurum Platform' -EA 0 | Select-Object -First 1 }
function PortUp { [bool](Get-NetTCPConnection -LocalPort 9001 -State Listen -EA 0) }
function Healthy { if ($SimulateDown) { return $false }; return ([bool](ApiProc) -and (PortUp)) }

# Dong dang nhap cuoi trong gateway.log: chi tra ve ma (OK / AUTH_FAIL rp=x / NONE). Khong tra ve noi dung dong.
function LastLoginState {
  if (-not (Test-Path $GLOG)) { return 'NONE' }
  $m = Select-String -Path $GLOG -Pattern 'alert Login|Login Failed|LoginFailed|Auto-connect failed|rp=13' -EA 0 | Select-Object -Last 1
  if (-not $m) { return 'NONE' }
  $last = $m.Line
  if ($last -match 'rp=(\d+)' -and $Matches[1] -ne '0') { return "AUTH_FAIL rp=$($Matches[1])" }
  if ($last -match 'Login Failed|LoginFailed|Auto-connect failed') { return 'AUTH_FAIL' }
  return 'OK'
}
# Chi doc phan log moi ghi them sau khi bat dau thu (theo byte offset). Tra ve ma loi hoac $null.
function GlogLen { if (Test-Path $GLOG) { (Get-Item $GLOG).Length } else { 0 } }
function AnyAuthFailSince([long]$off) {
  if (-not (Test-Path $GLOG)) { return $null }
  $len = (Get-Item $GLOG).Length; if ($len -lt $off) { $off = 0 }
  $fs = [System.IO.File]::Open($GLOG, 'Open', 'Read', 'ReadWrite'); try { $fs.Seek($off, 'Begin') | Out-Null; $sr = New-Object System.IO.StreamReader($fs); $txt = $sr.ReadToEnd() } finally { $fs.Close() }
  foreach ($l in ($txt -split "`n")) {
    if ($l -match 'rp=(\d+)' -and $Matches[1] -ne '0' -and $l -match 'Login|login') { return "rp=$($Matches[1])" }
    if ($l -match 'Login Failed|Auto-connect failed') { return 'login_failed' }
  }
  return $null
}

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
function ApiWindow { $p = ApiProc; if (-not $p) { return $null }
  $root = [System.Windows.Automation.AutomationElement]::RootElement
  $c = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $p.Id)
  return $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $c) }
# Chi so sanh dung ten '1 / 1 connected' - khong doc/ghi text khac.
function IsConnected { $w = ApiWindow; if (-not $w) { return $false }
  $c = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, '1 / 1 connected')
  return [bool]$w.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c) }
function InvokeOpenPlatform { $w = ApiWindow; if (-not $w) { return $false }
  $c = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'Open Platform')
  $b = $w.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c); if (-not $b) { return $false }
  $b.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); return $true }
function SaveMark($h) { if (-not $DryRun) { ($h | ConvertTo-Json -Compress) | Set-Content $MARK -Encoding UTF8 } }
function RestartDeps {
  if ($DryRun) { Log 'would restart XAU-FxaFlowWatch, XAU-FxaHistSync, XAU-FxaLevels'; return }
  Start-ScheduledTask XAU-FxaFlowWatch  # XSD-9 27/11: bo HistSync (handoff brain2 cam syncTicks/syncHistory)
  Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -match 'fxa_levels.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
  Start-Sleep 2; Start-ScheduledTask XAU-FxaLevels; Log 'deps restarted: FlowWatch, FxaLevels'
}

function Attempt {
  $t0 = Get-Date; $off0 = GlogLen
  SaveMark @{ t = $t0.ToString('s'); status = 'launching' }
  Log 'ATTEMPT start (1 lan cho lan rot nay)'; WdLog 'gateway down >3m -> auto-open attempt'
  if (-not (ApiProc)) { if ($DryRun) { Log "would launch: explorer.exe $EXE" } else { Start-Process explorer.exe $EXE } } else { Log 'API app already running -> not relaunching' }
  if ($DryRun) { Log 'would wait <=120s for "1 / 1 connected", then Invoke "Open Platform" if Fxaurum Platform not running, then wait port 9001'; RestartDeps; return }
  $ok = $false
  for ($i = 0; $i -lt 24; $i++) {
    Start-Sleep 5
    $af = AnyAuthFailSince $off0
    if ($af) { SaveMark @{ t = $t0.ToString('s'); status = "auth_fail $af" }; Log "AUTH FAIL $af -> dung, khong thu lai"; WdLog "AUTH FAIL $af - stop, no retry (can user kiem tra tai khoan)"; return }
    if (IsConnected) { $ok = $true; break }
  }
  if (-not $ok) { SaveMark @{ t = $t0.ToString('s'); status = 'no_connected_120s' }; Log 'khong thay "1 / 1 connected" sau 120s -> dung'; WdLog 'auto-open: not connected after 120s - stop'; return }
  if (-not (PlatProc)) { $inv = InvokeOpenPlatform; Log "Open Platform invoked=$inv" } else { Log 'Fxaurum Platform already running' }
  for ($i = 0; $i -lt 24; $i++) { Start-Sleep 5; if (PortUp) { break } }
  if (PortUp) { SaveMark @{ t = $t0.ToString('s'); status = 'up' }; Log 'port 9001 UP'; WdLog 'auto-open OK, gateway up'; RestartDeps }
  else { SaveMark @{ t = $t0.ToString('s'); status = 'port_down_after_open' }; Log 'port 9001 van tat sau Open Platform -> dung'; WdLog 'auto-open: port 9001 still down - stop' }
}

$mtx = New-Object System.Threading.Mutex($false, 'Global\XAU_FxaAutoOpen'); if (-not $DryRun -and -not $mtx.WaitOne(0)) { exit 0 }
Log ("START pid={0} dry={1} simdown={2}" -f $PID, [bool]$DryRun, [bool]$SimulateDown)
if (-not $DryRun -and -not $Once) { Start-Sleep $StartDelay }
$downSince = $null; $healthySince = $null
while ($true) {
  if (Test-Path $STOP) { Log 'STOP file -> exit'; break }
  try {
    $h = Healthy; $now = Get-Date
    if ($h) {
      $downSince = $null; if (-not $healthySince) { $healthySince = $now }
      if ((Test-Path $MARK) -and ($now - $healthySince).TotalSeconds -ge $HEALTHY_CLEAR_S) { if ($DryRun) { Log 'would clear marker' } else { Remove-Item $MARK -Force; Log 'gateway healthy >=5m -> marker cleared' } }
      if ($DryRun) { Log 'healthy (API app + port 9001) -> no action' }
    } else {
      $healthySince = $null; if (-not $downSince) { $downSince = $now }
      if ($SimulateDown) { $downSince = $now.AddSeconds(-$DOWN_S - 1) }
      $dsec = ($now - $downSince).TotalSeconds
      $ls = LastLoginState
      if ($DryRun) { Log ("down {0:N0}s marker={1} last_login={2}" -f $dsec, (Test-Path $MARK), $ls) }
      if ($dsec -gt $DOWN_S) {
        if (Test-Path $MARK) { if ($DryRun) { Log 'marker present -> no action (da thu trong lan rot nay)' } }
        elseif ($ls -like 'AUTH_FAIL*') { Log "last login $ls -> khong tu mo (tranh khoa tai khoan)"; SaveMark @{ t = $now.ToString('s'); status = "skip_last_$ls" }; WdLog "auto-open skipped: last login $ls" }
        else { Attempt }
      }
    }
  } catch { Log ('ERR ' + $_.Exception.Message) }
  if ($Once -or $DryRun) { break }
  Start-Sleep $INTERVAL
}
