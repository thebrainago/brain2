. C:\GrokWork\tmp_uia_lib.ps1
Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class FormFill {
  public const uint WM_SETTEXT=0x000C, WM_GETTEXT=0x000D, WM_GETTEXTLENGTH=0x000E, WM_COMMAND=0x0111;
  public const uint CB_GETCOUNT=0x0146, CB_GETLBTEXT=0x0148, CB_GETLBTEXTLEN=0x0149, CB_SETCURSEL=0x014E, CB_GETCURSEL=0x0147, CB_SHOWDROPDOWN=0x014F;
  public const uint BM_CLICK=0x00F5, BM_GETCHECK=0x00F0, BM_SETCHECK=0x00F1;
  public const uint DTM_SETSYSTEMTIME=0x1002;
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, string l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, StringBuilder l);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnableWindow(IntPtr h, bool en);
  [DllImport("user32.dll")] public static extern IntPtr GetParent(IntPtr h);
  [StructLayout(LayoutKind.Sequential)]
  public struct SYSTEMTIME { public ushort Y,M,Dow,D,H,Min,S,Ms; }
  public static IntPtr MakeW(int lo, int hi){ return (IntPtr)((hi<<16)|(lo&0xFFFF)); }
  public static void SetText(IntPtr h, string s){ SendMessage(h, WM_SETTEXT, IntPtr.Zero, s); }
  public static string GetText(IntPtr h){
    int n=SendMessage(h, WM_GETTEXTLENGTH, IntPtr.Zero, IntPtr.Zero).ToInt32();
    var sb=new StringBuilder(n+8);
    SendMessage(h, WM_GETTEXT, (IntPtr)sb.Capacity, sb);
    return sb.ToString();
  }
  public static void SelectCombo(IntPtr combo, int id, int index){
    SendMessage(combo, CB_SETCURSEL, (IntPtr)index, IntPtr.Zero);
    IntPtr parent=GetParent(combo);
    SendMessage(parent, WM_COMMAND, MakeW(id, 1), combo);
  }
  public static int Cur(IntPtr h){ return SendMessage(h, CB_GETCURSEL, IntPtr.Zero, IntPtr.Zero).ToInt32(); }
  public static string[] Items(IntPtr h){
    int n=SendMessage(h, CB_GETCOUNT, IntPtr.Zero, IntPtr.Zero).ToInt32();
    string[] a=new string[Math.Max(n,0)];
    for(int i=0;i<n;i++){
      int len=SendMessage(h, CB_GETLBTEXTLEN, (IntPtr)i, IntPtr.Zero).ToInt32();
      var sb=new StringBuilder(Math.Max(len,4)+4);
      SendMessage(h, CB_GETLBTEXT, (IntPtr)i, sb);
      a[i]=sb.ToString();
    }
    return a;
  }
  public static int SetDate(IntPtr h, int y, int mo, int d){
    SYSTEMTIME st=new SYSTEMTIME();
    st.Y=(ushort)y; st.M=(ushort)mo; st.D=(ushort)d;
    int sz=Marshal.SizeOf(st);
    IntPtr p=Marshal.AllocHGlobal(sz);
    Marshal.StructureToPtr(st, p, false);
    int r=SendMessage(h, DTM_SETSYSTEMTIME, IntPtr.Zero, p).ToInt32();
    Marshal.FreeHGlobal(p);
    return r;
  }
}
"@

$dlg=Get-OpenAcct
function GetHwnd($id){ [IntPtr](Get-ById $dlg $id).Current.NativeWindowHandle }

[FormFill]::SetText((GetHwnd '10022'), 'Viet Anh')
[FormFill]::SetText((GetHwnd '10728'), 'Pham')
[FormFill]::SetText((GetHwnd '10032'), 'thebrainago@gmail.com')
"first='$([FormFill]::GetText((GetHwnd '10022')))' second='$([FormFill]::GetText((GetHwnd '10728')))' email='$([FormFill]::GetText((GetHwnd '10032')))'"

$dob=GetHwnd '10732'
$ok=[FormFill]::SetDate($dob, 1990, 1, 15)
"DTM_SETSYSTEMTIME r=$ok name='$((Get-ById $dlg '10732').Current.Name)'"
[FormFill]::SetText($dob, '1/15/1990')
"after SETTEXT name='$((Get-ById $dlg '10732').Current.Name)' text='$([FormFill]::GetText($dob))'"

# also try sending to possible child datetime
# Deposit 10000 = index 2, Leverage 1:100 = index 7
[FormFill]::SelectCombo((GetHwnd '10036'), 10036, 2)
[FormFill]::SelectCombo((GetHwnd '10035'), 10035, 7)
"deposit cur=$([FormFill]::Cur((GetHwnd '10036'))) leverage cur=$([FormFill]::Cur((GetHwnd '10035')))"

# Account type dropdown
$acc=GetHwnd '10274'
[void][FormFill]::SendMessage($acc, [FormFill]::CB_SHOWDROPDOWN, [IntPtr]1, [IntPtr]::Zero)
Start-Sleep -Milliseconds 800
$items=[FormFill]::Items($acc)
"Account type count=$($items.Length)"
for($i=0;$i -lt $items.Length;$i++){ "  [$i] $($items[$i])" }
$el=Get-ById $dlg '10274'
foreach($it in $el.FindAll([System.Windows.Automation.TreeScope]::Subtree, [System.Windows.Automation.Condition]::TrueCondition)){
  if($it.Current.Name){ "  uia $($it.Current.ControlType.ProgrammaticName) '$($it.Current.Name)'" }
}
# list items under dialog after dropdown
foreach($it in $dlg.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)){
  if($it.Current.ControlType.ProgrammaticName -match 'ListItem' -and $it.Current.Name -notmatch '^\+'){
    "  item '$($it.Current.Name)'"
  }
}
