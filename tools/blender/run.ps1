# Runs a Blender Python script headless through the Microsoft Store launcher.
# usage: powershell -File tools/blender/run.ps1 <script.py> [args...]
$script = (Resolve-Path $args[0]).Path
$rest = @(); if ($args.Count -gt 1) { $rest = $args[1..($args.Count-1)] }
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$log = Join-Path $env:TEMP ("ss_blender_{0}.log" -f [guid]::NewGuid().ToString('N').Substring(0,8))
$env:SS_LOG = $log; $env:SS_ROOT = $root
$exe = "$env:LOCALAPPDATA\Microsoft\WindowsApps\blender-launcher.exe"
if (-not (Test-Path $exe)) { $exe = "blender" }
$al = @("--background","--factory-startup","--python","`"$PSScriptRoot\boot.py`"","--","`"$script`"") + $rest
$p = Start-Process $exe -ArgumentList $al -PassThru -Wait
if (Test-Path $log) { Get-Content $log; Remove-Item $log } else { "no log written, exit $($p.ExitCode)" }
