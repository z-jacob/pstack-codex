[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [ValidateNotNullOrEmpty()][string]$Project,
    [ValidateNotNullOrEmpty()][string]$CodexHome,
    [switch]$Preview
)
$ErrorActionPreference = 'Stop'
$python = (Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$arguments = @('-B', '-X', 'utf8', (Join-Path $PSScriptRoot 'manage.py'), 'uninstall')
if ($Project) {
    if ($CodexHome) { throw 'Choose either -Project or -CodexHome.' }
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Project)
    $arguments += @('--project', $target)
} elseif ($PSBoundParameters.ContainsKey('CodexHome')) {
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CodexHome)
    $arguments += @('--home', $target)
} elseif ($env:CODEX_HOME) {
    $target = $env:CODEX_HOME
} else {
    $target = Join-Path $HOME '.codex'
}
if ($Preview -or $WhatIfPreference) {
    $arguments += '--preview'
} elseif (-not $PSCmdlet.ShouldProcess($target, 'uninstall pstack-codex')) {
    return
}
& $python @arguments
if ($LASTEXITCODE -ne 0) { throw "pstack-codex uninstall failed ($LASTEXITCODE)." }
