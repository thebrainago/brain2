. C:\GrokWork\tmp_uia_lib2.ps1
$xm=Get-XmMain
"XM pid=$($xm.pid) hwnd=$($xm.hwnd)"
# if dialog already open, don't reopen
$dlg=Get-AcctEl
if(-not $dlg){
  [void][MX]::PostMessage($xm.hwnd, [MX]::WM_COMMAND, [IntPtr]32919, [IntPtr]::Zero)
  for($i=0;$i -lt 15;$i++){ Start-Sleep -Seconds 1; $dlg=Get-AcctEl; if($dlg){ break } }
}
if(-not $dlg){ 'FAIL no dialog'; exit 1 }
"opened '$($dlg.Current.Name)' hwnd=$($dlg.Current.NativeWindowHandle)"

# Search XM
$edit=Get-Aid $dlg '10814'
$find=Get-Aid $dlg '10815'
$list=Get-Aid $dlg '10729'
if($edit -and $list){
  [void][MX]::SendMessage([IntPtr]$edit.Current.NativeWindowHandle, [MX]::WM_SETTEXT, [IntPtr]::Zero, 'XM')
  [void][MX]::PostMessage([IntPtr]$find.Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
  Start-Sleep -Seconds 3
  # click item 4 XM.com : y = 36*4+18 = 162
  $lh=[IntPtr]$list.Current.NativeWindowHandle
  $lp=[MX]::MakeL(80, 162)
  [void][MX]::PostMessage($lh, 0x0201, [IntPtr]1, $lp)
  [void][MX]::PostMessage($lh, 0x0202, [IntPtr]0, $lp)
  Start-Sleep -Milliseconds 400
  Save-El $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm2_sel.png'
  [void][MX]::PostMessage([IntPtr](Get-Aid $dlg '12324').Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
  for($i=0;$i -lt 15;$i++){
    Start-Sleep -Seconds 1
    $dlg=Get-AcctEl
    "t+$i '$($dlg.Current.Name)'"
    if($dlg.Current.Name -like '*XM.com*'){ break }
  }
}

$dlg=Get-AcctEl
"PAGE '$($dlg.Current.Name)'"
# select demo
$demo=Get-Aid $dlg '10468'
if($demo){
  [void][MX]::EnableWindow([IntPtr]$demo.Current.NativeWindowHandle, $true)
  [void][MX]::SendTO([IntPtr]$demo.Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero, 3000)
  Start-Sleep -Milliseconds 700
  Save-El $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm2_demo.png'
  Add-Type -AssemblyName System.Drawing | Out-Null
  $bmp=[System.Drawing.Bitmap]::FromFile('C:\Users\Administrator\AppData\Local\Temp\xm2_demo.png')
  $pd=$bmp.GetPixel(60,145); $pr=$bmp.GetPixel(60,250)
  $bmp.Dispose()
  "pixels demo=$($pd.R),$($pd.G),$($pd.B) real=$($pr.R),$($pr.G),$($pr.B)"
  $demoOn=($pd.B -gt 140 -and $pd.R -lt 90)
  $realOn=($pr.B -gt 140 -and $pr.R -lt 90)
  # also try nearby pixels
  if(-not $demoOn){
    $bmp=[System.Drawing.Bitmap]::FromFile('C:\Users\Administrator\AppData\Local\Temp\xm2_demo.png')
    "scan row145: $(for($x=40;$x -le 80;$x+=4){ $p=$bmp.GetPixel($x,145); '{0}:{1:X2}{2:X2}{3:X2}' -f $x,$p.R,$p.G,$p.B })"
    "scan row250: $(for($x=40;$x -le 80;$x+=4){ $p=$bmp.GetPixel($x,250); '{0}:{1:X2}{2:X2}{3:X2}' -f $x,$p.R,$p.G,$p.B })"
    $bmp.Dispose()
  }
  if($realOn -and -not $demoOn){ 'ABORT real still selected'; exit 2 }
  if(-not $demoOn){ 'WARN pixel demo not clearly blue, but real not blue either; proceed only if we enabled demo click' }
  [void][MX]::PostMessage([IntPtr](Get-Aid $dlg '12324').Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
  for($i=0;$i -lt 15;$i++){
    Start-Sleep -Seconds 1
    $dlg=Get-AcctEl
    $fn=Get-Aid $dlg '10022'
    "form+$i first=$([bool]$fn) '$($dlg.Current.Name)'"
    if($fn){ break }
  }
}
$dlg=Get-AcctEl
"FINAL '$($dlg.Current.Name)'"
$fn=Get-Aid $dlg '10022'
$dep=Get-Aid $dlg '10036'
$msg=Get-Aid $dlg '10738'
"hasFirst=$([bool]$fn) hasDeposit=$([bool]$dep) warn='$($msg.Current.Name)'"
Save-El $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm2_form.png'
Get-Process terminal64 | ForEach-Object { "term $($_.Id) $($_.Path) '$($_.MainWindowTitle)'" }
