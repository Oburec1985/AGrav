# Turn the Windows Update centre off (or back on) on this machine.
#
# Requires an elevated PowerShell (administrator). Every mechanism used here
# (policy registry, service start types, scheduled tasks) is blocked for a
# standard user, so the caller must launch this file through UAC.
#
# Design rules:
#   * take a full snapshot BEFORE changing anything and write it to disk, so
#     -Action Restore can put the machine back exactly as it was;
#   * never take ownership of a protected key and never delete a service; a
#     refused step is recorded and the run continues;
#   * write a transcript next to the snapshot, because an elevated process has
#     no captured stdout for the caller to read.
#
# THIS FILE MUST STAY PURE ASCII: it is launched with powershell.exe (5.1),
# which decodes a BOM-less script with the ANSI codepage.

[CmdletBinding()]
param(
    [ValidateSet('Disable', 'Restore', 'Status')]
    [string]$Action = 'Disable',
    [string]$StateDir = 'D:\LLMWorkplace\windows-update',
    [string]$Snapshot = ''
)

$ErrorActionPreference = 'Continue'

function Write-Step([string]$Text) { Write-Host ""; Write-Host "== $Text" }
function Write-Line([string]$Text) { Write-Host "   $Text" }

# ------------------------------------------------------------------ helpers ----

$WU_KEY     = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate'
$WU_AU_KEY  = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'
$SERVICES   = @('wuauserv', 'UsoSvc', 'WaaSMedicSvc')
$TASK_PATHS = @('\Microsoft\Windows\WindowsUpdate\', '\Microsoft\Windows\UpdateOrchestrator\')

# value name -> registry type, for both policy keys
$WU_VALUES = @(
    @{ Key = $WU_KEY;    Name = 'DisableWindowsUpdateAccess';                 Type = 'DWord'; Value = 1 },
    @{ Key = $WU_KEY;    Name = 'DoNotConnectToWindowsUpdateInternetLocations'; Type = 'DWord'; Value = 1 },
    @{ Key = $WU_KEY;    Name = 'SetDisableUXWUAccess';                      Type = 'DWord'; Value = 1 },
    @{ Key = $WU_AU_KEY; Name = 'NoAutoUpdate';                              Type = 'DWord'; Value = 1 },
    @{ Key = $WU_AU_KEY; Name = 'AUOptions';                                 Type = 'DWord'; Value = 1 }
)

function Test-Admin {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-ServiceSnapshot {
    foreach ($name in $SERVICES) {
        $svc = Get-Service -Name $name -ErrorAction SilentlyContinue
        if (-not $svc) { continue }
        [pscustomobject]@{
            Name      = $name
            StartType = [string]$svc.StartType
            Status    = [string]$svc.Status
        }
    }
}

function Get-RegistrySnapshot {
    foreach ($item in $WU_VALUES) {
        $exists = Test-Path -LiteralPath $item.Key
        $value = $null
        $type = $null
        if ($exists) {
            $prop = Get-ItemProperty -LiteralPath $item.Key -Name $item.Name -ErrorAction SilentlyContinue
            if ($null -ne $prop) {
                $value = $prop.($item.Name)
                $type = 'DWord'
            }
        }
        [pscustomobject]@{
            Key    = $item.Key
            Name   = $item.Name
            Exists = [bool]($null -ne $value)
            Value  = $value
            Type   = $type
        }
    }
}

function Get-TaskSnapshot {
    foreach ($path in $TASK_PATHS) {
        $tasks = Get-ScheduledTask -TaskPath $path -ErrorAction SilentlyContinue
        foreach ($task in $tasks) {
            [pscustomobject]@{
                Path  = $task.TaskPath
                Name  = $task.TaskName
                State = [string]$task.State
            }
        }
    }
}

function Set-ServiceStartType {
    param([string]$Name, [string]$Mode)
    try {
        Set-Service -Name $Name -StartupType $Mode -ErrorAction Stop
        return "OK via Set-Service"
    } catch {
        $first = $_.Exception.Message
    }
    $regPath = "HKLM:\SYSTEM\CurrentControlSet\Services\$Name"
    $startValue = if ($Mode -eq 'Disabled') { 4 } elseif ($Mode -eq 'Automatic') { 2 } else { 3 }
    try {
        # Set-ItemProperty takes -Type, not -PropertyType; the latter only exists
        # on New-ItemProperty.
        Set-ItemProperty -LiteralPath $regPath -Name 'Start' -Value $startValue -Type DWord -ErrorAction Stop
        return "OK via registry Start=$startValue"
    } catch {
        return "FAILED: $first / $($_.Exception.Message)"
    }
}

function Set-TaskState {
    param([string]$Path, [string]$Name, [string]$Desired)
    try {
        if ($Desired -eq 'Disabled') {
            Disable-ScheduledTask -TaskPath $Path -TaskName $Name -ErrorAction Stop | Out-Null
        } else {
            Enable-ScheduledTask -TaskPath $Path -TaskName $Name -ErrorAction Stop | Out-Null
        }
        return 'OK'
    } catch {
        return "FAILED: $($_.Exception.Message)"
    }
}

# -------------------------------------------------------------------- setup ----

if (-not (Test-Path -LiteralPath $StateDir)) {
    New-Item -ItemType Directory -Force -Path $StateDir | Out-Null
}
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$transcriptPath = Join-Path $StateDir "windows-update-$Action-$stamp.log"
try { Start-Transcript -LiteralPath $transcriptPath -Force | Out-Null } catch { }

Write-Step "Windows Update control: $Action"
Write-Line "host      : $env:COMPUTERNAME"
Write-Line "user      : $([Security.Principal.WindowsIdentity]::GetCurrent().Name)"
Write-Line "elevated  : $(Test-Admin)"
Write-Line "state dir : $StateDir"
Write-Line "transcript: $transcriptPath"

if (-not (Test-Admin)) {
    Write-Line 'REFUSED: an elevated PowerShell is required. Nothing was changed.'
    try { Stop-Transcript | Out-Null } catch { }
    Write-Output "RESULT=NOT_ELEVATED"
    Write-Output "TRANSCRIPT=$transcriptPath"
    exit 3
}

# ------------------------------------------------------------------ status ----

if ($Action -eq 'Status') {
    Write-Step 'Services'
    Get-ServiceSnapshot | Format-Table -AutoSize | Out-String -Width 120 | Write-Host
    Write-Step 'Policy values'
    Get-RegistrySnapshot | Format-Table -AutoSize | Out-String -Width 160 | Write-Host
    Write-Step 'Scheduled tasks'
    Get-TaskSnapshot | Format-Table -AutoSize | Out-String -Width 160 | Write-Host
    try { Stop-Transcript | Out-Null } catch { }
    Write-Output "RESULT=STATUS"
    Write-Output "TRANSCRIPT=$transcriptPath"
    exit 0
}

# ---------------------------------------------------------------- snapshots ----

if ($Action -eq 'Disable') {
    $snapshotPath = Join-Path $StateDir "snapshot-before-disable-$stamp.json"
    $state = [pscustomobject]@{
        Created       = (Get-Date).ToString('o')
        Computer      = $env:COMPUTERNAME
        Services      = @(Get-ServiceSnapshot)
        PolicyValues  = @(Get-RegistrySnapshot)
        ScheduledTasks = @(Get-TaskSnapshot)
    }
    $state | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $snapshotPath -Encoding UTF8
    Write-Step 'Snapshot written'
    Write-Line $snapshotPath
} else {
    if (-not $Snapshot) {
        $latest = Get-ChildItem -LiteralPath $StateDir -Filter 'snapshot-before-disable-*.json' -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if (-not $latest) {
            Write-Line 'REFUSED: no snapshot found to restore from.'
            try { Stop-Transcript | Out-Null } catch { }
            Write-Output "RESULT=NO_SNAPSHOT"
            Write-Output "TRANSCRIPT=$transcriptPath"
            exit 4
        }
        $Snapshot = $latest.FullName
    }
    $state = Get-Content -LiteralPath $Snapshot -Raw -Encoding UTF8 | ConvertFrom-Json
    Write-Step 'Restoring from snapshot'
    Write-Line $Snapshot
    Write-Line "captured: $($state.Created)"
}

# ------------------------------------------------------------------- disable ----

$failures = New-Object System.Collections.Generic.List[string]

if ($Action -eq 'Disable') {
    Write-Step 'Applying policy values'
    foreach ($item in $WU_VALUES) {
        try {
            if (-not (Test-Path -LiteralPath $item.Key)) {
                New-Item -Path $item.Key -Force -ErrorAction Stop | Out-Null
            }
            New-ItemProperty -LiteralPath $item.Key -Name $item.Name -Value $item.Value -PropertyType $item.Type -Force -ErrorAction Stop | Out-Null
            Write-Line "OK   $($item.Name) = $($item.Value)"
        } catch {
            $message = "policy $($item.Name): $($_.Exception.Message)"
            $failures.Add($message)
            Write-Line "FAIL $message"
        }
    }

    Write-Step 'Disabling services'
    foreach ($name in $SERVICES) {
        $svc = Get-Service -Name $name -ErrorAction SilentlyContinue
        if (-not $svc) { Write-Line "skip $name (not installed)"; continue }
        $result = Set-ServiceStartType -Name $name -Mode 'Disabled'
        Write-Line "$name start -> $result"
        if ($result -like 'FAILED*') { $failures.Add("service $name start: $result") }
        try {
            Stop-Service -Name $name -Force -ErrorAction Stop
            Write-Line "$name stopped"
        } catch {
            Write-Line "$name stop  -> $($_.Exception.Message)"
        }
    }

    Write-Step 'Disabling scheduled tasks'
    foreach ($path in $TASK_PATHS) {
        $tasks = Get-ScheduledTask -TaskPath $path -ErrorAction SilentlyContinue
        foreach ($task in $tasks) {
            $result = Set-TaskState -Path $task.TaskPath -Name $task.TaskName -Desired 'Disabled'
            Write-Line "$($task.TaskPath)$($task.TaskName) -> $result"
            if ($result -like 'FAILED*') { $failures.Add("task $($task.TaskPath)$($task.TaskName): $result") }
        }
    }
}

# -------------------------------------------------------------------- restore ----

if ($Action -eq 'Restore') {
    Write-Step 'Restoring services'
    foreach ($svc in @($state.Services)) {
        $result = Set-ServiceStartType -Name $svc.Name -Mode $svc.StartType
        Write-Line "$($svc.Name) start -> $($svc.StartType): $result"
        if ($result -like 'FAILED*') { $failures.Add("service $($svc.Name): $result") }
        if ($svc.Status -eq 'Running') {
            try {
                Start-Service -Name $svc.Name -ErrorAction Stop
                Write-Line "$($svc.Name) started"
            } catch {
                Write-Line "$($svc.Name) start attempt -> $($_.Exception.Message)"
            }
        }
    }

    Write-Step 'Restoring policy values'
    foreach ($item in @($state.PolicyValues)) {
        try {
            if ($item.Exists) {
                New-ItemProperty -LiteralPath $item.Key -Name $item.Name -Value $item.Value -PropertyType DWord -Force -ErrorAction Stop | Out-Null
                Write-Line "OK   $($item.Name) = $($item.Value)"
            } else {
                if (Test-Path -LiteralPath $item.Key) {
                    Remove-ItemProperty -LiteralPath $item.Key -Name $item.Name -Force -ErrorAction SilentlyContinue
                }
                Write-Line "removed $($item.Name)"
            }
        } catch {
            $failures.Add("policy $($item.Name): $($_.Exception.Message)")
            Write-Line "FAIL $($item.Name): $($_.Exception.Message)"
        }
    }

    Write-Step 'Restoring scheduled tasks'
    foreach ($task in @($state.ScheduledTasks)) {
        $desired = if ($task.State -eq 'Disabled') { 'Disabled' } else { 'Enabled' }
        $current = Get-ScheduledTask -TaskPath $task.Path -TaskName $task.Name -ErrorAction SilentlyContinue
        if (-not $current) { Write-Line "$($task.Path)$($task.Name) -> missing, skipped"; continue }
        $result = Set-TaskState -Path $task.Path -Name $task.Name -Desired $desired
        Write-Line "$($task.Path)$($task.Name) -> ${desired}: $result"
        if ($result -like 'FAILED*') { $failures.Add("task $($task.Path)$($task.Name): $result") }
    }
}

# ------------------------------------------------------------------- verify ----

Write-Step 'Verification'
$afterServices = @(Get-ServiceSnapshot)
$afterPolicy = @(Get-RegistrySnapshot)
$afterTasks = @(Get-TaskSnapshot)

$afterServices | Format-Table -AutoSize | Out-String -Width 120 | Write-Host
$afterPolicy | Format-Table -AutoSize | Out-String -Width 160 | Write-Host

if ($Action -eq 'Disable') {
    foreach ($svc in $afterServices) {
        $ok = $svc.StartType -eq 'Disabled'
        Write-Line "check $($svc.Name): StartType=$($svc.StartType) Status=$($svc.Status) -> $(if ($ok) { 'PASS' } else { 'ATTENTION' })"
    }
    foreach ($p in $afterPolicy) {
        Write-Line "check $($p.Name): $(if ($p.Exists) { $p.Value } else { 'absent' })"
    }
    $notDisabled = @($afterTasks | Where-Object { $_.State -ne 'Disabled' })
    Write-Line "tasks disabled: $($afterTasks.Count - $notDisabled.Count) of $($afterTasks.Count)"
    foreach ($t in $notDisabled) { Write-Line "  still $($t.State): $($t.Path)$($t.Name)" }
} else {
    foreach ($svc in $afterServices) { Write-Line "restored $($svc.Name): StartType=$($svc.StartType) Status=$($svc.Status)" }
}

Write-Step 'Summary'
Write-Line "action  : $Action"
Write-Line "failures: $($failures.Count)"
foreach ($f in $failures) { Write-Line "  - $f" }
if ($Action -eq 'Disable') { Write-Line "snapshot: $snapshotPath" }
Write-Line "log     : $transcriptPath"

try { Stop-Transcript | Out-Null } catch { }

Write-Output "RESULT=$Action"
if ($Action -eq 'Disable') { Write-Output "SNAPSHOT=$snapshotPath" }
Write-Output "FAILURES=$($failures.Count)"
Write-Output "TRANSCRIPT=$transcriptPath"
if ($failures.Count -gt 0) { exit 2 }
exit 0
