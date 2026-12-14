# DSH adapter installer for llm-workplace-kit
#
# Adapts the kit's Windows/Codex installer (scripts/install.ps1) to the
# DeepSeek Harness (DSH) desktop harness running on this computer.
#
# Differences from the kit installer:
#   * skills go to a DSH-discovered skill root instead of %USERPROFILE%\.codex\skills;
#   * no Codex config.toml is touched at all;
#   * the MCP registration is emitted as a DSH profile patch, not TOML;
#   * no template token is left unresolved in the installed skills.
#
# Idempotent: re-running refreshes skill files and rewrites the generated MCP
# snippet, but never duplicates the DSH profile patch entry and never touches an
# existing MemoryDB data directory.
#
# This file is deliberately pure ASCII: Windows PowerShell 5.1 reads a
# BOM-less script as ANSI, which corrupts non-ASCII literals. Pass any
# non-ASCII path through a parameter instead.

[CmdletBinding()]
param(
    [string]$InstallRoot = 'D:\LLMWorkplace',
    [string]$VaultRoot = 'D:\works\AGrav',
    [Parameter(Mandatory = $true)][string]$KitRoot,
    [string]$SkillsRoot = '',
    [string]$ProjectSkillsRoot = 'D:\works\OburecGH\.agents\skills',
    [string]$OburecGHRoot = 'D:\works\OburecGH',
    [string]$OriginalRecorderRoot = 'D:\works\windev-v3.9',
    [string]$DshHome = '',
    [string]$PythonExe = 'C:\Users\User\AppData\Local\Programs\Python\Python314\python.exe',
    [switch]$SkipPythonInstall,
    [switch]$ConfigureDsh
)

$ErrorActionPreference = 'Stop'

function Write-Step([string]$Text) { Write-Host "== $Text" }
function Write-Info([string]$Text) { Write-Host "   $Text" }

if (-not $DshHome) {
    if ($env:DSH_HOME) { $DshHome = $env:DSH_HOME } else { $DshHome = (Join-Path $env:USERPROFILE '.dsh') }
}
if (-not $SkillsRoot) {
    if ($env:DSH_AGENTS_HOME) { $SkillsRoot = Join-Path $env:DSH_AGENTS_HOME 'skills' }
    else { $SkillsRoot = Join-Path $env:USERPROFILE '.agents\skills' }
}

$InstallRoot = [IO.Path]::GetFullPath($InstallRoot)
$VaultRoot = [IO.Path]::GetFullPath($VaultRoot)
$KitRoot = [IO.Path]::GetFullPath($KitRoot)
$SkillsRoot = [IO.Path]::GetFullPath($SkillsRoot)
$memoryRoot = Join-Path $InstallRoot 'MemoryDB'
$kitSkills = Join-Path $KitRoot 'skills'
$snippetPath = Join-Path $InstallRoot 'local_memory_db.generated.toml'
$dshPatchPath = Join-Path $InstallRoot 'dsh_local_memory_db.patch.yml'

if (-not (Test-Path -LiteralPath $kitSkills)) { throw "Kit skills directory not found: $kitSkills" }

$resolvedPythonForTemplates = if (-not $SkipPythonInstall) {
    Join-Path $memoryRoot '.venv\Scripts\python.exe'
} else {
    $PythonExe
}

# ---------------------------------------------------------------- skills ----

function Expand-TemplateTokens([string]$Path) {
    $extensions = @('.md', '.py', '.json', '.toml', '.txt', '.ps1', '.bat', '.yaml')
    Get-ChildItem -LiteralPath $Path -Recurse -File | Where-Object {
        $extensions -contains $_.Extension -and $_.FullName -notmatch '[\\/](\.venv|data|model_cache|__pycache__)[\\/]'
    } | ForEach-Object {
        $text = [IO.File]::ReadAllText($_.FullName)
        $text = $text.Replace('{{AGRAV_ROOT}}', $VaultRoot)
        $text = $text.Replace('{{AGRAV_ROOT_FWD}}', $VaultRoot.Replace('\', '/'))
        $text = $text.Replace('{{MEMORYDB_ROOT}}', $memoryRoot)
        $text = $text.Replace('{{OBURECGH_ROOT}}', $OburecGHRoot)
        $text = $text.Replace('{{ORIGINAL_RECORDER_ROOT}}', $OriginalRecorderRoot)
        $text = $text.Replace('{{PYTHON_EXE}}', $resolvedPythonForTemplates)
        [IO.File]::WriteAllText($_.FullName, $text, (New-Object Text.UTF8Encoding($false)))
    }
}

Write-Step 'Installing skills'
Write-Info "kit:     $kitSkills"
Write-Info "harness: $SkillsRoot (DSH user skill root, rank 500)"
$installedSkills = @()
Get-ChildItem -LiteralPath $kitSkills -Directory | ForEach-Object {
    $name = $_.Name
    $destination = Join-Path $SkillsRoot $name
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    Copy-Item -Path (Join-Path $_.FullName '*') -Destination $destination -Recurse -Force
    Expand-TemplateTokens $destination
    $installedSkills += $name
    Write-Info "skill: $name"
}

# A project-scoped copy makes the same catalog available when the harness runs
# against this project root; it is optional and skipped when empty.
if ($ProjectSkillsRoot) {
    $projectSkillsRoot = [IO.Path]::GetFullPath($ProjectSkillsRoot)
    Write-Step 'Installing project-scoped skill copy'
    Write-Info "harness: $projectSkillsRoot (DSH project skill root, rank 200)"
    foreach ($name in $installedSkills) {
        $destination = Join-Path $projectSkillsRoot $name
        New-Item -ItemType Directory -Force -Path $destination | Out-Null
        Copy-Item -Path (Join-Path (Join-Path $kitSkills $name) '*') -Destination $destination -Recurse -Force
        Expand-TemplateTokens $destination
    }
    Write-Info "copied: $($installedSkills.Count) skills"
}

# --------------------------------------------------------------- memorydb ----

Write-Step 'Installing MemoryDB runtime'
New-Item -ItemType Directory -Force -Path $memoryRoot | Out-Null
Copy-Item -Path (Join-Path $KitRoot 'memorydb\*') -Destination $memoryRoot -Recurse -Force
Expand-TemplateTokens $memoryRoot
Write-Info "runtime: $memoryRoot"

$venvPython = Join-Path $memoryRoot '.venv\Scripts\python.exe'
if (-not $SkipPythonInstall) {
    if (-not (Test-Path -LiteralPath $venvPython)) {
        Write-Info "creating venv with $PythonExe"
        & $PythonExe -m venv (Join-Path $memoryRoot '.venv')
        if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment creation failed.' }
    } else {
        Write-Info 'venv already present; reusing it'
    }
    Write-Info 'installing requirements (idempotent)'
    & $venvPython -m pip install --disable-pip-version-check -r (Join-Path $memoryRoot 'requirements.txt') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'MemoryDB dependency installation failed.' }
}

$pythonResolved = if (Test-Path -LiteralPath $venvPython) {
    [IO.Path]::GetFullPath($venvPython)
} else {
    (Get-Command $PythonExe -ErrorAction Stop).Source
}

# ------------------------------------------------------------ mcp config ----

Write-Step 'Generating MCP registration artifacts'
$mainPath = Join-Path $memoryRoot 'src\main.py'
$envPairs = [ordered]@{
    PYTHONPATH = $memoryRoot
    AGRAV_ROOT = $VaultRoot
    ORIGINAL_RECORDER_ROOT = $OriginalRecorderRoot
}

$snippet = New-Object System.Text.StringBuilder
[void]$snippet.AppendLine('[mcp_servers.local_memory_db]')
[void]$snippet.AppendLine("command = '$pythonResolved'")
[void]$snippet.AppendLine("args = ['$mainPath']")
[void]$snippet.AppendLine('startup_timeout_sec = 120')
[void]$snippet.AppendLine('')
[void]$snippet.AppendLine('[mcp_servers.local_memory_db.env]')
foreach ($key in $envPairs.Keys) { [void]$snippet.AppendLine("$key = '$($envPairs[$key])'") }
[IO.File]::WriteAllText($snippetPath, $snippet.ToString(), (New-Object Text.UTF8Encoding($false)))
Write-Info "codex-style snippet (reference only): $snippetPath"

# The DSH registration is a profile patch row, not TOML. It is written as a
# sidecar file so this installer never edits the live profile in place; the
# companion script register-mcp-dsh.ps1 splices it into the profile patch.
# `insert` with no id appends the row on the HOST plane, where the tools
# registry merges it into every agent's scope chain.
$patch = @"
# Generated by the llm-workplace-kit DSH adapter.
# Register the local MemoryDB stdio MCP server on the DSH host plane.
- insert:
    - id: mcp-local-memory-db
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: local_memory_db
        transport: stdio
        command: '$pythonResolved'
        args:
          - '$mainPath'
        env:
          PYTHONPATH: '$memoryRoot'
          AGRAV_ROOT: '$VaultRoot'
          ORIGINAL_RECORDER_ROOT: '$OriginalRecorderRoot'
          PYTHONIOENCODING: 'utf-8'
        toolCallTimeoutMs: 120000
"@
[IO.File]::WriteAllText($dshPatchPath, $patch, (New-Object Text.UTF8Encoding($false)))
Write-Info "DSH profile patch: $dshPatchPath"

if ($ConfigureDsh) {
    $profileDir = Join-Path $DshHome 'profiles\desktop'
    $patchPath = Join-Path $profileDir 'cordis.patch.yml'
    if (-not (Test-Path -LiteralPath $profileDir)) { throw "DSH profile directory not found: $profileDir" }
    if (-not (Test-Path -LiteralPath $patchPath)) { throw "DSH profile patch not found: $patchPath" }

    $backup = "$patchPath.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
    Copy-Item -LiteralPath $patchPath -Destination $backup -Force
    Write-Info "backup: $backup"

    $current = [IO.File]::ReadAllText($patchPath)
    if ($current -match '(?m)^\s*-\s*id:\s*mcp-local-memory-db\s*$') {
        Write-Info 'profile patch already registers mcp-local-memory-db; leaving it unchanged'
    } else {
        if (-not $current.EndsWith("`n")) { $current += [Environment]::NewLine }
        $current += $patch.Trim() + [Environment]::NewLine
        [IO.File]::WriteAllText($patchPath, $current, (New-Object Text.UTF8Encoding($false)))
        Write-Info "appended registration to $patchPath"
    }
}

Write-Step 'Done'
Write-Host "Skills (user):    $SkillsRoot"
if ($ProjectSkillsRoot) { Write-Host "Skills (project): $([IO.Path]::GetFullPath($ProjectSkillsRoot))" }
Write-Host "MemoryDB:         $memoryRoot"
Write-Host "Python:           $pythonResolved"
Write-Host "Vault (AGRAV):    $VaultRoot"
Write-Host "MCP snippet:      $snippetPath"
Write-Host "DSH patch:        $dshPatchPath"
