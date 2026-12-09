# Runs a command in a real conhost console window and captures that window to a PNG.
# Usage: powershell -File scripts/capture_terminal.ps1 -Command "<ps command>" -Out screenshots/raw/x.png [-Cols 150 -Lines 48 -WaitSeconds 30]
param([Parameter(Mandatory)][string]$Command,[Parameter(Mandatory)][string]$Out,[int]$Cols=150,[int]$Lines=48,[int]$WaitSeconds=30,[string]$WorkDir=(Get-Location).Path)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class Win{[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out RECT r);
[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr dc,uint f);
[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);
[DllImport("user32.dll")]public static extern bool MoveWindow(IntPtr h,int x,int y,int w,int ht,bool r);
public struct RECT{public int L,T,R,B;}}
"@
$marker=[guid]::NewGuid().ToString('N')
$done=Join-Path $env:TEMP "cap_$marker.done"
$inner="`$Host.UI.RawUI.WindowTitle='cap_$marker'; mode con cols=$Cols lines=$Lines | Out-Null; Set-Location '$WorkDir'; Clear-Host; Write-Host ('PS ' + (Get-Location).Path + '> ') -NoNewline -ForegroundColor Gray; Write-Host @'
$Command
'@; $Command; `$Host.UI.RawUI.WindowTitle='cap_$marker'; New-Item -ItemType File '$done' | Out-Null; Start-Sleep 600"
$enc=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($inner))
$p=Start-Process conhost.exe -ArgumentList "powershell.exe -NoProfile -NoLogo -EncodedCommand $enc" -PassThru
$t=0; while(-not (Test-Path $done) -and $t -lt $WaitSeconds*4){Start-Sleep -Milliseconds 250;$t++}
Start-Sleep -Milliseconds 800
$w=Get-Process | Where-Object { $_.MainWindowTitle -eq "cap_$marker" } | Select-Object -First 1
if(-not $w){ Write-Error 'console window not found'; exit 1 }
$h=$w.MainWindowHandle; [void][Win]::ShowWindow($h,9); [void][Win]::MoveWindow($h,0,0,[int]($Cols*10+60),[int]($Lines*20+70),$true); [void][Win]::SetForegroundWindow($h); Start-Sleep -Milliseconds 900
$r=New-Object Win+RECT; [void][Win]::GetWindowRect($h,[ref]$r)
$bmp=New-Object System.Drawing.Bitmap ($r.R-$r.L),($r.B-$r.T); $g=[System.Drawing.Graphics]::FromImage($bmp)
$dc=$g.GetHdc(); [void][Win]::PrintWindow($h,$dc,2); $g.ReleaseHdc($dc); $g.Dispose()
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
$bmp.Save($Out,[System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
Stop-Process -Id $w.Id -Force -ErrorAction SilentlyContinue; Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
Remove-Item $done -ErrorAction SilentlyContinue
Write-Host "saved $Out"
