# Run from merged production main. Default is read-only inventory.
[CmdletBinding()]
param([switch]$Install, [switch]$Repair, [switch]$SubscriptionConfirmed, [switch]$CodexSubscriptionConfirmed,
      [string]$Ledger = 'C:\workspace\sportsassistant-ledger\ledger.jsonl',
      [string]$Python, [string]$Claude, [string]$Codex,
      [string]$PicksUrl)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$worker = Join-Path $PSScriptRoot 'daily.py'
$private = Join-Path $env:LOCALAPPDATA 'SportsAssistantK7'
$config = Join-Path $private 'config.json'
if ($Install -and $Repair) { throw 'Use -Repair or -Install separately.' }
if (!$Python) {
    $checkout = if ($Repair) { Join-Path $HOME 'Documents\betting-kb' } else { $root }
    $Python = Join-Path $checkout 'nba_reasoning_engine\.venv\Scripts\python.exe'
}
function Test-K7Task($task) {
    $label = $task.TaskName + ' ' + ($task.Actions.Execute -join ' ') + ' ' + ($task.Actions.Arguments -join ' ')
    $task.TaskName -like 'K7*' -or
        ($label -match 'gpt|codex' -and $label -match 'picks?|predictions?|betting-kb|SportsAssistantK7')
}
function Show-K7Settings($task, $phase) {
    [pscustomobject]@{Task=$task.TaskPath + $task.TaskName; Phase=$phase
        WakeToRun=$task.Settings.WakeToRun; StartWhenAvailable=$task.Settings.StartWhenAvailable
        RunOnlyIfNetworkAvailable=$task.Settings.RunOnlyIfNetworkAvailable}
}
function Test-K7Settings($task) {
    $task.Settings.WakeToRun -and $task.Settings.StartWhenAvailable -and $task.Settings.RunOnlyIfNetworkAvailable
}
$inventory = @(Get-ScheduledTask -ErrorAction Stop | Where-Object {
    (Test-K7Task $_) -or ($_.TaskName + ' ' + ($_.Actions.Arguments -join ' ')) -match 'betting-kb|SportsAssistant|ledger|nba|nfl|daily\.py'
})
if ($Repair) {
    $targets = @($inventory | Where-Object { Test-K7Task $_ })
    if (!$targets) { throw 'No K7 or GPT picks tasks found.' }
    $failed = @()
    foreach ($task in $targets) {
        Show-K7Settings $task 'Before'
        try {
            if (!(Test-K7Settings $task)) {
                $settings = $task.Settings
                $settings.WakeToRun = $true
                $settings.StartWhenAvailable = $true
                $settings.RunOnlyIfNetworkAvailable = $true
                Set-ScheduledTask -TaskName $task.TaskName -TaskPath $task.TaskPath -Settings $settings | Out-Null
            }
            $saved = Get-ScheduledTask -TaskName $task.TaskName -TaskPath $task.TaskPath
            Show-K7Settings $saved 'After'
            if (!(Test-K7Settings $saved)) { throw 'Settings did not persist.' }
        } catch {
            $failed += $task.TaskPath + $task.TaskName
            Write-Warning "$($task.TaskName): $_"
        }
    }
    # Resolve existing agents only, under the worker lock. No probe, grading or picks.
    & $Python $worker repair $config
    if ($LASTEXITCODE -ne 0) { throw "Config repair failed. See $private\repair.log" }
    Get-Content -Raw -LiteralPath $config | ConvertFrom-Json | Select-Object claude,gpt
    if ($failed) { throw "Task repair failed for $($failed -join ', ')" }
    return
}
$inventory | ForEach-Object {
    $info = Get-ScheduledTaskInfo -InputObject $_
    [pscustomobject]@{Name=$_.TaskPath + $_.TaskName; WakeToRun=$_.Settings.WakeToRun
        StartWhenAvailable=$_.Settings.StartWhenAvailable; RunOnlyIfNetworkAvailable=$_.Settings.RunOnlyIfNetworkAvailable
        State=$_.State; LastExit=$info.LastTaskResult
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
# The published Picks dashboard address (Prop Lab's header link) survives a reinstall.
if (!$PicksUrl -and (Test-Path -LiteralPath $config)) { $PicksUrl = [string](Get-Content -LiteralPath $config -Raw | ConvertFrom-Json).picks_url }
$previous = if (($SubscriptionConfirmed -or $CodexSubscriptionConfirmed) -and (Test-Path -LiteralPath $config)) {
    Get-Content -LiteralPath $config -Raw | ConvertFrom-Json
} else { $null }
# daily.py check resolves CLI names and rotated Desktop paths in the candidate before probing.
if (!$SubscriptionConfirmed) { $Claude = [string]$previous.claude }
elseif (!$Claude) { $Claude = if ($previous.claude) { $previous.claude } else { 'claude.exe' } }
if (!$CodexSubscriptionConfirmed) { $Codex = [string]$previous.gpt }
elseif (!$Codex) { $Codex = if ($previous.gpt) { $previous.gpt } else { 'codex.exe' } }
New-Item -ItemType Directory -Path $private -Force | Out-Null
$candidate = Join-Path $private 'candidate.json'
@{ledger=$Ledger; claude=$Claude; gpt=$Codex; picks_url=$PicksUrl} | ConvertTo-Json | Set-Content -LiteralPath $candidate -Encoding UTF8
& $Python $worker check $candidate
if ($LASTEXITCODE -ne 0) { throw "Preflight failed. See $private\check.log" }
Copy-Item -LiteralPath $candidate -Destination $config -Force
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -WakeToRun -RunOnlyIfNetworkAvailable -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 10)
$predictionSettings = New-ScheduledTaskSettingsSet -WakeToRun -RunOnlyIfNetworkAvailable -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 90) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 10)
function Register-K7Worker([string]$job, $triggers) {
    $action = New-ScheduledTaskAction -Execute $Hidden -WorkingDirectory $root -Argument ('"{0}" {1} "{2}"' -f $worker,$job,$config)
    $name = "K7-$job"
    $existing = Get-ScheduledTask -TaskName $name -TaskPath '\' -ErrorAction SilentlyContinue
    if ($existing -and $existing.Description -ne 'SportsAssistantK7 managed daily worker') { throw "Name in use: $name" }
    $jobSettings = if ($job -eq 'predictions') { $predictionSettings } else { $settings }
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $triggers -Principal $principal -Settings $jobSettings -Description 'SportsAssistantK7 managed daily worker' -Force | Out-Null
    $saved = Get-ScheduledTask -TaskName $name -TaskPath '\'
    if (!(Test-K7Settings $saved) -or $saved.Actions.Execute -ne $Hidden -or $saved.Actions.Arguments -ne $action.Arguments -or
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

# NBA data fetch: plain Python with no Claude, so a usage limit cannot stop it. It writes only
# gitignored data (raw/, game logs, fetch_stamp.json), so it never touches production's git state.
# Repeats are cheap: --if-stale exits at once when today's 9 AM+ fetch exists (for example the
# nba-daily-refresh Claude task already made one), and a failed attempt is retried half-hourly.
$fetchScript = Join-Path $root 'nba_reasoning_engine\update_nba_data.py'
$fetchAt = Get-Date -Date '9:25 AM'
$fetchTrigger = New-ScheduledTaskTrigger -Daily -At $fetchAt
$fetchTrigger.StartBoundary = $fetchAt.ToString('s')
$fetchTrigger.Repetition = (New-ScheduledTaskTrigger -Once -At $fetchAt -RepetitionInterval (New-TimeSpan -Minutes 30) -RepetitionDuration (New-TimeSpan -Hours 5)).Repetition
$fetchAction = New-ScheduledTaskAction -Execute $Hidden -WorkingDirectory $root -Argument ('"{0}" --fetch-only --if-stale' -f $fetchScript)
Register-ScheduledTask -TaskName 'K7-nba-fetch' -Action $fetchAction -Trigger $fetchTrigger -Principal $principal -Settings $settings -Description 'SportsAssistantK7 NBA data fetch (no Claude)' -Force | Out-Null
Get-ScheduledTaskInfo -InputObject (Get-ScheduledTask -TaskName 'K7-nba-fetch' -TaskPath '\')
