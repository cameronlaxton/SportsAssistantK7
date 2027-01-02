# Changelog

## 2027-01-02 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2027-01-02T09:03:11-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no identities, so none were revised.
- WAS roster: Anthony Gill and Tristan Vukčević are no longer on the nba_api roster.

## 2027-01-01 — -250 is a preference, not a requirement

- At the user's request, the prediction and the price are now judged separately. Research alone sets the stance and
  whether there is a pick. Odds of -250 or better are preferred; if no supported line fits, the strongest supported pick
  is given anyway and flagged. Passing is only for weak research, never for price. This replaces yesterday's "if they do
  not hold up, pass". The rule is "Price preference" in `shared/PROP-RESEARCH.md`; the other guides and both scheduled
  prompts match it.
- Also at the user's request, a pick at -500 or steeper is a parlay leg, not a single. It is still logged and graded, but
  labeled "parlay leg" and shown with another low-risk pick. The exact -500 cutoff is our reading of the user's example.
- The ledger writes "outside -250" beside the odds of such a pick in `bet_ledger.py add`, REPORT.md, the brief and the
  recap. The dashboard shows no prices, so it has no flag. Scheduled runs still list them in `gaps`.

## 2027-01-01 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2027-01-01T09:02:56-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged GSW and WAS.
- GSW identity revised: Anthony Davis arrived and Draymond Green, Moody and Porziņģis left in the trade completed
  December 31. All team numbers predate Davis; Curry, Melton and Butler availability updated.
- WAS identity revised: the other side of the same trade. Frontcourt roles now lead with the seven games without Davis.

## 2026-12-31 — Picks aim for odds of -250 or better

- At the user's request, every pick now aims for -250 or better (-110 and +120 fit, -300 does not): both agents, both
  sports, all markets. When a line costs more, look for another line on the same idea and rerun the numbers there; if they do not
  hold up, pass. A target, not a ban. The full rule is "Price target" in `shared/PROP-RESEARCH.md`; AGENTS.md, KBA 09 and 11, the
  NBA guide and the project instructions point to it. Before this, price was "not a filter": 27 logged singles were
  steeper than -250, 11 of them on Dec 31.
- Both scheduled prompts carry the target. Steeper picks are still logged, listed in the run's `gaps`, and noted by
  `bet_ledger.py add`. Prices that steepen after a pick is logged change nothing.

## 2026-12-31 — Late reviews no longer call a player unchecked when the official report settles him

- On the first day with the host-read injury report, most late reviews still came out `unconfirmed`: the model listed the
  prop's own player as unchecked, though both teams had submitted and he was not on the report. The host now gives
  the model his status and takes a name off that list when the report settles it and no news it found disagrees.
- A scheduled pick whose price is not from the last hour is logged without the price, as a watchlist or conditional pick, instead
  of being dropped (15 were on Dec 31). `gaps` names it. A revision with an old price stands without the price too.

## 2026-12-31 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-31T09:03:32-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged TOR only.
- TOR identity revised: the flag was Tyreke Key's two-game minutes average, but the profile predated Barnes's knee
  strain, Leonard's knee surgery and Quickley's finger sprain. Offense, defense, rotation and prop notes now use 33 games.

## 2026-12-30 — The worker reads the official NBA injury report for both agents

- Claude could not open the official PDF in any scheduled run on Dec 29 and 30, and GPT often read an older edition,
  so every NBA pick was conditional. The host only checked that the PDF opened, then passed on the link. It now reads the
  newest edition itself, in memory, and gives both agents the rows for their games.
- Picks lose the blanket "unverified" condition only when both teams have submitted and the edition is at most an
  hour old. Players listed out are not logged; questionable, doubtful and probable ones carry a condition by name.
- The late review checks a pick's named players against the report.
- An edition that is not posted yet answers 403, which the old check treated as a fault instead of stepping back.
- New requirement for the worker's Python: `pypdf`. Without it the old behavior applies.

## 2026-12-30 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-30T09:03:22-05:00; all 30 team data files,
  the schedule and manifests regenerated. Nine games were added (18 teams).
- CHANGES.md flagged no team for review, so no identity was revised.

## 2026-12-29 — NFL weekly refresh through Week 16

- `update_nfl_data.py --season 2026` saved play-by-play, schedule and FTN charting captures dated 2026-12-29
  and rebuilt the 32 team data pages and INDEX.md. Latest complete week: 16.
- All 32 `team_profiles/2026/current/` profiles gained a game and were revised: numbers and ranks from the new
  pages, next game, and availability from the NFL injury report, club reports, the nflverse roster file and dated news.
- Two games have now been played since the Dec 16 review, so its metric falsifiers were checked on Weeks 15–16.
  Those met are named in each profile and dropped from its weaknesses; new ones name the weeks they cover.
- NFL.com's Week 17 injury page still showed the Week 16 report. Only BAL and CIN (Thursday) had posted a Week 17
  report, an estimate from walkthroughs; other Week 17 availability is UNVERIFIED unless a dated source is cited.
- Main reason for each revision:
  - ARI: Beck keeps the job; Love back in a split. ATL: Jones' first start, without London and Bi.Robinson.
  - BAL: pass rush first over the last 4; Hill close to a split with Henry. BUF: offense first, defense near last.
  - CAR: run-defense falsifier met. CHI: Monangai MCL sprain returns the backfield to Swift; Loveland back.
  - CIN: Perine's 137 yards with C.Brown out; explosives allowed last. CLE: Judkins back; Sanders sacked seven times.
  - DAL: Lamb concussion; Ferguson on injured reserve. DEN: offense up to fifth over the last 4; Bryant leads targets.
  - DET: defense fourth over the last 4; Branch hurt. GB: Jacobs' volume up; pass-defense falsifier met.
  - HOU: offense 27th, defense third over the last 4. IND: five turnovers; pass rush up.
  - JAX: Lawrence back; Dobbins a real second back. KC: Walker's lead role grew; offense faded.
  - LV: Bowers leads targets; Washington and Thomas concussions. LAC: offense mid-table over the last 4.
  - LA: defense 28th over the last 4; Adams doubtful to return. MIA: Willis out for the season.
  - MIN: second straight loss; turnovers. NE: DeVito benched in a 0-34 loss; Maye not practicing this week.
  - NO: run-game falsifier met; Shough out again. NYG: McCarthy thumb; three falsifiers met.
  - NYJ: defense first over the last 4; Klubnik in for Smith (MCL). PHI: Barkley and Milton out for the season.
  - PIT: Allar replaces Howard. SF: Evans and Samuel out in the second loss. SEA: offense second over the last 4.
  - TB: Tucker is the lead back; defense recovered. TEN: Tate out; pass defense improved.
  - WAS: Croskey-Merritt has the backfield; run game third over the last 4.

## 2026-12-29 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-29T09:03:33-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged DEN only.
- Denver Nuggets identity revised: flagged because DeMar DeRozan was waived Dec 28. The review also covers the six
  games since the Gordon trade newcomers debuted, the defense moving from 22nd to 15th, and Jones Jr.'s adductor
  strain with Hachimura, Brazile and Spencer Jones out Dec 28.

## 2026-12-28 — Scheduled runs research players without a projected volume

- The scheduled worker dropped every prop candidate that had no projected volume, though the guides ask for one only
  when current reporting supports it. Claude's NBA runs skipped nearly 600 candidates (retries included), almost all
  for this, from Dec 26 to Dec 28. Volume is now optional; `prop_research.py` projects from the player's own recent and season volume when none is given.
- Common stat names ("PTS", "3PM", "Rushing Yards") are read as the builders' names; an unknown one is refused instead
  of returning empty tables. Candidates that still get no research are listed with the reason in the run's `gaps`.
- A spread or moneyline pick whose side is the team's abbreviation is logged instead of dropped.
- Picks that were not logged come first in `gaps`, and a long list says how many it leaves out. A price that turns an
  hour old just before publishing drops that pick, not the whole run.

## 2026-12-28 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-28T09:03:17-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged ATL only.
- Atlanta Hawks identity revised: flagged for Jalen Wilson's last-10 minutes (4.2 -> 9.6, one 26-minute game).
  The review also records the seven games without Jalen Johnson, the defense slipping from 5th to 7th, and
  Johnson, McCollum, Wiggins and Kispert out Dec 27.

## 2026-12-27 — Scheduled runs finish with what they have

- A scheduled run that found markets no longer fails because something else is missing (inactives not posted, team
  totals, alternate prices). It finishes and records the missing items as `gaps`. 87 of the 116 NFL runs that failed
  from Dec 17 to Dec 27 had stopped this way.
- NFL picks are conditional until the official inactives have been read for every game in the batch. The NFL final
  review opens 75 minutes before kickoff instead of 90, so the inactives are up.
- One pick that cannot be logged is left out and listed instead of failing the whole run and its reviews.

## 2026-12-27 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-27T09:02:38-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged WAS only.
- Washington Wizards identity revised: flagged for John Ukomadu's last-10 minutes (1.8 -> 7.0, one 17-minute
  game). The review also records interim coach Adam Caporn, Will Riley's larger role, and Davis and George out Dec 26.

## 2026-12-27 — A review no longer confirms a pick it could not check

- The scheduled review looks up each player whose news would cancel a pick. If one has no same-day sourced status,
  the review is recorded as `unconfirmed` and names him; the pick is still graded. Both agents, NBA and NFL.
  Requested by the user after a Dec 25 pick was confirmed without its two named players being checked.
- The brief and dashboard mark such picks "unconfirmed".

## 2026-12-26 — Grade picks that a name or a bad box score left open

- Player lookups ignore accents, so "Jokic" finds NBA.com's "Jokić" in game logs, prop research and grading.
- When NBA.com's box score does not add up to the confirmed final, the grader uses ESPN's box score if that one
  matches; otherwise the pick stays open and the log names the game. NBA.com's MIN @ MIL on 2026-12-23 is 25 points
  short, which had left three picks open without a message.
- Saved game context skips such a box score too and takes ESPN's.

## 2026-12-26 — Bets the user supplies are graded as given

- A single with `from_user: true` is left out of the scheduled final review, which can otherwise withdraw (void) it.
- New `bet_ledger.py reinstate` puts back supplied bets that a review withdrew. The review and the void stay in
  the history. An agent's own withdrawn picks stay void, and a graded supplied bet cannot be withdrawn.

## 2026-12-26 — Claude merges its own PRs

- AGENTS.md replaces "Never merge": Claude, including its scheduled NBA and NFL refreshes, merges its own PRs once
  tests pass, there are no conflicts, automatic review is done and no must-fix finding is open. GPT never merges.
  PROJECT-SETUP.md matches. Requested by the user.

## 2026-12-26 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-26T09:03:23-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no team for identity review (ten teams added
  one game; MIA offensive rating rank 5 -> 10; Gary Trent Jr. removed from MIL and added to POR), so no
  identity was revised.

## 2026-12-26 — NBA play-type shares: missing is not zero

- In the Dec 26 fetch, 11 play-type rows each for Boston and Miami had a 0 share next to real possession counts.
  `update_nba_data.py` now shows such a share as n/a and orders play types by possessions.

## 2026-12-25 — Save what each graded game was like

- New `shared/game_context.py` saves the actual conditions of every game with a graded pick, won or lost, to
  `context.jsonl` in the private ledger repository: NFL weather, roof, margin, overtime and team volume from
  play-by-play; NBA possessions, margin, overtime, back-to-backs and the picked player's minutes from game logs.
- Daily grading runs it after the grades and fills in earlier games on its first run. Its failure never blocks grading.
- REPORT.md gains "Results by what the game was like", with overs and unders apart and the number of games shown.
  `show` lists past picks under a condition; `note` saves a cause a public source confirms.

## 2026-12-25 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-25T09:03:12-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no team for identity review (no team added a
  game since the 2026-12-24 fetch; the only change listed is CHI removing Drew Peterson), so no identity
  was revised.

## 2026-12-24 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-24T09:03:00-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no team for identity review (one more game
  played for every team; rank moves of 5+ for ATL, CHI, DEN, MIA and PHX did not trigger a review), so no
  identity was revised.

## 2026-12-24 — Withdrawn and failed-condition picks grade void

- A pick its agent withdraws at the final review is voided in the same write, and a pick whose stated
  condition failed is void too. The rule ignores the result: wins are voided like losses.
- New optional `requires` on singles (`{player, status: plays|out}`) states a condition the grader can check.
  `settle_ledger.py` voids the pick when it failed, from NBA game logs or nflverse snap counts (downloaded
  only when a pick needs them), and leaves it open when the data cannot answer. Manual `settle` skips such
  picks unless `--requires-met ID` says the condition was checked.
- `bet_ledger.py void` takes `--kind withdrawn|failed_condition` and `--source`. It refuses to void a graded
  pick as withdrawn when no withdrawal is on record. The recap lists each void with its reason.

## 2026-12-23 — NFL weekly refresh through Week 15

- `update_nfl_data.py --season 2026` saved play-by-play, schedule and FTN charting captures dated
  2026-12-23 and rebuilt the 32 team data pages and INDEX.md. Latest complete week: 15 (16 of 16 games
  in play-by-play). A first attempt lost the schedule download to a connection reset; the rerun succeeded.
- All 32 `team_profiles/2026/current/` profiles gained a game and were revised: numbers and ranks from the
  new pages, weaknesses with falsifiers, next game, and availability from the NFL injury report, the
  nflverse roster file and dated news. Metric falsifiers need two games; only one has been played since the
  last review, so none could trigger. Week 16 practice reports were posted for 12 teams; for the other 20,
  Week 16 availability is UNVERIFIED.
- Main reason for each revision:
  - ARI: C.Beck starts Week 16 (Slovis abdominal). ATL: D.Jones becomes the starter; London and Bi.Robinson hurt.
  - BAL: Bateman on the exempt list, Flowers' share up. BUF: pass defense slipped, passing offense recovered.
  - CAR: first in offense EPA/play over the last 4, run defense last. CHI: Monangai leads the backfield, defense eased.
  - CIN: pass defense now a weakness; C.Brown ankle. CLE: R.Sanders and Sampson carry with Judkins out.
  - DAL: success rate allowed last over the last 4. DEN: Bryant leads recent targets; McGlinchey ankle.
  - DET: St. Brown ribs; run defense softened. GB: Kraft likely done, Jacobs back in the lead role.
  - HOU: offense collapsed over the last 4; Montgomery on injured reserve. IND: Allen and Downs no longer Colts.
  - JAX: Ewers started Week 15, Lawrence expected back; new left tackle. KC: K.Walker retook the backfield.
  - LV: Bowers' target share recovering. LAC: interim play-caller Shane Day; Hampton's share up.
  - LA: Corum took over the backfield; Adams back at practice. MIA: Willis replaced McCord.
  - MIN: pass defense back to first. NE: DeVito 3-1 as starter, defense carrying the team.
  - NO: Rattler in place of Shough. NYG: run game up, pass defense last over the last 4.
  - NYJ: run defense recovered. PHI: McKee replaces Milton. PIT: Howard replaces Rudolph; Rodgers was released.
  - SF: pass rush up; Evans' Achilles. SEA: Charbonnet concussion. TB: Tucker leads with Irving out.
  - TEN: pass defense off the bottom; Tate ankle. WAS: defense improved; Diggs and Burks not practicing.
- `nfl_team_data.py` and `nfl_game_logs.py` now count rest days from game dates. The nflverse schedule file
  keeps the original rest values when a game is moved: it listed CIN, IND, MIN and WAS with 7 days' rest for
  Week 16 instead of 6. Those four data pages were rebuilt from the same captures on 2026-12-24.
- Review fixes in the CAR, IND, PHI, TB and WAS profiles: team and window labels on passing and defense figures,
  Hurts' season-ending status restored, and Week 13 quarterback workload separated from the listed start.

## 2026-12-23 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-23T09:03:39-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no team for identity review (games-played
  increments for DAL, DET, GSW, OKC, TOR and WAS only), and no identity was revised for them.
- `brooklyn-nets.md` revised to clear the review flagged by the 2026-12-22T21:52:04-05:00 run: opponent
  eFG% rank improved, Murphy and Poole now have Brooklyn games, and the Jefferson and Bilodeau minutes jumps
  come mostly from one short-handed game.

## 2026-12-22 — NBA data refresh after missed runs

- The 2026-12-21 and 2026-12-22 9:00 AM refresh runs failed to start (Claude usage limit), so the last
  NBA fetch was 2026-12-20T10:43:45-05:00 and every K7-predictions run on 2026-12-22 raised
  `NotReady: Stale NBA release or missing logs`. `update_nba_data.py --season 2026-27` re-run by hand,
  fetched 2026-12-22T21:52:04-05:00; all 30 team data files, the schedule and manifests regenerated.
  CHANGES.md flagged BKN for identity review; no identity was revised in this run.
- New `update_nba_data.py --fetch-only [--if-stale]`: an unattended fetch that writes only gitignored files
  (raw tables, game logs, `fetch_stamp.json`) and leaves state.json and CHANGES.md alone, so identity-review
  flags survive until a full run. `shared/daily.py` `nba_ready` takes the newer of state.json and
  fetch_stamp.json. `install_daily.ps1 -Install` registers the Windows task `K7-nba-fetch` (9:25 AM, every
  30 minutes for five hours) to run it without Claude.

## 2026-12-20 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-20T10:43:45-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no team for identity review (games-played
  increments for 8 teams; ORL forced-TOV% rank move 16 -> 22 and TOR roster swap, Tyreke Key added and
  Kevin McCullar Jr. removed, did not trigger a review), so no identity was revised.

## 2026-12-19 — Research and ledger guidance cleanup

- Align the scheduled board schema with ledger validation: agent singles need a numeric projection
  and method, explicit factor weights and sample sizes when applicable, and the full set of factor kinds.
- Correct stale setup and dashboard guidance; maintain the dashboard roadmap in one place.
- Separate dated NFL profile scripts and matchup scripts and the retired NBA research session from
  active tools. Keep current capture and ratings tooling, the dated evidence and regression coverage.
- Keep the standalone simulation toolkit for sandbox use; preserve the root freshness inventory's
  active guidance/code hashes. No changes to statistical releases or historical ledger records.

## 2026-12-19 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-19T10:49:45-05:00; all 30 team data files,
  the schedule and manifests regenerated. CHANGES.md flagged no team for identity review (games-played
  increments for 24 teams; listed rank moves for BKN, HOU, MEM and ORL did not trigger a review), so no
  identity was revised.

## 2026-12-18 — Picks dashboard redesign

- `shared/dashboard_template.html` rewritten as four pages (Overview, Picks by day, Ledger, Forecasts)
  with shared filters; see `shared/DASHBOARD.md`. Picks by day shows each pick's reasoning verbatim,
  its Factors and sources, and pre-pick player history; the Ledger carries no lines, prices, ROI or EV.
- `shared/ledger_brief.py`: new `dashboard_data()` shape (`bets`, `agents`, `issues`, `first_day`);
  `--history SPORT=PATH` for pre-pick game logs; `--attribute ID=AGENT` for one build. Only Claude and
  GPT are drawn; an entry with no author is reported as a data issue. Local file paths in a grade
  source are not shown. Unused helpers of the old page removed.
- `shared/bet_ledger.py attribute`: credits an entry logged without an author, as an `annotate`
  event that existing readers already fold; refuses to change an author already set.
- Roadmap (`DASHBOARD.md`, `PROP-LAB.md`): Prop Lab paused at Phase 1.5; conditional pair relationships
  specified as the first item when it resumes; each Next item names its question and a revisit
  milestone; simulation scores skipped for now.

## 2026-12-18 — NBA daily data refresh

- `update_nba_data.py --season 2026-27` fetched 2026-12-18T10:34:18-05:00; all 30 team data files
  and manifests regenerated. CHANGES.md flagged no team for identity review (only games-played
  increments for ATL, DAL, DEN, IND, PHI, POR), so no identity was revised.

## 2026-12-18 — Dashboard roadmap (docs only)

- New `shared/DASHBOARD.md` (what the Picks dashboard shows) and a roadmap section in
  `shared/PROP-LAB.md`: the same Now / Next / Later list in both, each item marked Implemented,
  In review or Proposed, plus the design-freeze stance. No code changed.

## 2026-12-18 — Prop Lab player selection (Phase 1.5)

- `shared/prop_lab.py` (snapshot `lab_version` 2): every resolved player in the logs forms a player
  pool, apart from the starting `--leg` selections. `--roster` sets current teams from a roster
  snapshot (nba_api `all_players.json` or a plain `{players: [...]}` file) by player id; games keep
  the team the player was on. `--matchup "AWAY at HOME"` orders the teams; rotation flag per player.
  Pair history (teammate and opponent games, team meetings) joins the page's self-check. A repeated
  player and stat is refused. New `selectors` command lists both rosters for the builders.
- `prop_lab_template.html`: player search, team-grouped menus with rotation players first, add and
  remove legs (1 to 6), duplicate guard, Shared-game history panel. The embedded snapshot is packed
  (a 35-player, two-team, two-season page is about 0.5 MB).
- Both game-log builders stamp gaps with their season and combine `--player`, `--players-file`
  and `--slate` by player ID. NFL slates retain play-by-play names. NBA slates use the latest
  name for each ID, prefer the game-log provider's schedule and fall back to latest logged
  teams when the roster is missing or incompatible.
- Explicit slate legs open on their matching game and remain its starting legs when switching
  matchups. Prop Lab rejects legs that span games.
- Daily slate page: `prop_lab.py build` turns slate logs into one page with a matchup menu, each game
  with its own starting legs. `shared/daily.py` rebuilds
  `_analysis_runtime/prop-lab/today/prop-lab.html` after each grading run; a day without games keeps
  the previous page, marked Earlier slate.

## 2026-12-18 — Cloud NBA game logs

- New `nba_reasoning_engine/fetch_espn_game_logs.py`: ESPN player box scores and schedules from the
  sportsdataverse-data GitHub releases (github.com downloads work in the cloud; nba_api does not).
  Writes the `game_logs_<season>.json` and schedule that `nba_game_logs.py` already reads, plus
  `espn_source.json` (URLs, bytes, sha256, latest game date). `update_nba_data.py` stays the PC path.
- `nba_game_logs.py` labels ESPN-sourced logs as such while `espn_source.json` still matches them.
- `shared/settle_ledger.py` (NBA): when the nba_api logs are missing or end before the newest open slate,
  grades from ESPN box scores (downloaded in memory, nothing overwritten) if they go further; each
  settlement's `source` says "ESPN player box scores ..." or "nba_api league game logs ...". ESPN rows
  carry `TEAM_SCORE`, so game results and `team_points` use the final score even when a player row is missing.
- Checked against the PC's nba_api logs: box-score stats equal for all but 10 of 8,383 shared 2026-27
  player-games (rebound/steal/turnover corrections of 1); differences listed in the PR.

## 2026-12-17 — NBA daily refresh

- Reran `update_nba_data.py --season 2026-27` (fetched 2026-12-17T12:52:46-05:00). CHANGES.md flagged DEN and LAC.
- Denver identity: Aaron Gordon and Zeke Nnaji traded to the Clippers for Rui Hachimura, Derrick Jones Jr. and
  Kris Dunn (Nuggets release, 2026-12-16); rotation, offense and prop notes rewritten, stats refreshed.
- Clippers identity: same trade from the other side; departing 30.9 points and 81 minutes a game noted, stats
  refreshed.
- Other 28 identities keep their 2026-12-14 review.

## 2026-12-16 — Suggestion ledger

- New `shared/bet_ledger.py` (both sports): logs every pick, conditional pick and watchlist idea
  (props, spreads, totals, moneylines, team totals) and anchor/multi-leg parlays built from logged
  singles; settles them from `nba_game_logs.py` / `nfl_game_logs.py` output or a sourced box
  score; records closing lines; reports shadow results by sport, market, stance and status, with
  parlays apart from singles.
- Closing-line value, including the power devig of closing prices, lives only in the grading
  report (approved 2026-12-14); it never appears with a pick.
- Ledger data defaults to the git-ignored `ledger_data/`; picks stay out of the public repo.
- Every entry is graded on whether its side hit, priced or not; watchlist entries count fully.
- Required structured `factors` (kind, toward/against, weight, sample size) and optional
  `projection` on every entry; the report breaks results down by factor and shows projection
  error. `annotate` adds them before a result.
- `shared/settle_ledger.py`: scheduled settling from the repo's own NBA logs and nflverse captures.
- Guide: `shared/PROP-RESEARCH.md` Step 4. Tests: `shared/tests/test_bet_ledger.py` (fictional).

## 2026-12-16 - Scheduled refreshes and current-season NFL profiles

- Added `nfl_prediction_engine/NFL-OPERATING-GUIDE.md` (§2 weekly profile update) and 32 written current-season
  profiles in `team_profiles/2026/current/`, built on the `nfl_team_data.py` pages through Week 14. The October
  release profiles stay as the hash-verified baseline. `freshness_manifest.py` inventories `current/*.md` and
  lists them in NFL CURRENT.md.
- Reran `update_nba_data.py` (fetched 2026-12-16T17:23:28-05:00). CHANGES.md flagged no identities, so
  identities keep their 2026-12-14 review.
- Cam's PC runs the NBA refresh daily and the NFL refresh weekly (Tuesday) as Claude desktop scheduled tasks;
  each opens or updates a pull request and never merges.

## 2026-12-16 - NBA data refresh and current-season identities

- Ran `update_nba_data.py` from a home connection (stats.nba.com refuses cloud IPs). The data layer, schedule and CHANGES.md now carry the fetch of 2026-12-14T23:15:52-05:00, covering each team's 23 to 27 games.
- CHANGES.md flagged all 30 teams. Each identity keeps the Pete Ratings results line, adds current-season offense, defense, rotation, weaknesses (each with a falsifier) and prop notes from that data and the December 14 official injury report, and keeps the October report below for its sourcing.
- `freshness_manifest.py` labels a results line as companion data when the identity already uses the same season's stats, instead of calling the identity's window historical.

## 2026-12-14 - Profile retention and NBA form

- Removed local HTML, text copies and screenshots. NFL web captures now live only
  in process memory. Source references, checksums and structured statistics remain.
- For the dated Week 5 and Week 6 MNF fetchers, pass `--build` to consume pages in
  the same process. For separate historical commands, `PROFILE_REPLAY_WEB=1` permits
  HTTPS retrieval from trusted source manifests. Changed or unavailable pages stop
  verification. The original web bodies cannot be reconstructed from their hashes.
  Historical Week 2 and 3 scripts that required manual text dumps cannot replay
  those inputs. The published profiles and statistical releases remain intact.
- Added results through December 13 to all 30 NBA identities using Pete Ratings.
  The NBA API was unreachable. Generated data, rotations, schedule and the tactical
  reviews below each form summary retain their October evidence dates.
## 2026-12-14 — NFL data refresh through Week 14

- **New `nfl_prediction_engine/update_nfl_data.py`:** the NFL counterpart of
  `update_nba_data.py`. Downloads nflverse play-by-play, `games.csv` and FTN charting into
  `team_profiles/<season>/sources/` under the capture_lib rules (bytes never replaced, per-file
  `.metadata.json`, failed fetches recorded with an explicit last-known-good) and writes
  `nflverse-source-manifest.json` with week-by-week coverage: scheduled, final and present in
  play-by-play, the latest complete week and games still pending. Signed redirect URLs are not
  recorded. Offline tests in `tests/test_update_nfl_data.py`.
- **Captures 2026-12-14 (23:19 UTC):** 2026 play-by-play covers Weeks 1–14 (Week 14 Sunday
  complete; Monday's PIT at JAX pending). Week 13 is the latest complete week. FTN charting
  lags (Week 14: 1 game charted). The 2025 play-by-play capture from 2026-10-19 is unchanged.
- **New `nfl_prediction_engine/nfl_team_data.py` (generated team data pages):** one page per
  team in `team_profiles/2026/data/` plus `INDEX.md`, through Week 14, from nflverse only:
  results against the closing spread and total, offensive and defensive efficiency with league
  ranks (season and last 4 games), PROE, neutral tempo, sack/explosive/turnover rates, QB,
  rushing and receiving usage with last-4 shares, FTN motion/play-action/four-man-rush rates
  with games charted, and the next game with its schedule line. `update_nfl_data.py` rebuilds
  them after each capture. Offline tests in `tests/test_nfl_team_data.py`.
- **Written profiles not refreshed:** 30 remain on the Week 5 release (Weeks 1–4), SF and WAS on
  Weeks 1–5; their provider inputs (Sumer, Sharp, NFL.com, team sites) are not reachable from
  the cloud environment. The profiles README is part of the published release and stays as is;
  INSTRUCTIONAL-GUIDE.md points to the data pages for current numbers.

## 2026-12-14 — Performance against the line, shared tools, public repository

### Why

Bets used to be found and ranked by expected value: devigged prices, shrinkage, edge thresholds
and a model BET/PASS label. The new standard judges every bet by **how the player's or team's
actual production compares with the current line**, recently and in situations like this game,
plus the **game plan and context** that say whether it should repeat. Price math still exists, but
only when explicitly asked for. Pre-change copies of the 20 affected files are in
`_archive/model-value-2026-12-14/`.

### How analysis works now

- **Evidence:** last 5, last 10, season and current-role windows, and situational splits. The
  splits cover same opponent, prime time or national TV, home/away, division, rest or
  back-to-back, favorite/underdog and spread band, same quarterback, with/without a key teammate,
  and groups of similar defenses.
- **What every window shows against the line:** games, average, median, range,
  over/push/under, and the average's distance from the line. A short summary says how many
  windows have their median and average above or below the line.
- **Context layered on top:** scheme, how the defense treats the role, injuries and usage shifts,
  the expected script from the spread and total, weather, rest and pace.
- **The call:** strong / solid / lean / watch / pass, conditional when key availability is
  unresolved, with the strongest counterargument and what would change the view. A missing line
  makes it a watchlist idea.
- **Honesty rules kept:** missing is not zero, sample sizes are shown beside every split, no
  cherry-picking, historical hit counts are not probabilities, and no "+EV" claims.

### Guidance rewritten

- `AGENTS.md`; `_core_kb/` KBA 00, 02 (now "Form, Recency, and Situational Splits"), 03, 07, 09,
  10 and 11 (new paste-in assistant instructions); optional-use notes added to KBA 01 and 08.
- `nba_reasoning_engine/NBA-OPERATING-GUIDE.md` (matchup and best-N workflows use the shared tools).
- `nfl_prediction_engine/NFL-MODELS.md`: models are optional, and the ratings projection is one
  context lens.
- KBA 05 and 06: KBA 06's general prop recipe is now line, recent, situational, opportunity and
  projection, context, call.

### Tools

- **`shared/prop_research.py` (report 2.0.0)** works for any sport. It covers situational splits
  from game-log tags, line comparison at each line, reference lines without prices, an optional
  volume × rate projection, an analyst call with game-plan context, and a quick command-line
  mode (`--logs --player --stat --line --suggested --situation --volume-stat`). It reports games
  left out by the analysis cutoff, and per-game split detail is capped at 12 in the readable
  report (the JSON keeps every game). EV runs only with `value_check`.
- **`nfl_prediction_engine/nfl_game_logs.py` (new):** per-player NFL game logs from free nflverse
  play-by-play and `games.csv`. Tags cover opponent, venue, prime time (kickoff 7 pm ET or
  later), slot, division, spread, implied total, result, rest, QB, coach, roof and weather.
  Games with no play-by-play event are listed as gaps, never zeros.
- **`nba_reasoning_engine/nba_game_logs.py` (new):** the NBA counterpart, with the same output
  format. Tags cover opponent, venue, result, rest and back-to-back, national TV and tip time
  (from the downloaded league schedule), with/without named teammates, and custom date groups.
  Missed games are gaps.
- **Retired:** `nba_prop_projection.py` (its role is covered by the two builders plus
  `prop_research.py`); archived.
- **New `shared/` folder** for everything both sports use: `prop_research.py`, `PROP-RESEARCH.md`
  (formerly `nfl_prediction_engine/NFL-PROP-RESEARCH.md`), the optional price tools
  `track_a_evaluator.py` and `sim_toolkit.py`, their tests and a fictional example board. Sport
  folders now hold only sport-specific data, builders and profiles. Rule: a tool for one sport
  needs a counterpart for the other, or it belongs in `shared/`.

### Verification

- **Tests:** root 6, shared 73, NFL 328, NBA 14, all passing, plus the 50-check `sim_toolkit`
  self-test.
- **Real-data checks:** `nfl_game_logs.py` on the Oct 19 nflverse captures and `nba_game_logs.py`
  on the 2025-26 logs, each fed through `prop_research.py` from its sport folder.
- **Freshness inventory** (`MANIFEST.md`/`.json`) regenerated, now including `shared/`.

### Repository

- Published publicly at https://github.com/cameronlaxton/SportsAssistantK7.
- **Kept out of git:** Python environments, the bundled runtime, NBA raw data (re-fetched by
  `update_nba_data.py`), and saved copies of third-party web pages and screenshots
  (copyright/terms). Their hashes and retrieval metadata are committed.
- No Omega references; no secrets found.

### Known gaps

- **Stale data:** NBA logs on disk are 2025-26 only (fetched 2026-10-19); NFL captures are dated
  2026-10-19. Refresh both before live use.
- **Dated scripts:** older scripts in `nfl_prediction_engine/` and `review_artifacts/` predate
  `shared/` and need `..\shared` on `PYTHONPATH` to rerun (see `NFL-MODELS.md`). The two dated
  NBA research scripts import the retired projection tool.
- **Legacy names:** `track_a_evaluator.py` keeps its legacy name. KBA 05 and 06 cover both sports
  but still sit in `nfl_prediction_engine/`.
- **Data limits:** NFL play-by-play cannot show an active player with no target or carry
  (confirm before adding a zero). NBA national-TV tags exist only for seasons whose schedule has
  been downloaded.
