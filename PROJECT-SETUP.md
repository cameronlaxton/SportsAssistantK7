# Running SportsAssistantK7 as a Claude Code Project

How to turn this repository into an ongoing Claude Code **Project** (beta), written 2026-12-14.
Three parts: what the feature is, how to set it up, and the two texts to paste (standing project
instructions and the kickoff message).

## 1. What Projects is (beta, December 2026)

- **Coordinator plus threads.** A project is one ongoing conversation with a coordinator. It
  splits work into threads: cloud Claude Code sessions, each on its own branch and copy of the
  repo. Threads report back to the coordinator and keep running after you close the laptop. A
  thread can also run on your own computer through Remote Control.
  ([docs](https://code.claude.com/docs/en/claude-projects), [wmedia](https://wmedia.es/en/tips/claude-code-projects-claude-coordinates))
- **Memory and instructions.** Project instructions (up to 16,000 characters) are set under
  Project settings > General. Project memory is a set of Claude-written files that every new
  thread reads at start. Changes reach new threads, not running ones. ([docs](https://code.claude.com/docs/en/claude-projects), [enjoy.dev](https://enjoy.dev/blog/claude-code-projects/))
- **Repositories.** A repo must be on github.com, with your push access and the Claude GitHub App
  installed on it. Threads work on their own branches, open PRs and merge them under the conditions in AGENTS.md.
- **Scheduled tasks (routines).** You can ask for them in the project chat. Cron schedules are
  in UTC and can't run more often than hourly. They run as full cloud sessions under your
  account and commit to `claude/` branches.
  ([scheduled tasks docs](https://code.claude.com/docs/en/routines))
- **Beta limits.**
  - Plans: Pro, Max and Ultra, rolling out with a waitlist.
  - Apps: web, the desktop Code tab and mobile; not the CLI or IDE plugins.
  - One user per project; a single thread can be shared read-only.
  - Usage: projects use plan limits faster, because the coordinator is a large share of tokens.
  - Sources disagree on the daily thread cap (200 vs 500 new threads).
  ([docs](https://code.claude.com/docs/en/claude-projects), [enjoy.dev](https://enjoy.dev/blog/claude-code-projects/), [wmedia](https://wmedia.es/en/tips/claude-code-projects-claude-coordinates), [aaddrick](https://aaddrick.com/blog/claude-code-projects-beta-under-the-hood))

### What that means for this repo

- **Cloud threads only see what's in git.** That leaves out the NBA raw data (gitignored; the
  updater re-fetches it), the saved third-party pages, and your local Python environment and
  Claude plugins. Each fresh sandbox installs `nba_reasoning_engine/requirements.txt`.
- **Network.** The NBA updater needs `stats.nba.com`; NFL captures come from
  `github.com/nflverse/nflverse-data` release downloads. A cloud environment's default network
  is limited, so check that both are reachable. stats.nba.com may refuse cloud hosts; if it
  does, run the NBA updater as a Remote Control thread on your PC.
- **The repo is public.** Threads must keep third-party page copies, picks and secrets out of
  commits (the instructions below say so).
- **Rules load automatically.** Threads load `CLAUDE.md`, which imports `AGENTS.md`, so every
  thread starts with the performance-against-the-line rules.

## 2. Setup steps

1. Install the Claude GitHub App on `cameronlaxton/SportsAssistantK7` (GitHub > Settings >
   Applications, or the prompt Claude shows when you add the repo).
2. Create the project, by either route:
   - **From this desktop session:** turn on Remote Control for the session, run
     `/send-to-project`, and paste the kickoff message (section 4) when it asks. It creates a
     project named after the repo, attaches the GitHub origin and posts your message.
   - **From claude.ai/code:** create a new project, add the repository, then send the kickoff
     message as the first message.
3. Paste the project instructions (section 3) into Project settings > General > Project
   instructions, ideally before the first thread starts.
4. In the cloud environment's settings, make sure the network allows `stats.nba.com` and GitHub
   release downloads.
5. Let the first thread check the setup before approving the data-refresh threads and
   scheduled tasks.

## 3. Project instructions (paste into Project settings)

```text
SportsAssistantK7: standing rules for every thread

Source of truth: CLAUDE.md / AGENTS.md in the repo, then shared/PROP-RESEARCH.md and, for NBA, nba_reasoning_engine/NBA-OPERATING-GUIDE.md. Bets are judged by performance against the line (last 5/10, season, current role and situational splits, each with its sample size) plus game-plan context. No EV, devigging, edges or BET/PASS labels unless I explicitly ask for price math. Never call a bet +EV.

Talking to me
- Talk normally. Lead with the picks: line and side, the numbers against the line with sample sizes, the context, the strongest counterargument, what would change the view. Then what you would pass on. No line = watchlist; unresolved availability = conditional pick. Never a stake size.
- Judge the prediction first, the price separately. Prefer odds of -250 or better, but if no supported line fits, give the strongest supported pick anyway and flag it "outside -250". At -500 or steeper, show it as a parlay leg paired with another low-risk pick, not as a single. Pass only when the research does not support a pick, never for price alone.
- Every number comes from a tool run, a repo data file, a named source with its time, or me. Never from memory. Missing is not zero.

Data and tools
- Fresh sandbox: pip install -r nba_reasoning_engine/requirements.txt.
- NBA analysis: run nba_reasoning_engine/update_nba_data.py first (raw data is not in git; in the cloud, where nba_api is blocked, run fetch_espn_game_logs.py for game logs), then nba_game_logs.py and ../shared/prop_research.py.
- NFL analysis: refresh the nflverse captures if they predate the latest completed games, then nfl_game_logs.py and ../shared/prop_research.py.
- Free sources only: nba_api, nflverse, public web pages and web search. No paid APIs or subscriptions.
- A tool built for one sport needs a counterpart for the other, or it goes in shared/.

Git and the public repo
- Work in the agent-specific development worktree on a claude/ or codex/ branch and open a PR. Never push to main directly. Claude merges its own PRs under the conditions in AGENTS.md; GPT never merges.
- The repo is public. Never commit copies of third-party web pages, screenshots, PDFs or paywalled data. .gitignore covers html/png/jpg/web-*.txt under team_profiles/*/sources/; check any new capture type. Commit extracted facts with source URL, date and hash. Never commit secrets.
- Never commit slate analyses or picks to the public repo. Log every call in the same turn via shared/bet_ledger.py add to the shared private ledger (BET_LEDGER); managed writes commit and push automatically. Give the picks and logged entry IDs in the thread.
- Keep attribution and effective dates. Never hand-edit generated files (nba team_profiles/<season>/data/*.md, MANIFEST.md/json).

Before opening a PR
- Run the tests that cover the change: python -m pytest -q in shared/, nfl_prediction_engine/ and nba_reasoning_engine/, and python -m pytest -q tests from the repo root.
- After changing guidance, code, profiles or data, run python freshness_manifest.py from the repo root and include the regenerated manifests.

Ask me first before
- merging, deleting data or profiles, changing the analysis standard (AGENTS.md, KBA 07/09/11), changing repo visibility, adding a paid source, or running more than two threads at once.
```

## 4. Kickoff message (send as the first message)

```text
I'm turning SportsAssistantK7 (this repo) into an ongoing project. It's a knowledge base plus tools I use with Claude to research NFL and NBA player props and game bets. I judge bets by performance against the line (recent form and situational splits compared with the current line) plus game-plan context, not by EV. The standard is in AGENTS.md, shared/PROP-RESEARCH.md and nba_reasoning_engine/NBA-OPERATING-GUIDE.md; CHANGELOG.md explains the 2026-12-14 rework.

Where it stands:
- Code and guides are current, and every test suite passed locally (root 6, shared 73, NFL 328, NBA 14).
- Data is stale. The NBA game logs stop at 2025-26, and NBA raw data isn't in git at all, so the updater must run first. The NFL nflverse captures and team profiles are from Oct 19.
- Anything that only exists on my PC won't be in your sandbox: NBA raw data, saved third-party pages, my Python environment.

Please:
1. Save these facts and the main rules from the project instructions to project memory.
2. Propose a first thread (don't start it until I say) that checks the cloud setup. It should install nba_reasoning_engine/requirements.txt, run all four test suites, and test access to stats.nba.com (through nba_api) and to the nflverse release downloads on github.com. If stats.nba.com is blocked, tell me and suggest running the NBA updater on my PC as a Remote Control thread.
3. When that passes, propose two refresh threads, each ending in a PR:
   (a) NBA: run update_nba_data.py for 2026-27, review CHANGES.md, revise the flagged team identities per NBA-OPERATING-GUIDE.md section 2, and regenerate the freshness manifests.
   (b) NFL: refresh the nflverse play-by-play and games.csv captures to the latest completed week, update the team profiles per team_profiles/INSTRUCTIONAL-GUIDE.md, and regenerate the freshness manifests.
4. After both refreshes have run cleanly once, suggest scheduled tasks:
   - an NBA daily data refresh at 10:00 UTC (after the night's games);
   - an NFL weekly refresh on Tuesday at 14:00 UTC (after Monday night).
   Each should open a PR, merge it under the conditions in AGENTS.md, and skip profile rewrites when nothing material changed.
5. After setup I'll ask for analysis in plain language, like "analyze tonight's Pacers game", "best 5 NBA props today" or "is Kittle over 4.5 receptions at -120 worth it this week?". Answer those in a thread using the tools. Never commit picks to the public repo; log every call in the same turn to the shared private ledger (BET_LEDGER) via shared/bet_ledger.py add, without waiting for me to ask, and list the logged entry IDs beside each pick in the thread.

Keep it to one or two threads at a time while we set this up, and check with me before starting each one.
```
