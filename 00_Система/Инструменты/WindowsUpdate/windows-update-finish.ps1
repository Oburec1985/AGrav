# Finish the Windows Update shutdown: disable the protected Medic service.
#
# The main script already set the policy values and disabled wuauserv and
# UsoSvc. WaaSMedicSvc refused there because its registry fallback used the
# wrong cmdlet parameter (-PropertyType on Set-ItemProperty, which does not
# exist). Administrators do hold FullControl on that key, so the corrected
# write works and the Windows Update Medic cannot silently re-enable the
# update services.
#
# Kept as a separate file on purpose: re-running the main Disable action would
# write a second snapshot of the already-disabled state and the automatic
# restore would then roll back to that half-way point instead of the real
# original.
#
# Strictly ASCII: launched with powershell.exe 5.1.

[CmdletBinding()]
param(
    [string]$StateDir = 'D:\LLMWorkplace\windows-update'
)

$ErrorActionPreference = 'Continue'

function Write-Step([string]$Text) { Write-Host ""; Write-Host "== $Text" }
function Write-Line([string]$Text) { Write-Host "   $Text" }

if (-not (Test-Path -LiteralPath $StateDir)) { New-Item -ItemType Directory -Force -Path $StateDir | Out-Null }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$logPath = Join-Path $StateDir "windows-update-finish-$stamp.log"
try { Start-Transcript -LiteralPath $logPath -Force | Out-Null } catch { }

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($identity)
$elevated = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

Write-Step 'Finishing the Windows Update shutdown'
Write-Line "elevated: $elevated"
Write-Line "log     : $logPath"

if (-not $elevated) {
    Write-Line 'REFUSED: administrator rights are required. Nothing was changed.'
    try { Stop-Transcript | Out-Null } catch { }
    Write-Output 'RESULT=NOT_ELEVATED'
    Write-Output "TRANSCRIPT=$logPath"
    exit 3
}

$failures = 0

$serviceName = 'WaaSMedicSvc'
$key = "HKLM:\SYSTEM\CurrentControlSet\Services\$serviceName"
Write-Step "Service $serviceName"
$before = Get-ItemProperty -LiteralPath $key -Name Start -ErrorAction SilentlyContinue
Write-Line "Start before: $($before.Start)"
try {
    Set-ItemProperty -LiteralPath $key -Name Start -Value 4 -Type DWord -ErrorAction Stop
    Write-Line 'Start set to 4 (Disabled)'
} catch {
    $failures++
    Write-Line "FAILED to set Start: $($_.Exception.Message)"
}
try {
    Stop-Service -Name $serviceName -Force -ErrorAction Stop
    Write-Line 'service stopped'
} catch {
    Write-Line "stop attempt: $($_.Exception.Message)"
}

Write-Step 'Verification'
$services = Get-Service -Name 'wuauserv', 'UsoSvc', $serviceName -ErrorAction SilentlyContinue
$services | Format-Table Name, Status, StartType -AutoSize | Out-String -Width 100 | Write-Host
$after = Get-ItemProperty -LiteralPath $key -Name Start -ErrorAction SilentlyContinue
Write-Line "Start after: $($after.Start)"

$policy = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU' -ErrorAction SilentlyContinue
$policy2 = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate' -ErrorAction SilentlyContinue
Write-Line "NoAutoUpdate: $($policy.NoAutoUpdate), AUOptions: $($policy.AUOptions)"
Write-Line "DisableWindowsUpdateAccess: $($policy2.DisableWindowsUpdateAccess)"
Write-Line "DoNotConnectToWindowsUpdateInternetLocations: $($policy2.DoNotConnectToWindowsUpdateInternetLocations)"

$allDisabled = ($services | Where-Object { $_.StartType -ne 'Disabled' }).Count -eq 0
Write-Line "all update services disabled: $allDisabled"

try { Stop-Transcript | Out-Null } catch { }
Write-Output "RESULT=FINISH"
Write-Output "ALL_DISABLED=$allDisabled"
Write-Output "FAILURES=$failures"
Write-Output "TRANSCRIPT=$logPath"
if (-not $allDisabled -or $failures -gt 0) { exit 2 }
exit 0
