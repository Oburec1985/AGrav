# Register the Blender MCP server with the DSH desktop profile.
#
# Registration shape follows the verified host-plane pattern used for
# local_memory_db: `- insert:` with no `id` appends the row to the profile's
# root list, so every agent scope (including the `standard` preset) sees the
# tools. Patching a preset by id is deliberately avoided.
#
# uvx is resolved to an absolute path, because a GUI-launched harness does not
# inherit the terminal PATH and a bare `uvx` would fail with `spawn uvx ENOENT`.
#
# Everything this script owns lives inside a marked region of the profile patch;
# the region is removed and rewritten on every run. A timestamped backup is
# written before each change.
#
# Pure ASCII on purpose: Windows PowerShell 5.1 reads a BOM-less script with the
# ANSI codepage.

[CmdletBinding()]
param(
    [string]$DshHome = '',
    [string]$Profile = 'desktop',
    [string]$ProbeProfile = 'dshtest',
    [string]$Package = 'mcp-for-blender',
    [int]$BlenderPort = 9876,
    [string]$ServerName = 'blender',
    [string]$UvBinDir = "$env:USERPROFILE\.local\bin",
    [string]$UvxPath = '',
    [switch]$DisableTelemetry,
    [switch]$SafeMode,
    [string]$InstallRoot = 'D:\LLMWorkplace',
    [string]$HarnessExe = 'C:\Users\User\AppData\Local\Programs\DeepSeek Harness\DeepSeek Harness.exe',
    [string]$CliJs = 'C:\Users\User\AppData\Local\Programs\DeepSeek Harness\resources\app.asar\dsh\node_modules\@deepseek-ai\dsh-desktop-host\lib\cli.js',
    [switch]$WhatIfOnly
)

$ErrorActionPreference = 'Stop'
$rowId = "mcp-$ServerName"
$beginMarker = "# >>> llm-workplace-kit: $ServerName MCP registration (managed region) >>>"
$endMarker = "# <<< llm-workplace-kit: $ServerName MCP registration <<<"

function Write-Step([string]$Text) { Write-Host "== $Text" }
function Write-Info([string]$Text) { Write-Host "   $Text" }

function Invoke-Dsh([string]$HomeDir, [string[]]$DshArgs) {
    $previousHome = $env:DSH_HOME
    $previousEap = $ErrorActionPreference
    $env:DSH_HOME = $HomeDir
    $ErrorActionPreference = 'Continue'
    try {
        return (& $HarnessExe --expose-internals $CliJs @DshArgs 2>&1 | Out-String)
    } finally {
        $ErrorActionPreference = $previousEap
        if ($previousHome) { $env:DSH_HOME = $previousHome } else { Remove-Item Env:DSH_HOME -ErrorAction SilentlyContinue }
    }
}

if (-not $DshHome) {
    if ($env:DSH_HOME) { $DshHome = $env:DSH_HOME } else { $DshHome = Join-Path $env:USERPROFILE '.dsh' }
}
$DshHome = [IO.Path]::GetFullPath($DshHome)
$patchPath = Join-Path $DshHome "profiles\$Profile\cordis.patch.yml"
if (-not (Test-Path -LiteralPath $patchPath)) { throw "Profile patch not found: $patchPath" }

# --- 1. resolve uvx -----------------------------------------------------------

if (-not $UvxPath) {
    $command = Get-Command uvx -ErrorAction SilentlyContinue
    if ($command) { $UvxPath = $command.Source }
    elseif (Test-Path -LiteralPath (Join-Path $UvBinDir 'uvx.exe')) { $UvxPath = Join-Path $UvBinDir 'uvx.exe' }
}
if (-not $UvxPath) {
    if ($WhatIfOnly) {
        # A preview must work before uv exists, otherwise the operator cannot
        # inspect the generated region at all.
        $UvxPath = Join-Path $UvBinDir 'uvx.exe'
        Write-Info "uvx not found; previewing with the expected path $UvxPath"
    } else {
        throw "uvx not found. Run install-blender-mcp.ps1 first, or pass -UvxPath with the absolute path to uvx.exe."
    }
}
if (-not (Test-Path -LiteralPath $UvxPath) -and -not $WhatIfOnly) { throw "uvx path does not exist: $UvxPath" }
Write-Step 'Resolved launcher'
Write-Info "uvx: $UvxPath"
# uvx.exe is a native executable, so it can be spawned directly and no cmd /c
# wrapper is needed. The cmd wrapper stays the documented fallback when only a
# shell-resolvable uvx exists.
Write-Info "command: uvx (absolute path) / fallback: cmd /c uvx"

# --- 2. compose the managed region -------------------------------------------

$envLines = New-Object System.Collections.Generic.List[string]
$envLines.Add("          BLENDER_HOST: 'localhost'")
$envLines.Add("          BLENDER_PORT: '$BlenderPort'")
if ($DisableTelemetry) { $envLines.Add("          DISABLE_TELEMETRY: 'true'") }
if ($SafeMode) { $envLines.Add("          BLENDER_MCP_SAFE_MODE: '1'") }
$envBlock = ($envLines -join "`n")

$row = @"
- insert:
    - id: $rowId
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: $ServerName
        transport: stdio
        command: '$UvxPath'
        args:
          - '$Package'
        env:
$envBlock
        toolCallTimeoutMs: 300000
"@
$row = ($row -replace "`r`n", "`n").TrimEnd("`n")
$managed = "$beginMarker`n$row`n$endMarker"

# --- 3. splice it into the live profile patch --------------------------------

Write-Step "Updating $patchPath"
$current = ([IO.File]::ReadAllText($patchPath)) -replace "`r`n", "`n"
if ($current -match [regex]::Escape($beginMarker)) {
    $current = [regex]::Replace($current, "(?s)" + [regex]::Escape($beginMarker) + ".*?" + [regex]::Escape($endMarker) + "\n?", '')
    Write-Info 'previous managed region removed'
}
$current = $current.TrimEnd("`n")
$updated = "$current`n`n$managed`n"

if ($WhatIfOnly) {
    Write-Host $updated
    Write-Step 'WhatIfOnly: nothing was written'
    return
}

$backup = "$patchPath.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
Copy-Item -LiteralPath $patchPath -Destination $backup -Force
[IO.File]::WriteAllText($patchPath, $updated, (New-Object Text.UTF8Encoding($false)))
Write-Info "backup: $backup"

# --- 4. verify through the probe profile -------------------------------------

Write-Step 'Verifying through the probe profile'
$probeHome = Join-Path $InstallRoot 'dsh-test-home'
$probePatchDir = Join-Path $probeHome "profiles\$ProbeProfile"
New-Item -ItemType Directory -Force -Path $probeHome | Out-Null
if (-not (Test-Path -LiteralPath $probePatchDir)) {
    Write-Info "creating probe profile '$ProbeProfile' from the shipped web template"
    Invoke-Dsh -HomeDir $probeHome -DshArgs @('--profile', $ProbeProfile, '--from-default-profile', 'web', '--dump-config') | Out-Null
}
$probePatch = Join-Path $probePatchDir 'cordis.patch.yml'
try {
    [IO.File]::WriteAllText($probePatch, $managed + "`n", (New-Object Text.UTF8Encoding($false)))
    $verifyText = (Invoke-Dsh -HomeDir $probeHome -DshArgs @('--profile', $ProbeProfile, '--dump-config')) -replace "`r`n", "`n"
} finally {
    [IO.File]::WriteAllText($probePatch, "[]`n", (New-Object Text.UTF8Encoding($false)))
}

$hasRow = $verifyText -match "(?m)^- id: $rowId\s*$"
$hasClient = $verifyText -match "(?m)^\s+name: '@deepseek-ai/dsh-mcp-client'\s*$"
$hasServerName = $verifyText -match "(?m)^\s+serverName: $ServerName\s*$"
$hasUvx = $verifyText -match [regex]::Escape($UvxPath)
$presetOk = ($verifyText -match '(?m)^- id: preset-standard\s*$') -and ($verifyText -match "(?m)^\s+- id: tool-fs\s*$")
$warnings = ($verifyText -split "`n") | Where-Object { $_ -match 'patch:' }

Write-Host "MCP row in root list   : $hasRow"
Write-Host "mcp-client module named: $hasClient"
Write-Host "serverName configured  : $hasServerName"
Write-Host "uvx path present       : $hasUvx"
Write-Host "standard preset intact : $presetOk"
if ($warnings) { $warnings | ForEach-Object { Write-Host "   $_" } }
if (-not ($hasRow -and $hasClient -and $hasServerName -and $hasUvx -and $presetOk) -or $warnings) {
    throw "Verification failed; restore $backup before continuing"
}
Write-Step 'OK'
Write-Host ''
Write-Host 'Blender side: open Blender, enable the add-on, and start its MCP server on port'
Write-Host "$BlenderPort. Until then the tools stay listed but calls report a connection error."
