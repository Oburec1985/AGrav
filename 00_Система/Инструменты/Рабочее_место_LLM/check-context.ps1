# Audit the three-layer context chain of the LLM workplace.
#
#   layer 1 - AGrav vault  : the "state of work" page, the global work index,
#                            the project registry and the per-project cards;
#   layer 2 - project logs : the iteration journal of every project (they live
#                            inside the repositories, not in the vault);
#   layer 3 - MemoryDB     : durable facts, tagged project:<name>, reachable by
#                            semantic search from any chat.
#
# The chain is intact only when all three know the same project and the links
# between them resolve. This script reports every break it can prove and never
# writes to the vault or to MemoryDB: it only reads and writes its own report.
#
# THIS FILE MUST STAY PURE ASCII. Windows PowerShell 5.1 decodes a BOM-less
# script with the ANSI codepage, so a single cyrillic literal or typographic dash
# in the source becomes mojibake and breaks the parser. Every non-ASCII string is
# declared as a \uXXXX escape and decoded at runtime through Decode-Escaped, and
# every external file is read as explicit UTF-8.

[CmdletBinding()]
param(
    [string]$VaultRoot = 'D:\works\AGrav',
    [string[]]$ProjectRoots = @('D:\works\OburecGH', 'D:\works\AGrav', 'D:\works\clients'),
    [string]$MemoryDbRoot = 'D:\LLMWorkplace\MemoryDB',
    [string]$ReportPath = '',
    [int]$StaleDays = 14
)

$ErrorActionPreference = 'Stop'
$utf8 = New-Object Text.UTF8Encoding($false)

function Write-Step([string]$Text) { Write-Host "== $Text" }
function Write-Info([string]$Text) { Write-Host "   $Text" }
function Write-Warn([string]$Text) { Write-Host "!! $Text" }

function Read-Utf8 {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    return [IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8)
}

# Decode a "\uXXXX\uXXXX..." escaped string into real characters.
function Decode-Escaped {
    param([string]$Value)
    $builder = New-Object System.Text.StringBuilder
    $i = 0
    while ($i -lt $Value.Length) {
        if ($Value[$i] -eq '\' -and ($i + 5) -lt $Value.Length -and $Value[$i + 1] -eq 'u') {
            $code = [Convert]::ToInt32($Value.Substring($i + 2, 4), 16)
            [void]$builder.Append([char]$code)
            $i += 6
        } else {
            [void]$builder.Append($Value[$i])
            $i++
        }
    }
    return $builder.ToString()
}

# Names and report labels, kept as escapes so this source file stays ASCII.
$systemDirName   = Decode-Escaped '00_\u0421\u0438\u0441\u0442\u0435\u043c\u0430'
$projectsDirName = Decode-Escaped '20_\u041f\u0440\u043e\u0435\u043a\u0442\u044b'
$archiveDirName  = Decode-Escaped '90_\u0410\u0440\u0445\u0438\u0432'
$toolsDirName    = Decode-Escaped '\u0418\u043d\u0441\u0442\u0440\u0443\u043c\u0435\u043d\u0442\u044b'
$workplaceDirName = Decode-Escaped '\u0420\u0430\u0431\u043e\u0447\u0435\u0435_\u043c\u0435\u0441\u0442\u043e_LLM'
$statePageName   = Decode-Escaped '\u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435_\u0440\u0430\u0431\u043e\u0442.md'
$indexFileName   = Decode-Escaped '\u0413\u043b\u043e\u0431\u0430\u043b\u044c\u043d\u044b\u0439_\u0438\u043d\u0434\u0435\u043a\u0441_\u0440\u0430\u0431\u043e\u0442.md'
$registryFileName = Decode-Escaped '\u0426\u0435\u0445_\u041f\u0440\u043e\u0435\u043a\u0442\u043e\u0432.md'
$historyFileName = Decode-Escaped '\u0418\u0441\u0442\u043e\u0440\u0438\u044f_\u0438\u0437\u043c\u0435\u043d\u0435\u043d\u0438\u0439.md'
$stateWord       = Decode-Escaped '\u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435'

if (-not $ReportPath) {
    $ReportPath = Join-Path $VaultRoot (Join-Path $systemDirName (Join-Path $toolsDirName (Join-Path $workplaceDirName 'context-audit.md')))
}

# Report labels.
$L = @{
    title        = Decode-Escaped '\u0410\u0443\u0434\u0438\u0442 \u0441\u0432\u044f\u0437\u043d\u043e\u0441\u0442\u0438 \u043a\u043e\u043d\u0442\u0435\u043a\u0441\u0442\u0430'
    generated    = Decode-Escaped '\u0421\u0444\u043e\u0440\u043c\u0438\u0440\u043e\u0432\u0430\u043d: '
    vault        = Decode-Escaped ' \u00b7 vault: `'
    purpose      = Decode-Escaped '\u041f\u0440\u043e\u0432\u0435\u0440\u044f\u0435\u0442 \u0442\u0440\u0438 \u0441\u043b\u043e\u044f: AGrav (\u0442\u043e\u0447\u043a\u0438 \u0432\u0445\u043e\u0434\u0430 \u0438 \u0441\u0441\u044b\u043b\u043a\u0438), \u0436\u0443\u0440\u043d\u0430\u043b\u044b \u043f\u0440\u043e\u0435\u043a\u0442\u043e\u0432, \u0444\u0430\u043a\u0442\u044b MemoryDB. \u0422\u043e\u043b\u044c\u043a\u043e \u0447\u0438\u0442\u0430\u0435\u0442, \u043d\u0438\u0447\u0435\u0433\u043e \u043d\u0435 \u043c\u0435\u043d\u044f\u0435\u0442.'
    summary      = Decode-Escaped '## \u0421\u0432\u043e\u0434\u043a\u0430'
    indicator    = Decode-Escaped '\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c'
    value        = Decode-Escaped '\u0417\u043d\u0430\u0447\u0435\u043d\u0438\u0435'
    fJournals    = Decode-Escaped '\u041d\u0430\u0439\u0434\u0435\u043d\u043e \u0436\u0443\u0440\u043d\u0430\u043b\u043e\u0432'
    fFacts       = Decode-Escaped '\u0424\u0430\u043a\u0442\u043e\u0432 \u0432 MemoryDB'
    fState       = Decode-Escaped '\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 \u00ab\u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0435 \u0440\u0430\u0431\u043e\u0442\u00bb'
    fStateNew    = Decode-Escaped '\u041d\u043e\u0432\u0435\u0439\u0448\u0430\u044f \u0434\u0430\u0442\u0430 \u0432 \u00ab\u0421\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u0438\u00bb'
    fIndexNew    = Decode-Escaped '\u041d\u043e\u0432\u0435\u0439\u0448\u0430\u044f \u0434\u0430\u0442\u0430 \u0432 \u0438\u043d\u0434\u0435\u043a\u0441\u0435'
    fHistNew     = Decode-Escaped '\u041d\u043e\u0432\u0435\u0439\u0448\u0430\u044f \u0434\u0430\u0442\u0430 \u0432 \u0438\u0441\u0442\u043e\u0440\u0438\u0438'
    fJourNew     = Decode-Escaped '\u041d\u043e\u0432\u0435\u0439\u0448\u0430\u044f \u0437\u0430\u043f\u0438\u0441\u044c \u0432 \u0436\u0443\u0440\u043d\u0430\u043b\u0430\u0445'
    fUnref       = Decode-Escaped '\u041f\u0440\u043e\u0435\u043a\u0442\u043e\u0432 \u0431\u0435\u0437 \u0443\u043f\u043e\u043c\u0438\u043d\u0430\u043d\u0438\u044f \u0432 vault'
    fLinks       = Decode-Escaped '\u0411\u0438\u0442\u044b\u0445 \u0441\u0441\u044b\u043b\u043e\u043a'
    fFindings    = Decode-Escaped '\u0417\u0430\u043c\u0435\u0447\u0430\u043d\u0438\u0439 \u0432\u0441\u0435\u0433\u043e'
    fBlocking    = Decode-Escaped '\u0418\u0437 \u043d\u0438\u0445 \u0440\u0430\u0437\u0440\u044b\u0432\u043e\u0432 \u0446\u0435\u043f\u043e\u0447\u043a\u0438'
    yes          = Decode-Escaped '\u0435\u0441\u0442\u044c'
    no           = Decode-Escaped '\u041d\u0415\u0422'
    journalsHdr  = Decode-Escaped '## \u0416\u0443\u0440\u043d\u0430\u043b\u044b \u043f\u0440\u043e\u0435\u043a\u0442\u043e\u0432'
    colProject   = Decode-Escaped '\u041f\u0440\u043e\u0435\u043a\u0442'
    colFile      = Decode-Escaped '\u0424\u0430\u0439\u043b'
    colSize      = Decode-Escaped '\u0420\u0430\u0437\u043c\u0435\u0440'
    colModified  = Decode-Escaped '\u0418\u0437\u043c\u0435\u043d\u0451\u043d'
    colNewest    = Decode-Escaped '\u041d\u043e\u0432\u0435\u0439\u0448\u0430\u044f \u0437\u0430\u043f\u0438\u0441\u044c'
    findingsHdr  = Decode-Escaped '## \u0417\u0430\u043c\u0435\u0447\u0430\u043d\u0438\u044f'
    noBreaks     = Decode-Escaped '\u0420\u0430\u0437\u0440\u044b\u0432\u043e\u0432 \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u043e.'
    dash         = Decode-Escaped ' \u2014 '
}

$findings = New-Object System.Collections.Generic.List[object]
function Add-Finding {
    param([string]$Kind, [string]$Object, [string]$Detail)
    $findings.Add([pscustomobject]@{ kind = $Kind; object = $Object; detail = $Detail })
}

# ---------------------------------------------------------- 1. project logs ----

Write-Step 'Discovering project journals'
$journalNames = @('iteration-log.md', 'notes_last_state.md', 'plan.md')
$journals = @()
foreach ($root in $ProjectRoots) {
    if (-not (Test-Path -LiteralPath $root)) { continue }
    $journals += Get-ChildItem -LiteralPath $root -Recurse -File -ErrorAction SilentlyContinue |
        Where-Object {
            $journalNames -contains $_.Name -and
            $_.FullName -notmatch '\\(\.git|node_modules|\.codex-stage|\.codex-tmp|\.venv|__pycache__|\.opencode)\\' -and
            # Scratch and third-party checkouts are not this workplace's journals:
            # a cloned repository ships its own plan.md files and they would be
            # counted as unreferenced projects forever.
            $_.FullName -notmatch '\\(temp|scratch|Temp)\\' -and
            # A plan.md is a journal only inside a cached project folder; anywhere
            # else it is planning documentation, which carries no dated history.
            ($_.Name -ne 'plan.md' -or $_.Directory.Name -eq 'cach') -and
            $_.Length -lt 6MB
        }
}

$journalRows = New-Object System.Collections.Generic.List[object]
foreach ($file in $journals) {
    $text = Read-Utf8 -Path $file.FullName
    $newest = ''
    if ($text) {
        $match = [regex]::Matches($text, '(?m)^##\s+(20\d{2}-\d{2}-\d{2})(?:\s+(\d{2}:\d{2}))?\s*[\p{Pd}]?\s*(.*)$')
        if ($match.Count -gt 0) {
            $dates = @($match | ForEach-Object { $_.Groups[1].Value } | Sort-Object)
            $last = $dates[-1]
            $entry = @($match | Where-Object { $_.Groups[1].Value -eq $last })[-1]
            $newest = ($last + ' ' + $entry.Groups[3].Value.Trim()).Trim()
        }
    }
    $ageDays = [math]::Round(((Get-Date) - $file.LastWriteTime).TotalDays, 1)
    $project = if ($file.Directory.Name -eq 'cach') { $file.Directory.Parent.Name } else { $file.Directory.Name }
    $journalRows.Add([pscustomobject]@{
            path     = $file.FullName
            name     = $file.Name
            sizeKB   = [math]::Round($file.Length / 1KB, 1)
            modified = $file.LastWriteTime.ToString('yyyy-MM-dd HH:mm')
            ageDays  = $ageDays
            newest   = $newest
            project  = $project
        })
}
$journalRows = @($journalRows | Sort-Object -Property newest -Descending)
Write-Info ('journals found: ' + $journalRows.Count)

# ------------------------------------------------------------- 2. vault side ----

Write-Step 'Reading the vault entry points'
$statePath    = Join-Path $VaultRoot (Join-Path $systemDirName $statePageName)
$indexPath    = Join-Path $VaultRoot (Join-Path $systemDirName $indexFileName)
$registryPath = Join-Path $VaultRoot (Join-Path $projectsDirName $registryFileName)
$readmePath   = Join-Path $VaultRoot 'README_AI.md'
$historyPath  = Join-Path $VaultRoot (Join-Path $archiveDirName $historyFileName)

$stateText    = Read-Utf8 -Path $statePath
$indexText    = Read-Utf8 -Path $indexPath
$registryText = Read-Utf8 -Path $registryPath
$readmeText   = Read-Utf8 -Path $readmePath
$historyText  = Read-Utf8 -Path $historyPath

if ($null -eq $stateText) {
    Add-Finding -Kind 'missing-file' -Object $statePageName -Detail 'no single "what was last" page'
    Write-Warn ($statePageName + ' is missing - there is no single newest-work page')
}
if ($null -eq $indexText) { Add-Finding -Kind 'missing-file' -Object $indexFileName -Detail 'global work index missing' }
if ($null -eq $registryText) { Add-Finding -Kind 'missing-file' -Object $registryFileName -Detail 'project registry missing' }
if ($null -ne $readmeText -and $readmeText -notmatch $stateWord) {
    Add-Finding -Kind 'routing' -Object 'README_AI.md' -Detail 'does not route to the state-of-work page'
}

function Get-NewestDate {
    param([string]$Text)
    if (-not $Text) { return '' }
    $dates = @([regex]::Matches($Text, '\b(20\d{2}-\d{2}-\d{2})\b') | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique)
    if ($dates.Count -eq 0) { return '' }
    return $dates[-1]
}
$indexNewest   = Get-NewestDate -Text $indexText
$historyNewest = Get-NewestDate -Text $historyText
$stateNewest   = Get-NewestDate -Text $stateText
$newestJournalDate = ''
foreach ($row in $journalRows) {
    if ($row.newest) {
        $date = $row.newest.Substring(0, 10)
        if ($date -gt $newestJournalDate) { $newestJournalDate = $date }
    }
}
Write-Info ('newest date: state=' + $stateNewest + ' index=' + $indexNewest + ' history=' + $historyNewest + ' journals=' + $newestJournalDate)

foreach ($pair in @(
        @{ newest = $stateNewest; label = $statePageName },
        @{ newest = $indexNewest; label = $indexFileName },
        @{ newest = $historyNewest; label = $historyFileName }
    )) {
    if ($newestJournalDate -and $pair.newest -and $newestJournalDate -gt $pair.newest) {
        Add-Finding -Kind 'stale-layer' -Object $pair.label -Detail ('newest journal entry ' + $newestJournalDate + ' is newer than ' + $pair.newest)
    }
}

Write-Step 'Checking links'
$linkFiles = @($statePath, $indexPath, $registryPath, $readmePath) | Where-Object { Test-Path -LiteralPath $_ }
$badLinks = 0
foreach ($file in $linkFiles) {
    $text = Read-Utf8 -Path $file
    $base = Split-Path -Parent $file
    foreach ($m in [regex]::Matches($text, '\[[^\]]*\]\((\.{1,2}/[^)\s]+|[^)\s:]+\.md)(#[^)]*)?\)')) {
        $target = $m.Groups[1].Value
        if ($target -match '^(https?|codex):') { continue }
        $candidate = [IO.Path]::GetFullPath((Join-Path $base $target))
        if (-not (Test-Path -LiteralPath $candidate)) {
            $badLinks++
            Add-Finding -Kind 'broken-link' -Object (Split-Path -Leaf $file) -Detail $target
        }
    }
}
Write-Info ('broken links: ' + $badLinks)

$unreferenced = @()
foreach ($row in $journalRows) {
    $project = $row.project
    $mentioned = ($indexText -and $indexText -match [regex]::Escape($project)) -or
        ($registryText -and $registryText -match [regex]::Escape($project)) -or
        ($stateText -and $stateText -match [regex]::Escape($project))
    if (-not $mentioned) {
        $unreferenced += $row
        Add-Finding -Kind 'unreferenced-project' -Object $project -Detail $row.path
    }
}
Write-Info ('journals not referenced by the vault: ' + $unreferenced.Count)

# A plan.md without a single dated entry is a planning artifact, not a work
# journal: it cannot carry context and must not be reported as a broken chain.
$workJournals = @($journalRows | Where-Object { $_.newest })

foreach ($row in $workJournals) {
    if ($row.ageDays -gt $StaleDays) {
        Add-Finding -Kind 'stale-journal' -Object $row.project -Detail ($row.path + ' (modified ' + $row.modified + ', age ' + $row.ageDays + ' d)')
    }
}
foreach ($row in $journalRows) {
    if ($row.name -eq 'notes_last_state.md' -and $row.sizeKB -gt 200) {
        Add-Finding -Kind 'oversized-state' -Object $row.project -Detail ($row.path + ' is ' + $row.sizeKB + ' KB - archive, not a short state')
    }
}

# ----------------------------------------------------------- 3. MemoryDB side ----

Write-Step 'Reading MemoryDB facts'
$facts = @()
$factError = ''
$recordsDir = Join-Path $MemoryDbRoot 'data\records'
if (-not (Test-Path -LiteralPath $recordsDir)) {
    $factError = 'records directory missing: ' + $recordsDir
} else {
    foreach ($file in Get-ChildItem -LiteralPath $recordsDir -File -Filter '*.json') {
        try {
            $json = Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
            $facts += [pscustomobject]@{
                id      = $json.id
                tags    = @($json.tags)
                project = $json.project_context
                created = $json.created_at
            }
        } catch { $factError = $_.Exception.Message }
    }
}
if ($factError) { Add-Finding -Kind 'memory-unreadable' -Object 'MemoryDB' -Detail $factError }
Write-Info ('facts: ' + $facts.Count)

# Project directory names are not always the MemoryDB tag: a journal may sit in
# a folder whose tag uses a different spelling. This map records those aliases,
# so the audit matches what the logging contract actually wrote.
$projectTagAlias = @{}
$projectTagAlias[(Decode-Escaped '\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0430 WOL')] = @('project:' + (Decode-Escaped '\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0430-WOL'))
$projectTagAlias[(Decode-Escaped '\u043a\u0430\u043b\u044c\u043a\u0443\u043b\u044f\u0442\u043e\u0440')] = @('project:' + (Decode-Escaped '\u043a\u0430\u043b\u044c\u043a\u0443\u043b\u044f\u0442\u043e\u0440-\u0442\u0435\u043d\u0437\u043e'))
$projectTags = @($facts | ForEach-Object { $_.tags } | Where-Object { $_ -match '^project:' } | Sort-Object -Unique)
foreach ($row in $workJournals) {
    $project = $row.project
    $aliases = if ($projectTagAlias.ContainsKey($project)) { $projectTagAlias[$project] } else { @('project:' + $project) }
    $tagHit = $projectTags | Where-Object { $tag = $_; @($aliases | Where-Object { $tag -eq $_ }).Count -gt 0 }
    $ctxHit = $facts | Where-Object { $_.project -and $_.project -match [regex]::Escape(($project -replace '\s+', ' ').Trim()) }
    if (-not $tagHit -and -not $ctxHit) {
        Add-Finding -Kind 'no-memory-project' -Object $project -Detail ('no fact tagged ' + ($aliases -join ' or ') + ' or matching project_context')
    }
}

# ---------------------------------------------------------------- the report ----

$newestJournal = ''
foreach ($row in $journalRows) { if ($row.newest) { $newestJournal = $row.newest; break } }
# A quiet journal on a finished side project is normal. Only these kinds are a
# broken chain; the rest is reported as information.
$blockingKinds = @('broken-link', 'missing-file', 'routing', 'stale-layer', 'unreferenced-project', 'no-memory-project', 'memory-unreadable', 'oversized-state')
$blocking = @($findings | Where-Object { $blockingKinds -contains $_.kind })
$summary = [ordered]@{
    journals          = $journalRows.Count
    facts             = $facts.Count
    statePage         = [bool]$stateText
    newestState       = $stateNewest
    newestIndex       = $indexNewest
    newestHistory     = $historyNewest
    newestJournal     = $newestJournal
    unindexedProjects = $unreferenced.Count
    brokenLinks       = $badLinks
    findings          = $findings.Count
    blocking          = $blocking.Count
    projectTags       = $projectTags.Count
}

$lines = New-Object System.Collections.Generic.List[string]
$lines.Add('# ' + $L.title)
$lines.Add('')
$lines.Add($L.generated + (Get-Date -Format 'yyyy-MM-dd HH:mm') + $L.vault + $VaultRoot + '`')
$lines.Add('')
$lines.Add($L.purpose)
$lines.Add('')
$lines.Add($L.summary)
$lines.Add('')
$lines.Add('| ' + $L.indicator + ' | ' + $L.value + ' |')
$lines.Add('| --- | --- |')
$lines.Add('| ' + $L.fJournals + ' | ' + $summary.journals + ' |')
$lines.Add('| ' + $L.fFacts + ' | ' + $summary.facts + ' |')
$lines.Add('| ' + $L.fState + ' | ' + $(if ($summary.statePage) { $L.yes } else { $L.no }) + ' |')
$lines.Add('| ' + $L.fStateNew + ' | ' + $summary.newestState + ' |')
$lines.Add('| ' + $L.fIndexNew + ' | ' + $summary.newestIndex + ' |')
$lines.Add('| ' + $L.fHistNew + ' | ' + $summary.newestHistory + ' |')
$lines.Add('| ' + $L.fJourNew + ' | ' + $summary.newestJournal + ' |')
$lines.Add('| ' + $L.fUnref + ' | ' + $summary.unindexedProjects + ' |')
$lines.Add('| ' + $L.fLinks + ' | ' + $summary.brokenLinks + ' |')
$lines.Add('| ' + $L.fFindings + ' | ' + $summary.findings + ' |')
$lines.Add('| ' + $L.fBlocking + ' | ' + $summary.blocking + ' |')
$lines.Add('')
$lines.Add($L.journalsHdr)
$lines.Add('')
$lines.Add('| ' + $L.colProject + ' | ' + $L.colFile + ' | ' + $L.colSize + ' | ' + $L.colModified + ' | ' + $L.colNewest + ' |')
$lines.Add('| --- | --- | --- | --- | --- |')
foreach ($row in $journalRows) {
    $lines.Add('| ' + $row.project + ' | `' + $row.path + '` | ' + $row.sizeKB + ' KB | ' + $row.modified + ' | ' + $row.newest + ' |')
}
$lines.Add('')
$lines.Add($L.findingsHdr)
$lines.Add('')
if ($findings.Count -eq 0) {
    $lines.Add($L.noBreaks)
} else {
    foreach ($group in ($findings | Group-Object -Property kind | Sort-Object Name)) {
        $lines.Add('### ' + $group.Name + ' (' + $group.Count + ')')
        $lines.Add('')
        foreach ($item in $group.Group) {
            $lines.Add('- **' + $item.object + '**' + $L.dash + $item.detail)
        }
        $lines.Add('')
    }
}

$reportDir = Split-Path -Parent $ReportPath
if (-not (Test-Path -LiteralPath $reportDir)) { New-Item -ItemType Directory -Force -Path $reportDir | Out-Null }
[IO.File]::WriteAllText($ReportPath, (($lines -join "`n") + "`n"), $utf8)

Write-Step 'Summary'
foreach ($key in $summary.Keys) { Write-Host ('{0,-20}: {1}' -f $key, $summary[$key]) }
Write-Info ('report: ' + $ReportPath)
if ($summary.blocking -gt 0) { exit 1 }
exit 0
