Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);
[DllImport("user32.dll")] public static extern void keybd_event(byte b,byte s,uint f,UIntPtr e); }
"@
$h=(Get-Process -Id 11724).MainWindowHandle
[W]::keybd_event(0x12,0,0,[UIntPtr]::Zero); [W]::keybd_event(0x12,0,2,[UIntPtr]::Zero)
[W]::ShowWindow($h,3) | Out-Null
[W]::SetForegroundWindow($h) | Out-Null
Start-Sleep 2
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$b=[System.Windows.Forms.SystemInformation]::VirtualScreen
$bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Left,$b.Top,0,0,$bmp.Size)
$bmp.Save('C:\Users\Administrator\vps_platform.png',[System.Drawing.Imaging.ImageFormat]::Png)

