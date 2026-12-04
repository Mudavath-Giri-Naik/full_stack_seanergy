param([int]$ProcId,[string]$Out,[int]$WaitMs=800,[string]$Clicks="",[string]$Keys="")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class W{ [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,int dx,int dy,uint d,UIntPtr e);
 [StructLayout(LayoutKind.Sequential)] public struct R{public int L,T,Rt,B;}
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int cx,int cy,uint f);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);
 [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h,int a,out R r,int s);
}
"@
[W]::SetProcessDPIAware()|Out-Null; $h=(Get-Process -Id $ProcId).MainWindowHandle
[W]::ShowWindow($h,9)|Out-Null
[W]::SetWindowPos($h,[IntPtr](-1),0,0,0,0,0x0043)|Out-Null   # TOPMOST, no move/size
[W]::SetForegroundWindow($h)|Out-Null
Start-Sleep -Milliseconds 500
if($Clicks){ $r0=New-Object W+R; [W]::DwmGetWindowAttribute($h,9,[ref]$r0,16)|Out-Null
 foreach($c in $Clicks.Split(';')){ if($c.StartsWith('d:')){ $q=$c.Substring(2).Split(','); [W]::SetCursorPos($r0.L+[int]$q[0],$r0.T+[int]$q[1])|Out-Null; Start-Sleep -Milliseconds 200; [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 200; for($k=1;$k -le 10;$k++){ [W]::SetCursorPos($r0.L+[int]$q[2],$r0.T+[int]$q[1]+[int](($q[3]-$q[1])*$k/10))|Out-Null; Start-Sleep -Milliseconds 40}; [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 700; continue }; $xy=$c.Split(','); [W]::SetCursorPos($r0.L+[int]$xy[0],$r0.T+[int]$xy[1])|Out-Null; Start-Sleep -Milliseconds 150; [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 700 }
 [W]::SetCursorPos($r0.L+900,$r0.T+300)|Out-Null }
if($Keys){ Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.SendKeys]::SendWait($Keys); Start-Sleep -Milliseconds 600 }; Start-Sleep -Milliseconds $WaitMs
$r=New-Object W+R; [W]::DwmGetWindowAttribute($h,9,[ref]$r,16)|Out-Null
$w=$r.Rt-$r.L;$ht=$r.B-$r.T
$bmp=New-Object Drawing.Bitmap $w,$ht;$g=[Drawing.Graphics]::FromImage($bmp);$g.CopyFromScreen($r.L,$r.T,0,0,$bmp.Size);$bmp.Save($Out,[Drawing.Imaging.ImageFormat]::Png)
[W]::SetWindowPos($h,[IntPtr](-2),0,0,0,0,0x0043)|Out-Null
"$Out ${w}x$ht"



