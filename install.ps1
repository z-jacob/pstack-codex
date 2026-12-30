[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [ValidateNotNullOrEmpty()][string]$CodexHome,
    [switch]$Preview,
    [switch]$ReplaceConflicts,
    [switch]$SkipTools
)
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'scripts/install.ps1') @PSBoundParameters
