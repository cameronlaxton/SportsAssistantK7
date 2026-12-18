# Run from merged production main. Default is read-only inventory.
[CmdletBinding()]
param([switch]$Install, [switch]$SubscriptionConfirmed, [switch]$CodexSubscriptionConfirmed,
      [string]$Ledger = 'C:\workspace\sportsassistant-ledger\ledger.jsonl',
      [string]$Python, [string]$Claude, [string]$Codex,
      [string]$PicksUrl)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$worker = Join-Path $PSScriptRoot 'daily.py'
$private = Join-Path $env:LOCALAPPDATA 'SportsAssistantK7'
if (!$Python) { $Python = Join-Path $root 'nba_reasoning_engine\.venv\Scripts\python.exe' }
$inventory = @(Get-ScheduledTask -ErrorAction Stop | Where-Object {
    ($_.TaskName + ' ' + ($_.Actions.Arguments -join ' ')) -match 'betting-kb|SportsAssistant|ledger|nba|nfl|K7-|daily\.py'
})
$inventory | ForEach-Object {
    $info = Get-ScheduledTaskInfo -InputObject $_
    [pscustomobject]@{Name=$_.TaskName; State=$_.State; LastExit=$info.LastTaskResult
        Next=$info.NextRunTime; Program=$_.Actions.Execute; Arguments=$_.Actions.Arguments
        Directory=$_.Actions.WorkingDirectory; Account=$_.Principal.UserId}
} | Format-List
if (!$Install) { return }
if (!$SubscriptionConfirmed -and !$CodexSubscriptionConfirmed -and ($inventory | Where-Object {
    $_.TaskName -eq 'K7-predictions' -and $_.State -ne 'Disabled'
})) { throw 'Disable K7-predictions before switching to grading only.' }
if ((Get-TimeZone).Id -notin 'Eastern Standard Time','US Eastern Standard Time') {
    throw 'This installer requires Windows Eastern time with daylight saving enabled.'
}
if (![TimeZoneInfo]::Local.SupportsDaylightSavingTime) { throw 'Enable daylight saving time.' }
if ((git -C $root branch --show-current) -ne 'main' -or
    (git -C $root rev-parse HEAD) -ne (git -C $root rev-parse origin/main) -or
    (git -C $root status --porcelain -uno)) { throw 'Install only from clean, updated production main.' }
if ($root -ne (Join-Path $HOME 'Documents\betting-kb')) { throw 'Use the production checkout.' }
if ($inventory | Where-Object {
    $_.Description -ne 'SportsAssistantK7 managed daily worker' -and
    $_.State -ne 'Disabled' -and ($_.TaskName + ' ' + ($_.Actions.Arguments -join ' ')) -match 'settle|grad(e|ing)|picks|predict|daily\.py'
}) { throw 'Potential duplicate. Inspect the inventory and disable only confirmed duplicates before installing.' }
$Python = (Resolve-Path -LiteralPath $Python).Path
# Scheduled runs use the windowless interpreter from the same environment (no console flash).
$Hidden = (Resolve-Path -LiteralPath (Join-Path (Split-Path $Python) 'pythonw.exe')).Path
$Ledger = (Resolve-Path -LiteralPath $Ledger).Path
$config = Join-Path $private 'config.json'
# The published Picks dashboard address (Prop Lab's header link) survives a reinstall.
if (!$PicksUrl -and (Test-Path -LiteralPath $config)) { $PicksUrl = [string](Get-Content -LiteralPath $config -Raw | ConvertFrom-Json).picks_url }
$previous = if (($SubscriptionConfirmed -or $CodexSubscriptionConfirmed) -and (Test-Path -LiteralPath $config)) {
    Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
} else { $null }
if ($SubscriptionConfirmed) {
    if (!$Claude) { $Claude = (Get-Command claude.exe -CommandType Application).Source }
    $Claude = (Resolve-Path -LiteralPath $Claude).Path
} elseif ($previous -and $previous.claude) { $Claude = (Resolve-Path -LiteralPath $previous.claude).Path }
else { $Claude = '' }
if ($CodexSubscriptionConfirmed) {
    if (!$Codex) { $Codex = (Get-Command codex.exe -CommandType Application -ErrorAction SilentlyContinue).Source }
    if (!$Codex) { throw 'codex.exe was not found on PATH. Supply -Codex with its full path.' }
    $Codex = (Resolve-Path -LiteralPath $Codex).Path
} elseif ($previous -and $previous.gpt) { $Codex = (Resolve-Path -LiteralPath $previous.gpt).Path }
else { $Codex = '' }
New-Item -ItemType Directory -Path $private -Force | Out-Null
$candidate = Join-Path $private 'candidate.json'
@{ledger=$Ledger; claude=$Claude; gpt=$Codex; picks_url=$PicksUrl} | ConvertTo-Json | Set-Content -LiteralPath $candidate -Encoding UTF8
& $Python $worker check $candidate
if ($LASTEXITCODE -ne 0) { throw "Preflight failed. See $private\check.log" }
Copy-Item -LiteralPath $candidate -Destination $config -Force
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 10)
$predictionSettings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 90) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 10)
function Register-K7Worker([string]$job, $triggers) {
    $action = New-ScheduledTaskAction -Execute $Hidden -WorkingDirectory $root -Argument ('"{0}" {1} "{2}"' -f $worker,$job,$config)
    $name = "K7-$job"
    $existing = Get-ScheduledTask -TaskName $name -TaskPath '\' -ErrorAction SilentlyContinue
    if ($existing -and $existing.Description -ne 'SportsAssistantK7 managed daily worker') { throw "Name in use: $name" }
    $jobSettings = if ($job -eq 'predictions') { $predictionSettings } else { $settings }
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $triggers -Principal $principal -Settings $jobSettings -Description 'SportsAssistantK7 managed daily worker' -Force | Out-Null
    $saved = Get-ScheduledTask -TaskName $name -TaskPath '\'
    if ($saved.Actions.Execute -ne $Hidden -or $saved.Actions.Arguments -ne $action.Arguments -or
        $saved.Actions.WorkingDirectory -ne $root -or $saved.State -eq 'Disabled' -or
        $saved.Triggers.Count -ne @($triggers).Count) { throw "Registration verification failed for $name" }
    Get-ScheduledTaskInfo -InputObject $saved
}
$grades = @('10:17 AM','10:47 AM','11:47 AM','2:47 PM' | ForEach-Object {
    $at = Get-Date -Date $_
    $trigger = New-ScheduledTaskTrigger -Daily -At $at
    # Use local wall-clock times across Eastern standard and daylight time.
    $trigger.StartBoundary = $at.ToString('s')
    $trigger
})
Register-K7Worker 'grading' $grades
if ($Claude -or $Codex) {
    $scan = New-ScheduledTaskTrigger -Daily -At '12:00 AM'
    $repeat = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Days 1)
    $scan.Repetition = $repeat.Repetition
    Register-K7Worker 'predictions' $scan
}
