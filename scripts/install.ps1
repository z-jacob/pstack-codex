[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [ValidateNotNullOrEmpty()][string]$Project,
    [switch]$AllowShadow,
    [ValidateNotNullOrEmpty()][string]$CodexHome,
    [switch]$Preview,
    [switch]$ReplaceConflicts,
    [switch]$SkipTools
)
$ErrorActionPreference = 'Stop'
$python = (Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
& $python -B -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)"
if ($LASTEXITCODE -ne 0) { throw "Python 3.11 or later is required." }
$arguments = @('-B', '-X', 'utf8', (Join-Path $PSScriptRoot 'manage.py'), 'install')
if ($Project) {
    if ($CodexHome) { throw 'Choose either -Project or -CodexHome.' }
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Project)
    $arguments += @('--project', $target)
    if ($AllowShadow) { $arguments += '--allow-shadow' }
} elseif ($PSBoundParameters.ContainsKey('CodexHome')) {
    $target = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CodexHome)
    $arguments += @('--home', $target)
} elseif ($env:CODEX_HOME) {
    $target = $env:CODEX_HOME
} else {
    $target = Join-Path $HOME '.codex'
}
if ($SkipTools) { $arguments += '--skip-tools' }
if ($ReplaceConflicts) { $arguments += '--replace-conflicts' }
if ($Preview -or $WhatIfPreference) {
    $arguments += '--preview'
} elseif (-not $PSCmdlet.ShouldProcess($target, 'install pstack-codex and requested private dependencies')) {
    return
}
& $python @arguments
if ($LASTEXITCODE -ne 0) { throw "pstack-codex install failed ($LASTEXITCODE)." }
