# Khoi dong lai CHI terminal DEMO (C:\Program Files\MetaTrader 5) voi config: bat Algo Trading, MaxBars 20000, chay HE2911_Launcher.
# Khong dung toi terminal 'MetaTrader 5 EXNESS' (real) hay XM.
$exe = "C:\Program Files\MetaTrader 5\terminal64.exe"
$p = Get-Process terminal64 -ErrorAction SilentlyContinue | ? { $_.Path -eq $exe }
if ($p) {
  if ($p.MainWindowTitle -notmatch '__REDACTED_ACCOUNT__') { "Terminal demo khong mang tai khoan __REDACTED_ACCOUNT__ -> dung"; exit 1 }
  $p.CloseMainWindow() | Out-Null; if (-not $p.WaitForExit(60000)) { "Terminal demo khong tat trong 60s -> dung"; exit 1 }
}
$ini = "C:\GrokWork\he_2911\state\demo_start.ini"
@"
[Charts]
MaxBars=20000
[Experts]
AllowLiveTrading=1
AllowDllImport=0
Enabled=1
Account=0
Profile=0
[StartUp]
Script=he2911\HE2911_Launcher
Symbol=XAUUSDm
Period=M1
"@ | Set-Content -Encoding ASCII $ini
Start-Process $exe -ArgumentList "/config:`"$ini`"" -WorkingDirectory (Split-Path $exe)
"da khoi dong lai terminal demo voi $ini"
