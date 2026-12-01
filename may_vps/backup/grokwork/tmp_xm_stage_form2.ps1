. C:\GrokWork\tmp_uia_lib2.ps1
$dlg=Get-AcctEl
"start '$($dlg.Current.Name)'"
$edit=Get-Aid $dlg '10814'
$find=Get-Aid $dlg '10815'
$list=Get-Aid $dlg '10729'
if(-not $edit){ 'no search box - maybe already past list'; $dlg.Current.Name; exit 0 }
[void][MX]::SendMessage([IntPtr]$edit.Current.NativeWindowHandle, [MX]::WM_SETTEXT, [IntPtr]::Zero, 'XM')
[void][MX]::PostMessage([IntPtr]$find.Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
Start-Sleep -Seconds 3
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
$dlg=Get-AcctEl
"PAGE '$($dlg.Current.Name)'"
$demo=Get-Aid $dlg '10468'
if(-not $demo){ 'no demo radio'; exit 1 }
[void][MX]::EnableWindow([IntPtr]$demo.Current.NativeWindowHandle, $true)
[void][MX]::SendTO([IntPtr]$demo.Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero, 3000)
Start-Sleep -Milliseconds 700
Save-El $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm2_demo.png'
Add-Type -AssemblyName System.Drawing | Out-Null
$bmp=[System.Drawing.Bitmap]::FromFile('C:\Users\Administrator\AppData\Local\Temp\xm2_demo.png')
"scan145: $(for($x=40;$x -le 80;$x+=4){ $p=$bmp.GetPixel($x,145); '{0}:{1:X2}{2:X2}{3:X2}' -f $x,$p.R,$p.G,$p.B })"
"scan250: $(for($x=40;$x -le 80;$x+=4){ $p=$bmp.GetPixel($x,250); '{0}:{1:X2}{2:X2}{3:X2}' -f $x,$p.R,$p.G,$p.B })"
function Blue($bmp,$x,$y){ $p=$bmp.GetPixel($x,$y); return ($p.B -gt 140 -and $p.R -lt 90) }
$demoOn=$false; $realOn=$false
for($x=45;$x -le 75;$x++){ if(Blue $bmp $x 145){ $demoOn=$true }; if(Blue $bmp $x 250){ $realOn=$true } }
$bmp.Dispose()
"demoOn=$demoOn realOn=$realOn"
if($realOn -or -not $demoOn){ 'ABORT demo not uniquely selected'; exit 2 }
[void][MX]::PostMessage([IntPtr](Get-Aid $dlg '12324').Current.NativeWindowHandle, [MX]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
for($i=0;$i -lt 15;$i++){
  Start-Sleep -Seconds 1
  $dlg=Get-AcctEl
  $fn=Get-Aid $dlg '10022'
  "form+$i first=$([bool]$fn) '$($dlg.Current.Name)'"
  if($fn){ break }
}
$dlg=Get-AcctEl
$fn=Get-Aid $dlg '10022'
$dep=Get-Aid $dlg '10036'
$msg=Get-Aid $dlg '10738'
"FINAL hasFirst=$([bool]$fn) hasDeposit=$([bool]$dep) warn='$($msg.Current.Name)'"
Save-El $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm2_form.png'
Get-Process terminal64 | ForEach-Object { "term $($_.Id) $($_.Path) '$($_.MainWindowTitle)'" }
