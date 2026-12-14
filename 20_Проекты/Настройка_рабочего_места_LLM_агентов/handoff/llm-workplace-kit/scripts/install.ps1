[CmdletBinding()]
param(
    [string]$InstallRoot = "$env:USERPROFILE\llm-workplace",
    [string]$TargetCodexHome = "$env:USERPROFILE\.codex",
    [string]$VaultRoot = "",
    [string]$OburecGHRoot = "",
    [string]$OriginalRecorderRoot = "",
    [string]$PythonExe = "python",
    [switch]$SkipPythonInstall,
    [switch]$ConfigureCodex
)

$ErrorActionPreference = 'Stop'
$kitRoot = Split-Path -Parent $PSScriptRoot
$InstallRoot = [IO.Path]::GetFullPath($InstallRoot)
$TargetCodexHome = [IO.Path]::GetFullPath($TargetCodexHome)
if (-not $VaultRoot) { $VaultRoot = Join-Path $InstallRoot 'AGrav' }
$VaultRoot = [IO.Path]::GetFullPath($VaultRoot)
$memoryRoot = Join-Path $InstallRoot 'MemoryDB'
$skillsTarget = Join-Path $TargetCodexHome 'skills'

function Expand-TemplateTokens([string]$Path) {
    $extensions = @('.md', '.py', '.json', '.toml', '.txt', '.ps1', '.bat')
    Get-ChildItem -LiteralPath $Path -Recurse -File | Where-Object {
        $_.Extension -in $extensions -and $_.FullName -notmatch '[\\/](\.venv|data|model_cache|__pycache__)[\\/]'
    } | ForEach-Object {
        $text = [IO.File]::ReadAllText($_.FullName)
        $text = $text.Replace('{{AGRAV_ROOT}}', $VaultRoot)
        $text = $text.Replace('{{AGRAV_ROOT_FWD}}', $VaultRoot.Replace('\', '/'))
        $text = $text.Replace('{{MEMORYDB_ROOT}}', $memoryRoot)
        $text = $text.Replace('{{OBURECGH_ROOT}}', $OburecGHRoot)
        $text = $text.Replace('{{ORIGINAL_RECORDER_ROOT}}', $OriginalRecorderRoot)
        $text = $text.Replace('{{PYTHON_EXE}}', $pythonResolvedForTemplates)
        [IO.File]::WriteAllText($_.FullName, $text, [Text.UTF8Encoding]::new($false))
    }
}

New-Item -ItemType Directory -Force -Path $InstallRoot, $skillsTarget, $VaultRoot | Out-Null
foreach ($folder in @('00_Система', '10_Работа', '10_Теория_и_Методы', '15_Дом', '20_Проекты', '30_Библиотека')) {
    New-Item -ItemType Directory -Force -Path (Join-Path $VaultRoot $folder) | Out-Null
}
$systemRoot = Join-Path $VaultRoot '00_Система'
$newNotes = [Collections.Generic.List[string]]::new()
foreach ($relativeNote in @('README_AI.md', '00_Система/Оглавление.md', '00_Система/Скиллы_ИИ.md', '00_Система/Глобальный_индекс_работ.md', '00_Система/Relationships.md', '00_Система/Код_Стандарты.md', '20_Проекты/Цех_Проектов.md', '90_Архив/История_изменений.md')) {
    $notePath = Join-Path $VaultRoot $relativeNote
    $name = [IO.Path]::GetFileNameWithoutExtension($notePath)
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $notePath) | Out-Null
    if (-not (Test-Path -LiteralPath $notePath)) {
        $newNotes.Add($relativeNote)
        $note = "# $name`n`nБаза знаний рабочего места LLM. Корень: $VaultRoot.`n`nСкиллы: [[Скиллы_ИИ]]. Проекты: [[Цех_Проектов]]. Индекс: [[Глобальный_индекс_работ]].`n"
        [IO.File]::WriteAllText($notePath, $note, [Text.UTF8Encoding]::new($false))
    }
}
if ($newNotes.Contains('README_AI.md')) {
    $entryGuide = @'
# Рабочее место LLM

1. Прочитайте [[00_Система/Оглавление]] и [[00_Система/Скиллы_ИИ]], выберите применимые правила.
2. Найдите тему в [[00_Система/Глобальный_индекс_работ]] и проект в [[20_Проекты/Цех_Проектов]].
3. Прочитайте правила проекта, выполните задачу, подтвердите результат проверкой. Для длинного поиска используйте rlm-search; для командной разработки — dreamteam и pogonyala.
4. Запишите проверенные выводы в проектный журнал, индекс и [[90_Архив/История_изменений]]; синхронизируйте MemoryDB после обновления заметок.
'@
    [IO.File]::WriteAllText((Join-Path $VaultRoot 'README_AI.md'), $entryGuide, [Text.UTF8Encoding]::new($false))
}
$skillRows = [Collections.Generic.List[string]]::new()
$skillRows.Add('# Скиллы ИИ')
$skillRows.Add('')
$skillRows.Add('| Скилл | Когда применять |')
$skillRows.Add('| --- | --- |')

$pythonResolvedForTemplates = if (-not $SkipPythonInstall) {
    Join-Path $memoryRoot '.venv\Scripts\python.exe'
} elseif (Get-Command $PythonExe -ErrorAction SilentlyContinue) {
    (Get-Command $PythonExe).Source
} else {
    $PythonExe
}

Get-ChildItem -LiteralPath (Join-Path $kitRoot 'skills') -Directory | ForEach-Object {
    $destination = Join-Path $skillsTarget $_.Name
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    Copy-Item -Path (Join-Path $_.FullName '*') -Destination $destination -Recurse -Force
    Expand-TemplateTokens $destination
    $vaultSkill = Join-Path (Join-Path $systemRoot 'skills') $_.Name
    New-Item -ItemType Directory -Force -Path $vaultSkill | Out-Null
    Copy-Item -Path (Join-Path $destination '*') -Destination $vaultSkill -Recurse -Force
    $skillText = [IO.File]::ReadAllText((Join-Path $destination 'SKILL.md'))
    $description = [regex]::Match($skillText, '(?m)^description:\s*(.+)$').Groups[1].Value.Trim().Replace('|', '\|')
    $skillRows.Add("| [$($_.Name)](skills/$($_.Name)/SKILL.md) | $description |")
}
if ($newNotes.Contains('00_Система/Скиллы_ИИ.md')) {
    [IO.File]::WriteAllLines((Join-Path $systemRoot 'Скиллы_ИИ.md'), $skillRows, [Text.UTF8Encoding]::new($false))
}

New-Item -ItemType Directory -Force -Path $memoryRoot | Out-Null
Copy-Item -Path (Join-Path $kitRoot 'memorydb\*') -Destination $memoryRoot -Recurse -Force
Expand-TemplateTokens $memoryRoot

$pythonCommand = $PythonExe
if (-not $SkipPythonInstall) {
    & $PythonExe -m venv (Join-Path $memoryRoot '.venv')
    if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment creation failed.' }
    $pythonCommand = Join-Path $memoryRoot '.venv\Scripts\python.exe'
    & $pythonCommand -m pip install --disable-pip-version-check -r (Join-Path $memoryRoot 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'MemoryDB dependency installation failed.' }
}

$pythonResolved = if (Test-Path -LiteralPath $pythonCommand) {
    [IO.Path]::GetFullPath($pythonCommand)
} else {
    (Get-Command $pythonCommand -ErrorAction Stop).Source
}
$mainPath = Join-Path $memoryRoot 'src\main.py'
$escapedPython = $pythonResolved.Replace("'", "''")
$escapedMain = $mainPath.Replace("'", "''")
$escapedMemory = $memoryRoot.Replace("'", "''")
$escapedOriginal = $OriginalRecorderRoot.Replace("'", "''")
$snippet = @"
[mcp_servers.local_memory_db]
command = '$escapedPython'
args = ['$escapedMain']
startup_timeout_sec = 120

[mcp_servers.local_memory_db.env]
PYTHONPATH = '$escapedMemory'
AGRAV_ROOT = '$($VaultRoot.Replace("'", "''"))'
ORIGINAL_RECORDER_ROOT = '$escapedOriginal'
"@
$snippetPath = Join-Path $InstallRoot 'local_memory_db.generated.toml'
[IO.File]::WriteAllText($snippetPath, $snippet.Trim() + [Environment]::NewLine, [Text.UTF8Encoding]::new($false))

if ($ConfigureCodex) {
    $configPath = Join-Path $TargetCodexHome 'config.toml'
    $current = if (Test-Path -LiteralPath $configPath) { [IO.File]::ReadAllText($configPath) } else { '' }
    if ($current -notmatch '(?m)^\[mcp_servers\.local_memory_db\]\s*$') {
        if ($current -and -not $current.EndsWith([Environment]::NewLine)) { $current += [Environment]::NewLine }
        $current += [Environment]::NewLine + $snippet.Trim() + [Environment]::NewLine
        [IO.File]::WriteAllText($configPath, $current, [Text.UTF8Encoding]::new($false))
    } else {
        Write-Warning "config.toml already contains local_memory_db; use $snippetPath to compare paths."
    }
}

Write-Host "Installed skills: $skillsTarget"
Write-Host "Installed MemoryDB: $memoryRoot"
Write-Host "Generated MCP config: $snippetPath"
Write-Host 'Restart Codex after changing config.toml.'
