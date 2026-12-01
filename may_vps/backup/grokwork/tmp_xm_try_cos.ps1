. C:\GrokWork\tmp_uia_lib.ps1
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Clicker5 {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdcBlt, uint nFlags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool EnableWindow(IntPtr hWnd, bool en);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint fu, uint timeout, out IntPtr result);
  public struct RECT { public int L,T,R,B; }
  public static IntPtr MakeL(int x, int y){ return (IntPtr)((y<<16) | (x & 0xFFFF)); }
  public static bool SendTO(IntPtr h, uint m, IntPtr w, IntPtr l, uint ms){
    IntPtr r; return SendMessageTimeout(h,m,w,l, 0x0002, ms, out r) != IntPtr.Zero;
  }
}
"@
function PostClick($el){
  [void][Clicker5]::PostMessage([IntPtr]$el.Current.NativeWindowHandle, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero)
}
function WaitTitleNot($old, $sec){
  for($i=0;$i -lt $sec;$i++){
    Start-Sleep -Seconds 1
    $d=Get-OpenAcct
    if($d -and $d.Current.Name -ne $old){ return $d }
  }
  return (Get-OpenAcct)
}
function BackToList {
  for($k=0;$k -lt 4;$k++){
    $d=Get-OpenAcct
    if($d.Current.Name -eq 'Open an Account' -and (Get-ById $d '10729')){ return $d }
    $b=Get-ById $d '12323'
    if($b -and $b.Current.IsEnabled){ PostClick $b; Start-Sleep -Seconds 2 } else { break }
  }
  return (Get-OpenAcct)
}
function TryCompany($index, $label){
  "==== TRY $index $label ===="
  $dlg=BackToList
  "list title='$($dlg.Current.Name)'"
  $list=Get-ById $dlg '10729'
  $edit=Get-ById $dlg '10814'
  $find=Get-ById $dlg '10815'
  [void][LV]::SendMessage([IntPtr]$edit.Current.NativeWindowHandle, [LV]::WM_SETTEXT, [IntPtr]::Zero, 'XM')
  PostClick $find
  Start-Sleep -Seconds 3
  $lh=[IntPtr]$list.Current.NativeWindowHandle
  "count=$([LV]::ItemCount($lh))"
  $lp=[Clicker5]::MakeL(80, 36*$index + 18)
  [void][Clicker5]::PostMessage($lh, 0x0201, [IntPtr]1, $lp)
  [void][Clicker5]::PostMessage($lh, 0x0202, [IntPtr]0, $lp)
  Start-Sleep -Milliseconds 400
  $old=$dlg.Current.Name
  PostClick (Get-ById $dlg '12324')
  $dlg=WaitTitleNot $old 15
  "company page '$($dlg.Current.Name)'"
  $demoEl=Get-ById $dlg '10468'
  if(-not $demoEl){ "no demo radio"; return $false }
  [void][Clicker5]::EnableWindow([IntPtr]$demoEl.Current.NativeWindowHandle, $true)
  [void][Clicker5]::SendTO([IntPtr]$demoEl.Current.NativeWindowHandle, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero, 3000)
  Start-Sleep -Milliseconds 600
  PostClick (Get-ById $dlg '12324')
  Start-Sleep -Seconds 3
  $dlg=Get-OpenAcct
  $msg=''
  $nextEn=$false
  foreach($el in $dlg.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)){
    $nm=$el.Current.Name
    if($nm -match 'no demo servers|demo servers|First name|Deposit|Leverage|Micro'){ "  FIELD: $nm" }
    if($el.Current.AutomationId -eq '12324'){ $nextEn=$el.Current.IsEnabled }
  }
  "Next enabled=$nextEn title='$($dlg.Current.Name)'"
  return $nextEn
}

$ok4 = TryCompany 4 'XM.com'
"result XM.com next=$ok4"
if(-not $ok4){
  $ok1 = TryCompany 1 'Trading Point MENA'
  "result MENA next=$ok1"
}
