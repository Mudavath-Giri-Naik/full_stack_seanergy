# OS-level screenshot of a REAL console window running a real command (Win32 PrintWindow).
# Usage: powershell -File scripts/capture_console.ps1 -Title T -Command "..." -Out screenshots/raw/x.png [-Cols 150 -Rows 50 -Wait 8 -Cwd dir]
param([string]$Title, [string]$Command, [string]$Out, [int]$Cols = 150, [int]$Rows = 50, [int]$Wait = 8, [string]$Cwd = (Get-Location).Path)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class W {
  [DllImport("user32.dll", SetLastError=true)] public static extern IntPtr FindWindow(string c, string t);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@
$inner = "`$Host.UI.RawUI.WindowTitle='$Title'; mode con cols=$Cols lines=$Rows | Out-Null; `$ws=`$Host.UI.RawUI.WindowSize; `$Host.UI.RawUI.BufferSize=New-Object Management.Automation.Host.Size(`$ws.Width, 3000); function Wrap { process { `$s=[string]`$_; while(`$s.Length -gt 100){ `$s.Substring(0,100); `$s=`$s.Substring(100) }; `$s } }; Set-Location '$Cwd'; $Command; `$Host.UI.RawUI.WindowTitle='$Title'"
$enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($inner))
$proc = Start-Process conhost.exe -ArgumentList "powershell.exe -NoProfile -NoExit -EncodedCommand $enc" -PassThru
$h = [IntPtr]::Zero
for ($i = 0; $i -lt 90 -and $h -eq [IntPtr]::Zero; $i++) {
  Start-Sleep -Milliseconds 500
  $p = Get-Process | Where-Object { $_.MainWindowTitle -eq $Title } | Select-Object -First 1
  if ($p) { $h = $p.MainWindowHandle }
}
if ($h -eq [IntPtr]::Zero) { throw "window '$Title' not found" }
Start-Sleep -Seconds $Wait
[void][W]::ShowWindow($h, 9); Start-Sleep -Milliseconds 800
$r = New-Object W+RECT; [void][W]::GetWindowRect($h, [ref]$r)
$bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
$g = [System.Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc()
[void][W]::PrintWindow($h, $hdc, 2); $g.ReleaseHdc($hdc); $g.Dispose()
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
[void][W]::PostMessage($h, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero)
"saved $Out ($($r.R - $r.L)x$($r.B - $r.T))"
