# Applies only to this PowerShell process and its children.
$env:LEAN_SYSROOT = Join-Path $PSScriptRoot 'lean'
$env:TLA2TOOLS = Join-Path $PSScriptRoot 'tlc\tla2tools.jar'
$toolPaths = @((Join-Path $PSScriptRoot 'gh\bin'), (Join-Path $env:LEAN_SYSROOT 'bin'))
$otherPaths = @($env:Path -split ';' | Where-Object { $_ -and ($_ -notin $toolPaths) })
$env:Path = ($toolPaths + $otherPaths) -join ';'
