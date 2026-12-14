# Blender MCP preparation for the DSH workplace.
#
# Idempotent. Checks the prerequisites for the "MCP for Blender" integration
# (the project formerly named `blender-mcp`):
#
#   1. Blender itself          - this script only DETECTS it, never installs it;
#   2. uv / uvx                - installed here if missing, via the official
#                                Astral installer (NOT pip install uv);
#   3. the Blender add-on      - `uvx mcp-for-blender install-addon`, which
#                                copies blender_mcp.py into the Blender addons
#                                folder and keeps a .bak of anything replaced.
#
# It does NOT edit the DSH profile: registration is done separately by
# register-blender-mcp-dsh.ps1, which owns its own marked region of the patch.
#
# Pure ASCII on purpose: Windows PowerShell 5.1 reads a BOM-less script with the
# ANSI codepage, which corrupts non-ASCII literals.

[CmdletBinding()]
param(
    [string]$Package = 'mcp-for-blender',
    [string]$UvBinDir = "$env:USERPROFILE\.local\bin",
    [switch]$SkipUv,
    [switch]$SkipAddon,
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'

function Write-Step([string]$Text) { Write-Host "== $Text" }
function Write-Info([string]$Text) { Write-Host "   $Text" }
function Write-Warn([string]$Text) { Write-Host "!! $Text" }

function Find-Uvx {
    $command = Get-Command uvx -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }
    $candidate = Join-Path $UvBinDir 'uvx.exe'
    if (Test-Path -LiteralPath $candidate) { return $candidate }
    return $null
}

# Native commands here exit non-zero for ordinary reasons, so relax the strict
# preference around them instead of turning their stderr into a terminating error.
function Invoke-Native {
    param([string]$FilePath, [string[]]$Arguments)
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $output = & $FilePath @Arguments 2>&1 | Out-String
        return @{ ExitCode = $LASTEXITCODE; Output = $output }
    } finally {
        $ErrorActionPreference = $previous
    }
}

$status = [ordered]@{}

# ------------------------------------------------------------------ Blender ----

Write-Step 'Detecting Blender'
$blenderRoots = @(
    'C:\Program Files\Blender Foundation',
    'C:\Program Files\Blender',
    'D:\Blender',
    "$env:LOCALAPPDATA\Programs\Blender Foundation"
)
$blenderExes = @()
foreach ($root in $blenderRoots) {
    if (-not (Test-Path -LiteralPath $root)) { continue }
    $blenderExes += @(Get-ChildItem -LiteralPath $root -Recurse -Depth 3 -Filter 'blender.exe' -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty FullName)
}
if ($blenderExes.Count -eq 0) {
    $found = Get-Command blender -ErrorAction SilentlyContinue
    if ($found) { $blenderExes += $found.Source }
}
$status.Blender = if ($blenderExes.Count) { $blenderExes -join '; ' } else { 'NOT INSTALLED' }
if ($blenderExes.Count) {
    foreach ($exe in $blenderExes) {
        Write-Info $exe
        $version = (Get-Item -LiteralPath $exe).VersionInfo.ProductVersion
        if ($version) { Write-Info "  version: $version" }
    }
} else {
    Write-Warn 'Blender was not found. Download it from https://www.blender.org/download/ (or use winget).'
    Write-Warn 'The add-on step below will fail until Blender exists, because the addons folder is created by Blender.'
}

# ----------------------------------------------------------------------- uv ----

Write-Step 'Checking uv / uvx'
$uvx = Find-Uvx
if (-not $uvx -and -not $SkipUv) {
    Write-Info 'uv is missing; running the official Astral installer'
    if ($CheckOnly) {
        Write-Warn 'CheckOnly: skipping the uv installation'
    } else {
        $installer = Invoke-Native -FilePath 'powershell' -Arguments @(
            '-ExecutionPolicy', 'ByPass', '-NoProfile', '-Command',
            'irm https://astral.sh/uv/install.ps1 | iex'
        )
        Write-Host ($installer.Output.Trim() | Select-Object -Last 1)
        if ($installer.ExitCode -ne 0) { Write-Warn "uv installer exit code: $($installer.ExitCode)" }
        # The installer drops uv into %USERPROFILE%\.local\bin, which is often
        # absent from the machine PATH, so extend the USER path and this process.
        $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
        if ($userPath -notlike "*$UvBinDir*") {
            [Environment]::SetEnvironmentVariable('Path', "$userPath;$UvBinDir", 'User')
            Write-Info "added $UvBinDir to the user PATH"
        }
        $env:Path = "$env:Path;$UvBinDir"
        $uvx = Find-Uvx
    }
}
$status.Uvx = if ($uvx) { $uvx } else { 'NOT INSTALLED' }
if ($uvx) {
    $version = Invoke-Native -FilePath $uvx -Arguments @('--version')
    Write-Info "$uvx ($($version.Output.Trim()))"
} else {
    Write-Warn 'uvx is unavailable; the MCP server cannot be started. Re-run without -SkipUv.'
}

# ------------------------------------------------------------- Blender addon ----

Write-Step 'Installing the Blender add-on'
if ($SkipAddon) {
    Write-Info 'skipped by request'
    $status.Addon = 'SKIPPED'
} elseif (-not $uvx) {
    $status.Addon = 'SKIPPED (no uvx)'
    Write-Warn 'skipped: uvx is not available'
} elseif ($blenderExes.Count -eq 0) {
    $status.Addon = 'SKIPPED (no Blender)'
    Write-Warn 'skipped: install Blender first, then re-run this script'
} elseif ($CheckOnly) {
    Write-Info "would run: $uvx $Package install-addon"
    $status.Addon = 'CHECK ONLY'
} else {
    $result = Invoke-Native -FilePath $uvx -Arguments @($Package, 'install-addon')
    Write-Host $result.Output.Trim()
    $status.Addon = if ($result.ExitCode -eq 0) { 'INSTALLED' } else { "FAILED (exit $($result.ExitCode))" }
}

# ---------------------------------------------------------------- the report ----

Write-Step 'Summary'
foreach ($key in $status.Keys) { Write-Host ("{0,-9}: {1}" -f $key, $status[$key]) }
if ($status.Addon -eq 'INSTALLED') {
    Write-Host ''
    Write-Host 'Next manual steps in Blender:'
    Write-Host '  1. Edit -> Preferences -> Add-ons -> enable "Interface: MCP for Blender"'
    Write-Host '  2. In the 3D viewport press N -> tab "MCP for Blender" -> Start MCP Server'
    Write-Host '  3. Keep the port at 9876 unless it is already taken'
}
