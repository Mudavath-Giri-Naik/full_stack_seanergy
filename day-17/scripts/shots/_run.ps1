param([string]$Shot,[string]$Cols,[string]$Rows,[string]$Title,[string]$Flag)
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
cmd /c "mode con: cols=$Cols lines=$Rows" | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8;$OutputEncoding=[Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle=$Title
& "$PSScriptRoot\$Shot.ps1" *>&1 | Tee-Object -FilePath "$root\evidence\terminal_$Shot.txt" | Out-Host
$Host.UI.RawUI.WindowTitle=$Title
New-Item $Flag -ItemType File | Out-Null
Start-Sleep -Seconds 40
