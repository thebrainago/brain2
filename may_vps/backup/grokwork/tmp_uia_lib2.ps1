# Robust helpers for current XM PID
Add-Type -AssemblyName UIAutomationClient
Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class MX {
  public delegate bool CB(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(CB cb, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint fu, uint timeout, out IntPtr result);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, string l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, StringBuilder l);
  [DllImport("user32.dll")] public static extern bool EnableWindow(IntPtr h, bool en);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern IntPtr GetParent(IntPtr h);
  public struct RECT { public int L,T,R,B; }
  public const uint WM_COMMAND=0x0111, WM_SETTEXT=0x000C, WM_GETTEXT=0x000D, WM_GETTEXTLENGTH=0x000E;
  public const uint BM_CLICK=0x00F5, CB_SETCURSEL=0x014E, CB_GETCURSEL=0x0147, CB_SHOWDROPDOWN=0x014F;
  public const uint CB_GETCOUNT=0x0146, CB_GETLBTEXT=0x0148, CB_GETLBTEXTLEN=0x0149;
  public static IntPtr MakeL(int x, int y){ return (IntPtr)((y<<16)|(x&0xFFFF)); }
  public static IntPtr MakeW(int lo, int hi){ return (IntPtr)((hi<<16)|(lo&0xFFFF)); }
  public static bool SendTO(IntPtr h, uint m, IntPtr w, IntPtr l, uint ms){
    IntPtr r; return SendMessageTimeout(h,m,w,l,0x0002,ms,out r)!=IntPtr.Zero;
  }
  public static IntPtr FindAccountDlg(uint pid){
    IntPtr found=IntPtr.Zero;
    EnumWindows((h,l)=>{
      uint p; GetWindowThreadProcessId(h, out p);
      if(p==pid && IsWindowVisible(h)){
        var t=new StringBuilder(512); var c=new StringBuilder(256);
        GetWindowText(h,t,512); GetClassName(h,c,256);
        if(c.ToString()=="#32770" && t.ToString().StartsWith("Open an Account"))
          found=h;
      }
      return true;
    }, IntPtr.Zero);
    return found;
  }
}
"@

function Get-XmPid {
  (Get-Process terminal64 | Where-Object { $_.Path -like '*XM Global MT5*' }).Id
}
function Get-XmMain {
  $proc=Get-XmPid
  $p=Get-Process -Id $proc
  return @{ pid=$proc; hwnd=$p.MainWindowHandle }
}
function Get-AcctEl {
  $procId=(Get-XmPid)
  $h=[MX]::FindAccountDlg([uint32]$procId)
  if($h -eq [IntPtr]::Zero){ return $null }
  return [System.Windows.Automation.AutomationElement]::FromHandle($h)
}
function Get-Aid($dlg, $aid) {
  $c=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty, [string]$aid)
  return $dlg.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c)
}
function Save-El($el, $path) {
  Add-Type -AssemblyName System.Drawing | Out-Null
  $h=[IntPtr]$el.Current.NativeWindowHandle
  $r=New-Object MX+RECT
  [void][MX]::GetWindowRect($h, [ref]$r)
  $w=$r.R-$r.L; $ht=$r.B-$r.T
  $bmp=New-Object System.Drawing.Bitmap $w,$ht
  $g=[System.Drawing.Graphics]::FromImage($bmp)
  $hdc=$g.GetHdc(); [void][MX]::PrintWindow($h, $hdc, 2); $g.ReleaseHdc($hdc)
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  "saved $path ${w}x${ht} $((Get-Item $path).Length)b"
}

