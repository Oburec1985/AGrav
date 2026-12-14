# Register the local MemoryDB stdio MCP server with the DSH desktop profile.
#
# Registration shape (verified against the app's own boot code, package READMEs
# and `dsh --dump-config`):
#
#   * `- insert: [ ... ]` with no `id` appends rows to the profile's root list,
#     i.e. the HOST plane. `dsh-web-app/cordis.patch.yml` documents the layering:
#     a deployment/host row registers into the global tools layer and every
#     agent's scope chain merges it, so the MemoryDB tools are visible to the
#     `standard` agent preset without touching that preset at all.
#   * Patching `preset-standard` by id would REPLACE its whole `config`, i.e. its
#     complete child plugin list, because a patch replaces supplied fields
#     wholesale. That route is deliberately avoided here.
#
# Everything this script owns lives inside a clearly marked region of the
# profile patch; the region is removed and rewritten on every run, so the script
# is idempotent and never duplicates the server. A timestamped backup is written
# before each change.
#
# Pure ASCII on purpose: Windows PowerShell 5.1 reads a BOM-less script with the
# ANSI codepage. Pass non-ASCII paths via parameters.

[CmdletBinding()]
param(
    [string]$DshHome = '',
    [string]$Profile = 'desktop',
    [string]$ProbeProfile = 'dshtest',
    [string]$InstallRoot = 'D:\LLMWorkplace',
    [string]$VaultRoot = 'D:\works\AGrav',
    [string]$OriginalRecorderRoot = 'D:\works\windev-v3.9',
    [string]$ServerName = 'local_memory_db',
    [string]$HarnessExe = 'C:\Users\User\AppData\Local\Programs\DeepSeek Harness\DeepSeek Harness.exe',
    [string]$CliJs = 'C:\Users\User\AppData\Local\Programs\DeepSeek Harness\resources\app.asar\dsh\node_modules\@deepseek-ai\dsh-desktop-host\lib\cli.js',
    [switch]$WhatIfOnly
)

$ErrorActionPreference = 'Stop'
$rowId = 'mcp-local-memory-db'
$beginMarker = '# >>> llm-workplace-kit: local_memory_db MCP registration (managed region) >>>'
$endMarker = '# <<< llm-workplace-kit: local_memory_db MCP registration <<<'

function Write-Step([string]$Text) { Write-Host "== $Text" }
function Write-Info([string]$Text) { Write-Host "   $Text" }

# The DSH launcher exits 1 after printing the requested dump, and under
# ErrorActionPreference=Stop that stderr text surfaces as a terminating error
# which would discard the captured stdout. Native calls therefore run relaxed.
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
$InstallRoot = [IO.Path]::GetFullPath($InstallRoot)
$VaultRoot = [IO.Path]::GetFullPath($VaultRoot)
$patchPath = Join-Path $DshHome "profiles\$Profile\cordis.patch.yml"
$memoryRoot = Join-Path $InstallRoot 'MemoryDB'
$venvPython = Join-Path $memoryRoot '.venv\Scripts\python.exe'
$mainPath = Join-Path $memoryRoot 'src\main.py'

if (-not (Test-Path -LiteralPath $patchPath)) { throw "Profile patch not found: $patchPath" }
if (-not (Test-Path -LiteralPath $venvPython)) { throw "MemoryDB venv python not found: $venvPython (run install-dsh.ps1 first)" }
if (-not (Test-Path -LiteralPath $mainPath)) { throw "MemoryDB entry point not found: $mainPath (run install-dsh.ps1 first)" }

# --- 1. compose the managed region -------------------------------------------

$row = @"
- insert:
    - id: $rowId
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: $ServerName
        transport: stdio
        command: '$venvPython'
        args:
          - '$mainPath'
        env:
          PYTHONPATH: '$memoryRoot'
          AGRAV_ROOT: '$VaultRoot'
          ORIGINAL_RECORDER_ROOT: '$OriginalRecorderRoot'
          PYTHONIOENCODING: 'utf-8'
        toolCallTimeoutMs: 120000
"@
$row = ($row -replace "`r`n", "`n").TrimEnd("`n")
$managed = "$beginMarker`n$row`n$endMarker"

# --- 2. splice it into the live profile patch --------------------------------

Write-Step "Updating $patchPath"
$current = ([IO.File]::ReadAllText($patchPath)) -replace "`r`n", "`n"

if ($current -match [regex]::Escape($beginMarker)) {
    $current = [regex]::Replace($current, "(?s)" + [regex]::Escape($beginMarker) + ".*?" + [regex]::Escape($endMarker) + "\n?", '')
    Write-Info 'previous managed region removed'
}
# Recover from the earlier whole-preset override, which would otherwise replace
# the standard preset's complete child list.
if ($current -match '(?m)^- id:\s*preset-standard\s*$') {
    $current = [regex]::Replace($current, '(?ms)^- id:\s*preset-standard\s*\n.*?(?=^- id: |^- insert: |\z)', '')
    Write-Info 'stale preset-standard override removed'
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

# --- 3. verify through the probe profile ------------------------------------
#
# `--dump-config` refuses the desktop profile ("managed exclusively by the
# Electron application"), so the same managed region is composed in a probe
# profile and dumped. That proves the region is accepted, that the MCP client
# row resolves into the root list, and that the shipped preset is untouched.

Write-Step 'Verifying through the probe profile'
$probeHome = Join-Path $InstallRoot 'dsh-test-home'
$probePatchDir = Join-Path $probeHome "profiles\$ProbeProfile"
New-Item -ItemType Directory -Force -Path $probeHome | Out-Null
if (-not (Test-Path -LiteralPath $probePatchDir)) {
    Write-Info "creating probe profile '$ProbeProfile' from the shipped web template"
    Invoke-Dsh -Home $probeHome -DshArgs @('--profile', $ProbeProfile, '--from-default-profile', 'web', '--dump-config') | Out-Null
}
if (-not (Test-Path -LiteralPath $probePatchDir)) { throw "Probe profile was not created: $probePatchDir" }
$probePatch = Join-Path $probePatchDir 'cordis.patch.yml'
try {
    [IO.File]::WriteAllText($probePatch, $managed + "`n", (New-Object Text.UTF8Encoding($false)))
    $verifyText = (Invoke-Dsh -Home $probeHome -DshArgs @('--profile', $ProbeProfile, '--dump-config')) -replace "`r`n", "`n"
} finally {
    [IO.File]::WriteAllText($probePatch, "[]`n", (New-Object Text.UTF8Encoding($false)))
}

$hasRow = $verifyText -match "(?m)^- id: $rowId\s*$"
$hasClient = $verifyText -match "(?m)^\s+name: '@deepseek-ai/dsh-mcp-client'\s*$"
$hasPreset = $verifyText -match '(?m)^- id: preset-standard\s*$'
$presetHasPersona = $verifyText -match "(?m)^\s+- id: persona\s*$"
$presetHasToolFs = $verifyText -match "(?m)^\s+- id: tool-fs\s*$"
$patchWarnings = ($verifyText -split "`n") | Where-Object { $_ -match 'patch:' }

Write-Host "MCP row in root list       : $hasRow"
Write-Host "mcp-client module named    : $hasClient"
Write-Host "standard preset present    : $hasPreset"
Write-Host "preset plugins preserved   : persona=$presetHasPersona tool-fs=$presetHasToolFs"
if ($patchWarnings) { Write-Host 'Loader patch warnings:'; $patchWarnings | ForEach-Object { Write-Host "   $_" } }
if (-not ($hasRow -and $hasClient -and $hasPreset -and $presetHasPersona -and $presetHasToolFs)) {
    throw "Verification failed; restore $backup before continuing"
}
if ($patchWarnings) { throw 'Loader reported patch warnings; restore the backup before continuing' }
Write-Step 'OK'
