# Opens a REAL console window, runs scripts\shots\<name>.ps1 live inside it, waits for it to finish,
# then captures that window from the screen (DWM frame bounds) to screenshots\<out>.
param([Parameter(Mandatory)][string]$Shot,[Parameter(Mandatory)][string]$Out,[int]$Cols=130,[int]$Rows=40,[int]$TimeoutSec=400)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class W{[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int cx,int cy,uint f);
[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);
[DllImport("dwmapi.dll")]public static extern int DwmGetWindowAttribute(IntPtr h,int a,out RECT r,int s);
[StructLayout(LayoutKind.Sequential)]public struct RECT{public int L,T,R,B;}}
"@
$root=(Resolve-Path "$PSScriptRoot\..").Path
$flag="$env:TEMP\day17_shot_done.flag"; Remove-Item $flag -ErrorAction SilentlyContinue
$title="Day17 terminal $Shot"
$p=Start-Process conhost.exe -ArgumentList "powershell.exe -NoProfile -NoExit -File `"$root\scripts\shots\_run.ps1`" -Shot $Shot -Cols $Cols -Rows $Rows -Title `"$title`" -Flag `"$flag`"" -PassThru
$sw=[Diagnostics.Stopwatch]::StartNew(); while(-not (Test-Path $flag) -and $sw.Elapsed.TotalSeconds -lt $TimeoutSec){Start-Sleep -Milliseconds 500}
if(-not (Test-Path $flag)){Get-Process|?{$_.MainWindowTitle -eq $title}|Stop-Process -Force;throw "shot $Shot did not finish"}
Start-Sleep -Milliseconds 800
$h=(Get-Process|?{$_.MainWindowTitle -eq $title}|Select -First 1).MainWindowHandle
[W]::ShowWindow($h,9)|Out-Null;[W]::SetWindowPos($h,[IntPtr](-1),0,0,0,0,0x0003)|Out-Null;[W]::SetForegroundWindow($h)|Out-Null;Start-Sleep -Milliseconds 1200
$r=New-Object W+RECT;[W]::DwmGetWindowAttribute($h,9,[ref]$r,16)|Out-Null
$w=$r.R-$r.L;$ht=$r.B-$r.T
$bmp=New-Object System.Drawing.Bitmap $w,$ht;$g=[System.Drawing.Graphics]::FromImage($bmp);$g.CopyFromScreen($r.L,$r.T,0,0,$bmp.Size)
$bmp.Save((Join-Path $root "screenshots\$Out"),[System.Drawing.Imaging.ImageFormat]::Png)
Get-Process|?{$_.MainWindowTitle -eq $title}|Stop-Process -Force; Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
"saved screenshots\$Out ${w}x${ht}"
