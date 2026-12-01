. C:\GrokWork\tmp_uia_lib.ps1
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Clicker4 {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdcBlt, uint nFlags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool EnableWindow(IntPtr hWnd, bool en);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint fu, uint timeout, out IntPtr result);
  public struct RECT { public int L,T,R,B; }
  public const uint SMTO_ABORTIFHUNG=0x0002;
  public static bool SendTO(IntPtr h, uint m, IntPtr w, IntPtr l, uint ms){
    IntPtr r; return SendMessageTimeout(h,m,w,l, SMTO_ABORTIFHUNG, ms, out r) != IntPtr.Zero;
  }
}
"@

function Capture($dlg, $path) {
  $h=[IntPtr]$dlg.Current.NativeWindowHandle
  $r=New-Object Clicker4+RECT
  [void][Clicker4]::GetWindowRect($h, [ref]$r)
  $w=$r.R-$r.L; $ht=$r.B-$r.T
  $bmp=New-Object System.Drawing.Bitmap $w,$ht
  $g=[System.Drawing.Graphics]::FromImage($bmp)
  $hdc=$g.GetHdc(); [void][Clicker4]::PrintWindow($h, $hdc, 2); $g.ReleaseHdc($hdc)
  $g.Dispose()
  if($path){ $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png) }
  return $bmp
}
function IsBlue($bmp,$x,$y){ $p=$bmp.GetPixel($x,$y); return ($p.B -gt 150 -and $p.R -lt 80) }
function Pix($bmp,$x,$y){ $p=$bmp.GetPixel($x,$y); "{0},{1}={2:X2}{3:X2}{4:X2}" -f $x,$y,$p.R,$p.G,$p.B }

$dlg=Get-OpenAcct
"TITLE='$($dlg.Current.Name)'"
$demoEl=Get-ById $dlg '10468'
$realEl=Get-ById $dlg '10471'
"demo hwnd=$($demoEl.Current.NativeWindowHandle) en=$($demoEl.Current.IsEnabled)"
"real hwnd=$($realEl.Current.NativeWindowHandle) en=$($realEl.Current.IsEnabled)"
$bmp=Capture $dlg $null
"BEFORE d145=$(Pix $bmp 60 145) r250=$(Pix $bmp 60 250)"
$demoOn=(IsBlue $bmp 60 145) -or (IsBlue $bmp 60 141)
$realOn=(IsBlue $bmp 60 246) -or (IsBlue $bmp 60 250)
$bmp.Dispose()
"demoOn=$demoOn realOn=$realOn"
if(-not $demoOn){
  $dh=[IntPtr]$demoEl.Current.NativeWindowHandle
  [void][Clicker4]::EnableWindow($dh, $true)
  $ok=[Clicker4]::SendTO($dh, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero, 3000)
  "Enable+BM_CLICK demo sendTO=$ok"
  Start-Sleep -Milliseconds 700
  $bmp=Capture $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm_co2_demo.png'
  "AFTER d145=$(Pix $bmp 60 145) r250=$(Pix $bmp 60 250)"
  $demoOn=(IsBlue $bmp 60 145) -or (IsBlue $bmp 60 141)
  $realOn=(IsBlue $bmp 60 246) -or (IsBlue $bmp 60 250)
  $bmp.Dispose()
}
"demoOn=$demoOn realOn=$realOn"
if(-not $demoOn -or $realOn){ 'ABORT not demo-only'; exit 2 }

$next=Get-ById $dlg '12324'
[void][Clicker4]::PostMessage([IntPtr]$next.Current.NativeWindowHandle, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero)
for($i=0;$i -lt 20;$i++){
  Start-Sleep -Seconds 1
  $dlg=Get-OpenAcct
  $hasFirst = [bool](Get-ById $dlg '10022')
  "t+$i firstName=$hasFirst title='$($dlg.Current.Name)'"
  if($hasFirst){ break }
}
$dlg=Get-OpenAcct
foreach($el in $dlg.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)){
  $nm=$el.Current.Name
  if($nm -and $nm -notmatch '^\+' -and $nm.Length -lt 200){
    if($nm -match 'server|available|First|Second|Email|Deposit|Leverage|Type|Micro|Hedge|Next|agree|Birth|Phone|Account|Currency|Balance'){
      "  id=$($el.Current.AutomationId) en=$($el.Current.IsEnabled) [$($el.Current.ClassName)] $nm"
    }
  }
}
# also Next button enabled?
$next=Get-ById $dlg '12324'
"Next enabled=$($next.Current.IsEnabled)"
$bmp=Capture $dlg 'C:\Users\Administrator\AppData\Local\Temp\xm_co2_form.png'
$bmp.Dispose()
'form shot saved'
