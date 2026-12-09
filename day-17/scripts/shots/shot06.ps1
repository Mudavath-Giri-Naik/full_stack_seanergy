. "$PSScriptRoot\_common.ps1"; Set-Location $root
function Clip($l){ if($l.Length -gt 124){ $l.Substring(0,123)+[char]0x2026 } else { $l } }
Banner 'docs\SPEC.md  (lines longer than the window end with an ellipsis; full text is in the file)'
$t=Get-Content docs\SPEC.md -Encoding UTF8
$t | Select-Object -Skip 3 -First 16 | ForEach-Object { Clip $_ }
Write-Host '[...]'
$t | Select-Object -Last 22 | Select-Object -Skip 10 | ForEach-Object { Clip $_ }
