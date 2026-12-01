. C:\GrokWork\tmp_uia_lib.ps1
$dlg=Get-OpenAcct
if(-not $dlg){ 'NO DIALOG'; exit 1 }
'--- before ---'
Dump-Dlg $dlg
$list=Get-ById $dlg '10729'
if($list){
  $lh=[IntPtr]$list.Current.NativeWindowHandle
  Dump-List $lh
  [LV]::SelectItem($lh, 0)
  'selected 0'
}
$next=Get-ById $dlg '12324'
if($next){
  $nh=[IntPtr]$next.Current.NativeWindowHandle
  "click Next hwnd=$nh en=$($next.Current.IsEnabled)"
  [void][LV]::SendMessage($nh, [LV]::BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
  Start-Sleep -Seconds 3
}
$dlg=Get-OpenAcct
if(-not $dlg){ 'DIALOG GONE'; exit 0 }
'--- after Next ---'
Dump-Dlg $dlg
$list=Get-ById $dlg '10729'
if($list){ Dump-List $lh2([IntPtr]$list.Current.NativeWindowHandle) }
# typo fix below actually:
if($list){ Dump-List ([IntPtr]$list.Current.NativeWindowHandle) }
