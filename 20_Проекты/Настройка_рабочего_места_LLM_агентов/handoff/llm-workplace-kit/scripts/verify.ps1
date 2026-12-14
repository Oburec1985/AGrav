[CmdletBinding()]
param(
    [string]$InstallRoot = "$env:USERPROFILE\llm-workplace",
    [string]$TargetCodexHome = "$env:USERPROFILE\.codex",
    [switch]$FullLaunch
)

$ErrorActionPreference = 'Stop'
$failures = [Collections.Generic.List[string]]::new()
$required = @((Get-ChildItem -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'skills') -Directory).Name)

foreach ($skill in $required) {
    $skillFile = Join-Path $TargetCodexHome "skills\$skill\SKILL.md"
    if (-not (Test-Path -LiteralPath $skillFile)) { $failures.Add("Missing skill: $skillFile") }
}

$memoryRoot = Join-Path $InstallRoot 'MemoryDB'
$mainPath = Join-Path $memoryRoot 'src\main.py'
$requirements = Join-Path $memoryRoot 'requirements.txt'
if (-not (Test-Path -LiteralPath $mainPath)) { $failures.Add("Missing MemoryDB entry point: $mainPath") }
if (-not (Test-Path -LiteralPath $requirements)) { $failures.Add("Missing requirements: $requirements") }

$unresolved = Get-ChildItem -LiteralPath $TargetCodexHome, $memoryRoot -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notlike "*$([IO.Path]::DirectorySeparatorChar).venv$([IO.Path]::DirectorySeparatorChar)*" } |
    Where-Object { $_.Extension -in @('.md', '.py', '.json', '.toml', '.txt', '.ps1', '.bat') } |
    Select-String -Pattern '\{\{[A-Z0-9_]+\}\}' -List
if ($unresolved) { $failures.Add("Unresolved template tokens: $($unresolved.Path -join ', ')") }

$venvPython = Join-Path $memoryRoot '.venv\Scripts\python.exe'
if (Test-Path -LiteralPath $venvPython) {
    & $venvPython -c "import fastembed, qdrant_client, mcp, pydantic; print('MemoryDB Python imports: OK')"
    if ($LASTEXITCODE -ne 0) { $failures.Add('MemoryDB Python import test failed') }
} else {
    $failures.Add('MemoryDB .venv is absent; Python runtime cannot be verified.')
}

$snippetPath = Join-Path $InstallRoot 'local_memory_db.generated.toml'
if (-not (Test-Path -LiteralPath $snippetPath)) { $failures.Add("Missing generated MCP config: $snippetPath") }
if ($FullLaunch -and $failures.Count -eq 0) {
    & $venvPython (Join-Path $PSScriptRoot 'smoke_mcp.py') $InstallRoot
    if ($LASTEXITCODE -ne 0) { $failures.Add('MemoryDB full MCP launch test failed.') }
}

if ($failures.Count -gt 0) {
    $failures | ForEach-Object { Write-Error $_ }
    exit 1
}

Write-Host 'LLM workplace verification: OK'
exit 0
