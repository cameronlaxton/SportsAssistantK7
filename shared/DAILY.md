# Windows daily workflows

New installations require the clean production Documents\betting-kb main checkout.
Keep the existing Claude NBA daily and Tuesday NFL profile jobs. Check their actual schedule
in Claude Desktop (09:00 daily and 09:30 Tuesday Eastern). Do not duplicate them in Windows, with one exception: the `K7-nba-fetch` Windows task (9:25 AM, repeating every 30 minutes for five hours) runs `update_nba_data.py --fetch-only --if-stale` with no Claude, so a Claude usage limit cannot leave the readiness check stale. It writes only gitignored data (`raw/`, the game logs, `fetch_stamp.json`), never state.json or tracked profile files, so it cannot dirty production or erase an identity-review flag; it exits at once when today's 9 AM+ fetch exists. `nba_ready` accepts whichever of state.json and fetch_stamp.json is newer. Its log is `nba_reasoning_engine/data/nba/<season>/fetch_only.log`.
Their PR branch checkouts can block production. Have the refresh publisher use an isolated
worktree for PRs and leave production on merged main with its local statistical feeds.
The worker refuses a different branch, tracked edits or local commits missing from origin/main.
If a fetch left clean production behind its local origin/main, it fast-forwards (logged in sync.log).
It cannot tell whether a Desktop task is enabled or whether its PR merged.

## Repair existing Windows tasks

From PowerShell run `.\shared\install_daily.ps1 -Repair` as the signed-in task owner. The script
prints before and after settings for every K7 task and any separate GPT or Codex picks
task. It enables wake, missed-start recovery and the network requirement in place, keeping
actions, triggers and other settings. It also repairs enabled CLI paths under the worker
lock, without running predictions, grading or a subscription probe. Check repair.log on failure.
A normal install enables and verifies these settings for both registered tasks.

The predictions task runs both configured agents. The five-minute trigger can wake the PC
even when no games are due. Windows must permit wake timers and the user must stay signed in.
Prediction ticks wait up to two minutes for DNS and HTTPS before querying schedules. An
offline tick yields without spending a game attempt. Model calls allow ten minutes each.
For NBA games the worker reads the official injury report itself (`nba_injury_report.py`) and gives both
agents the rows for their games, so neither has to open the PDF. It takes the newest 15-minute edition that
opens (the site answers 403 until one is posted), going back at most two hours, in memory only. A game counts as
verified when both teams have submitted and the edition is at most an hour old. Picks on any other game carry
the mandatory availability condition. A prop on a player the report lists as out is not logged; one on a
questionable, doubtful or probable player carries a condition naming him. The late review takes out, available
and officially unlisted players from the report too; later news that disagrees leaves the pick `unconfirmed`.
A player the model itself lists as unchecked, usually the prop's own, is cleared the same way.
Reading the PDF needs `pypdf` in the worker's Python (`pip install -r nba_reasoning_engine/requirements.txt`).
Without it, or if the layout changes, the model gets the link and must verify it, as before; if no edition opens,
it uses public injury pages (nba.com index, ESPN, team beat reports) with URL and time and every pick is
conditional. predictions.log says which happened. Verified markets and successful prop research are still required.
NFL has no such file, so the model reads the official inactives: until it has read them for every game
in the batch, each new pick and revision carries the condition.

A run fails for missing data only when no market was found for any of its games. Anything else the
model could not get is a gap: the run finishes, and its record in `runs.jsonl` lists up to 12 `gaps`,
shown in the brief. A drafted pick that cannot be logged (no matching research, invalid fields, a
market that already has a call) is left out and listed there too. A revision that cannot be logged leaves
the original pick standing, marked `unconfirmed`. A price that is not from the last hour is removed and
listed; the pick is still logged, as a watchlist pick (or conditional, if it has conditions).

## Install after merge

Run PowerShell as the signed-in Windows user in the production checkout. Use Eastern time
with DST enabled. Leave that user signed in (locking is fine). Sleep or logout can miss games.
Start with the inventory. Check other task folders and Claude schedules for duplicate jobs.
The installer stops on likely active duplicates. Disable only verified duplicates.

~~~powershell
git status -sb
git pull --ff-only origin main
.\shared\install_daily.ps1
.\shared\install_daily.ps1 -Install
~~~

The last command registers grading only. To include predictions, verify Claude Code CLI
is installed and signed in via claude auth status --json. Check subscription eligibility for
noninteractive use and disable paid usage credits first. The following switch confirms that
check and runs a small live Claude probe before registration. No API credentials are needed.
Do not use this switch if costs are unclear. A failed probe leaves the existing configuration alone.

~~~powershell
.\shared\install_daily.ps1 -Install -SubscriptionConfirmed
~~~

The script accepts explicit -Python and -Claude executable paths. The default Python is the
production NBA virtual environment with tzdata and engine dependencies. The managed private
ledger must be on main with working noninteractive Git credentials and push access.
Preflight checks remote read access. Only a real transaction proves write access.

To add GPT after merging this change, first confirm in ChatGPT Settings > Usage that
Codex cannot spend purchased or workspace credits after included usage is exhausted.
Sign in to the Codex CLI with ChatGPT, not an API key. Then run this in the clean,
updated production checkout:

~~~powershell
.\shared\install_daily.ps1 -Install -CodexSubscriptionConfirmed
~~~

This separate switch keeps an existing Claude prediction configuration. The installer
resolves absolute CLI paths through PATH or the local Desktop installation. If a Desktop
update removes the configured Codex binary, a due batch saves the new path before launch. Supply `-Codex` with the full executable path if it
is missing. Before saving the configuration, the installer checks the ChatGPT login,
asks GPT to look up the official NBA schedule and verifies that Codex reports a
completed web search. With neither subscription switch, `-Install` remains grading
only. GPT uses a read-only Codex sandbox with live web search and no API
credentials. The installer does not buy credits or configure a paid fallback.

## Schedule and semantics

- K7-grading runs daily at 10:17, 10:47, 11:47 and 14:47 Eastern. The first run follows
  the 09:00 NBA refresh. Grading waits up to 25 minutes for a running prediction to release
  the worker lock. It covers open singles through yesterday for both agents. NBA requires
  today's post-09:00 state and logs. If the release is pending, NBA logs "waiting for data"
  and retries at the next grading tick, while NFL grading can proceed. The worker compares
  local results to completed ESPN games, and grades an NBA game from ESPN's box score when the
  local one does not add up to the final. NFL uses fresh nflverse schedule and scores. It
  downloads season play-by-play only for pending props and requires END GAME for those props.
  If fresh downloads fail after the built-in retry, grading may reuse validated captures from
  the same day's runtime folder (including those downloaded by predictions). It logs this
  fallback, preserves the cached files, and still requires the same final-score and play-by-play
  checks. Missing, invalid or previous-day captures cannot substitute; disagreements stay open.
- Both tasks use pythonw.exe and launch their child processes without a console window.
- K7-predictions checks the ESPN schedule every five minutes, batching due games per sport.
  NBA initial at the earlier of 16:30 or five hours before tip, final at 45 minutes.
  NFL initial four hours before kickoff, final at 75 minutes (teams post inactives at 90). Three attempts per stage, with
  at least 15 minutes between a failed try and the next, so one injury-page outage cannot use all three.
  No model call for empty windows. A missed initial window becomes a final review.
  The worker rechecks the live schedule under lock and rejects changed windows or games
  within five minutes of start. Schedule and source outages can cause missed calls.
- After grading, the worker saves what each graded game was like to `context.jsonl` beside the ledger
  (`game_context.py`). It fills in any earlier graded game that lacks a row. A failure is written to
  grading.log, never blocks grades, and is retried at the next run.
- A grading run takes a separate OS-backed priority lock while waiting for the shared worker
  lock and while grading. Prediction ticks yield at startup or between batches when grading
  requests priority, without using a retry attempt for unstarted batches. An active model batch
  is never interrupted. The next prediction tick tries again in five minutes; a grading run that
  waits 25 minutes for the worker lock exits with an error. The worker skips model
  candidates with no numeric line, an unknown stat name or no game logs, and lists them with the
  reason in the run's `gaps`. A projected volume is optional: without a number and its reason,
  `prop_research.py` projects from the player's own recent and season volume.
- The locked worker runs one batch at a time across both sports and agents, starting
  with the window that closes first. It rechecks the schedule before counting a retry.
  Long runs can still delay the next scan or miss a window.
- A usage or rate limit from Claude or Codex does not count as a try. The worker checks the
  CLI error for a limit message or HTTP 429 and ignores timing metadata. It records one failed
  run and pauses that agent until one minute after the stated reset time (Eastern), or for
  30 minutes if the CLI gives no usable reset within six hours. A window that closes during
  the pause is missed. An unreadable or invalid `usage-pause-<agent>.json` blocks only that
  agent and logs a scheduling failure.
- The worker excludes games that already hold the agent's own singles before calculating
  first-pass deadlines. It checks again when the batch starts for picks logged in the
  meantime. The final review still covers every prior single.
- Each model receives only its own prior singles and uses web tools for availability
  and markets. Each agent has separate retry state, so a failure does not skip the
  other agent. The host executes local research and ledger commands. Model claims about live
  reports and quotes still require source scrutiny. No sportsbook execution.
- The original call is graded for accuracy. Confirmations, revisions and withdrawals
  are timestamped annotations in the private ledger. A revision never adds a second result.
- A review confirms a pick only after checking the players whose news would cancel it. The worker
  reads their names from `requires`, the conditions and the falsifier, and asks for each one's
  status. An answer counts only if it is from the review's own day, has a source URL and says the
  player plays or is out; not being listed counts only on the official report. Anyone unanswered
  makes the review `unconfirmed` and is named in its `unchecked` list (a revision stays a
  revision, with the same list). The pick is not withdrawn: it is still graded as logged.
- Bets the user supplied (`from_user: true`) are left out of the review and graded as given. The
  worker does not log their markets again.
- A withdrawal at the final review also voids the call, so it counts in no record whether its
  side hit or missed. So does a failed `requires` (a named player who had to play or be out):
  the grader checks it against who played, using the NBA game logs or nflverse snap counts, and
  voids the call before grading. If the data cannot answer, the call stays open and is noted.
  Calls with unresolved conditions are marked conditional even without a price. Other unpriced
  calls are watchlisted. Season windows start October 1 for NBA and August 1 for NFL.
  MAE is available where the ledger has numeric actuals (props). Game scores are strings.

## Run, inspect or disable

~~~powershell
Start-ScheduledTask -TaskName K7-grading
Start-ScheduledTask -TaskName K7-predictions
Get-ScheduledTask -TaskName 'K7-*' | Get-ScheduledTaskInfo
Disable-ScheduledTask -TaskName K7-predictions
Disable-ScheduledTask -TaskName K7-grading
Enable-ScheduledTask -TaskName K7-grading
Get-Content "$env:LOCALAPPDATA\SportsAssistantK7\grading.log" -Tail 40
~~~

Manual starts are live. For read-only inspection use the installer without switches.
Exit 0 means the worker ran, possibly with unresolved entries. Exit 2 indicates failure.
Each grading invocation logs its start and process ID, lock wait/acquisition, per-sport and
per-agent settled/open counts (or reasons for deferral), and final exit code. A start with no
finish can mean the process is still waiting, was terminated, or failed unexpectedly. A Task
Scheduler last-run result alone does not prove that any entries were settled. If no start
appears, inspect the registered task action and Windows Task Scheduler Operational history.
Review check.log, predictions.log, grading.log, refresh.log and sync.log under the same
private folder. For authentication or quota errors check the affected agent's login and usage.
For GPT, `codex login status` must confirm ChatGPT sign-in. For stale
inputs inspect state.json fetched_at and the refresh job history. For Git errors inspect
both checkouts with git status -sb. Never reset, force push or discard pending events.
The next transaction retries a clean pending automated push. For network failures verify
access to GitHub, ESPN, Claude and Codex. The private runtime also holds per-day retry state and
structured NFL feeds. No automatic deletion is performed.

## Readable views (cloud scheduled tasks)

`shared/ledger_brief.py` turns the private ledger into an evening brief (`brief`), a morning
recap with every miss and the counterargument it carried (`recap`), and a self-contained HTML
dashboard (`dashboard`). It only reads the ledger. Its output holds private picks, so write it
to a temp folder outside this repository and never commit it here. Charts show projection and
actual against the line on the side picked (props and totals as % of the line, spreads in
points); they compute no prices, edges or stake sizes.

The dashboard page lives in `shared/dashboard_template.html`, beside the generator, which finds it
relative to its own file. Copy or extract the whole `shared/` folder, not only the Python file:
`dashboard` stops with an error if the template is missing or malformed rather than writing a
broken page. The generator fills two JSON blocks: `dash-data` holds `dashboard_data()` unchanged,
and `dash-meta` holds the build revision (a hash of the generator and template, the same on any
checkout of one commit) plus the latest pick logged and latest grade in the ledger. The page draws
its charts as inline SVG and loads no scripts from elsewhere; only the fonts are fetched, with
system fonts as the fallback. The page embeds every pick with its reasoning, so whoever can open
the published page can read all of it. Decide who that should be before changing where it goes.

Pre-pick player history on Picks by day needs the game logs: build them with `nba_game_logs.py` /
`nfl_game_logs.py` for the ledger's prop players and pass `--history nba=LOGS.json --history
nfl=LOGS.json`. Without it the page still renders and says the history is unavailable. Only games
that finished before each pick's `created_at` are shown. `--attribute ID=AGENT` credits an entry
with no author for that build only; the lasting fix is `bet_ledger.py attribute`.

## Run records

Every picks run leaves a line in `runs.jsonl` beside the private ledger (committed with it), so the
brief can tell "no run" from "ran, nothing logged": K7-predictions writes `ok`, `no_picks` (with the
model's summary) or `failed` for each due batch under the agent that ran it.
`bet_ledger.py add` records a CLI run per agent when it logs new entries.
A manual session that finds nothing records it with
`python shared/bet_ledger.py run --agent gpt --sport nba --summary "why nothing was logged"`.
Guard and schedule failures before any batch is due are not recorded (they would repeat every five
minutes); the brief reports those days as "no run recorded".
