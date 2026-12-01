Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class LV {
  public const uint WM_SETTEXT = 0x000C;
  public const uint WM_GETTEXT = 0x000D;
  public const uint WM_GETTEXTLENGTH = 0x000E;
  public const uint BM_CLICK = 0x00F5;
  public const uint LVM_GETITEMCOUNT = 0x1004;
  public const uint LVM_GETITEMTEXTW = 0x1073;
  public const uint LVM_SETITEMSTATE = 0x102B;
  public const uint LVM_ENSUREVISIBLE = 0x1013;
  public const uint LVIS_SELECTED = 0x0002;
  public const uint LVIS_FOCUSED = 0x0001;
  public const uint LVIF_TEXT = 0x0001;
  public const uint PROCESS_VM = 0x0438; // VM_READ|VM_WRITE|VM_OPERATION|QUERY
  public const uint MEM_COMMIT = 0x1000;
  public const uint MEM_RESERVE = 0x2000;
  public const uint MEM_RELEASE = 0x8000;
  public const uint PAGE_READWRITE = 0x04;
  public const uint WM_COMMAND = 0x0111;
  public const uint BM_GETCHECK = 0x00F0;
  public const uint BM_SETCHECK = 0x00F1;
  public const uint BST_CHECKED = 1;

  [DllImport("user32.dll", CharSet=CharSet.Unicode)]
  public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)]
  public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, string lParam);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)]
  public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, StringBuilder lParam);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern IntPtr SetFocus(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
  [DllImport("kernel32.dll")] public static extern IntPtr OpenProcess(uint a, bool b, uint pid);
  [DllImport("kernel32.dll")] public static extern IntPtr VirtualAllocEx(IntPtr h, IntPtr a, UIntPtr s, uint t, uint p);
  [DllImport("kernel32.dll")] public static extern bool VirtualFreeEx(IntPtr h, IntPtr a, UIntPtr s, uint t);
  [DllImport("kernel32.dll")] public static extern bool WriteProcessMemory(IntPtr h, IntPtr a, byte[] buf, int n, out int w);
  [DllImport("kernel32.dll")] public static extern bool ReadProcessMemory(IntPtr h, IntPtr a, byte[] buf, int n, out int r);
  [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h);
  [DllImport("kernel32.dll")] public static extern uint GetLastError();

  [StructLayout(LayoutKind.Sequential)]
  public struct LVITEM {
    public uint mask;
    public int iItem;
    public int iSubItem;
    public uint state;
    public uint stateMask;
    public IntPtr pszText;
    public int cchTextMax;
    public int iImage;
    public IntPtr lParam;
    public int iIndent;
    public int iGroupId;
    public uint cColumns;
    public IntPtr puColumns;
    public IntPtr piColFmt;
    public int iGroup;
  }

  public static int ItemCount(IntPtr lv) {
    return SendMessage(lv, LVM_GETITEMCOUNT, IntPtr.Zero, IntPtr.Zero).ToInt32();
  }

  public static string GetItemText(IntPtr lv, int index, int sub) {
    uint pid;
    GetWindowThreadProcessId(lv, out pid);
    IntPtr h = OpenProcess(PROCESS_VM, false, pid);
    if(h==IntPtr.Zero) return "<openfail:"+GetLastError()+">";
    int tbytes = 1024;
    IntPtr pText = VirtualAllocEx(h, IntPtr.Zero, (UIntPtr)tbytes, MEM_COMMIT|MEM_RESERVE, PAGE_READWRITE);
    if(pText==IntPtr.Zero){ CloseHandle(h); return "<allocfail>"; }
    int lvSize = Marshal.SizeOf(typeof(LVITEM));
    IntPtr pItem = VirtualAllocEx(h, IntPtr.Zero, (UIntPtr)lvSize, MEM_COMMIT|MEM_RESERVE, PAGE_READWRITE);
    LVITEM it = new LVITEM();
    it.mask = LVIF_TEXT;
    it.iItem = index;
    it.iSubItem = sub;
    it.pszText = pText;
    it.cchTextMax = 512;
    IntPtr pLocal = Marshal.AllocHGlobal(lvSize);
    Marshal.StructureToPtr(it, pLocal, false);
    byte[] raw = new byte[lvSize];
    Marshal.Copy(pLocal, raw, 0, lvSize);
    int w;
    WriteProcessMemory(h, pItem, raw, lvSize, out w);
    SendMessage(lv, LVM_GETITEMTEXTW, (IntPtr)index, pItem);
    byte[] buf = new byte[tbytes];
    int r;
    ReadProcessMemory(h, pText, buf, tbytes, out r);
    VirtualFreeEx(h, pText, UIntPtr.Zero, MEM_RELEASE);
    VirtualFreeEx(h, pItem, UIntPtr.Zero, MEM_RELEASE);
    CloseHandle(h);
    Marshal.FreeHGlobal(pLocal);
    int z=0; while(z+1<buf.Length && !(buf[z]==0 && buf[z+1]==0)) z+=2;
    return Encoding.Unicode.GetString(buf,0,z);
  }

  public static void SelectItem(IntPtr lv, int index) {
    uint pid; GetWindowThreadProcessId(lv, out pid);
    IntPtr h = OpenProcess(PROCESS_VM, false, pid);
    int lvSize = Marshal.SizeOf(typeof(LVITEM));
    IntPtr pItem = VirtualAllocEx(h, IntPtr.Zero, (UIntPtr)lvSize, MEM_COMMIT|MEM_RESERVE, PAGE_READWRITE);
    LVITEM it = new LVITEM();
    it.stateMask = LVIS_SELECTED | LVIS_FOCUSED;
    it.state = LVIS_SELECTED | LVIS_FOCUSED;
    IntPtr pLocal = Marshal.AllocHGlobal(lvSize);
    Marshal.StructureToPtr(it, pLocal, false);
    byte[] raw = new byte[lvSize];
    Marshal.Copy(pLocal, raw, 0, lvSize);
    int w; WriteProcessMemory(h, pItem, raw, lvSize, out w);
    SendMessage(lv, LVM_SETITEMSTATE, (IntPtr)index, pItem);
    SendMessage(lv, LVM_ENSUREVISIBLE, (IntPtr)index, IntPtr.Zero);
    VirtualFreeEx(h, pItem, UIntPtr.Zero, MEM_RELEASE);
    CloseHandle(h);
    Marshal.FreeHGlobal(pLocal);
  }
}
"@
Add-Type -AssemblyName UIAutomationClient

function Get-OpenAcct {
  $root=[System.Windows.Automation.AutomationElement]::RootElement
  $condPid = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, 5196)
  $xm=$root.FindFirst([System.Windows.Automation.TreeScope]::Children, $condPid)
  if(-not $xm){ return $null }
  $dlgCond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'Open an Account')
  return $xm.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $dlgCond)
}
function Get-ById($dlg, $aid) {
  $c=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::AutomationIdProperty, $aid)
  return $dlg.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c)
}
function Dump-Dlg($dlg) {
  $all=$dlg.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
  "descendants=$($all.Count)"
  foreach($el in $all){
    $nm=$el.Current.Name; $aid=$el.Current.AutomationId; $cls=$el.Current.ClassName
    $ct=$el.Current.ControlType.ProgrammaticName -replace 'ControlType\.',''
    $en=$el.Current.IsEnabled
    $r=$el.Current.BoundingRectangle
    $val=''
    try { $vp=$el.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern); if($vp){ $val=' val=['+$vp.Current.Value+']' } } catch {}
    "  [$ct] cls=$cls name='$nm' id=$aid en=$en r=({0:n0},{1:n0},{2:n0}x{3:n0})$val" -f $r.X,$r.Y,$r.Width,$r.Height
  }
}
function Dump-List($lh, $max=60, $subs=6) {
  $n=[LV]::ItemCount($lh)
  "list hwnd=$lh count=$n"
  for($i=0;$i -lt [Math]::Min($n,$max);$i++){
    $parts=@(); for($s=0;$s -lt $subs;$s++){ $parts += [LV]::GetItemText($lh,$i,$s) }
    "ITEM $i | $($parts -join ' | ')"
  }
}
# append helpers
function Get-OpenAcct {
  $root=[System.Windows.Automation.AutomationElement]::RootElement
  $condPid = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, 5196)
  $xm=$root.FindFirst([System.Windows.Automation.TreeScope]::Children, $condPid)
  if(-not $xm){ return $null }
  $all=$xm.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
  foreach($el in $all){
    if($el.Current.ClassName -eq '#32770' -and $el.Current.Name -like 'Open an Account*'){ return $el }
  }
  # also search top-level
  foreach($w in $root.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)){
    if($w.Current.ProcessId -eq 5196 -and $w.Current.ClassName -eq '#32770' -and $w.Current.Name -like 'Open an Account*'){ return $w }
  }
  return $null
}
function Get-ByName($dlg, $name) {
  $c=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $name)
  return $dlg.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c)
}
