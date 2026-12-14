# NFL Persistent Team Profiles — Week 4 Readiness

Updated October 3, 2026. All 32 active profiles use completed regular-season Weeks 1–3 as the common statistical sample for Week 4 matchup research. Pittsburgh–Cleveland already finished on Thursday; those profiles now label the fixture as historical and show current records separately. Each profile follows the [six-section instructional guide](INSTRUCTIONAL-GUIDE.md). Prior weekly profiles remain in [archive/week-3](2026/archive/week-3/), and copies from before this verification pass are preserved in [the October 3 archive](2026/archive/week-4/pre-oct3-refresh/).

The ranks below are Python sorted from the [saved SumerSports offense](2026/sources/web-offense-2026-10-01.txt) and [defense](2026/sources/web-defense-2026-10-01.txt) captures. Lower defensive *allowed* EPA is better; displayed-value ties share ranks. [Week 3 game reviews](https://perthirtysix.com/nfl/reviews/2026_03_LAC_BUF) and [Sharp's trench tables](https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/) are distinct provider series and are not blended with Sumer cumulative EPA. [The Python audit](2026/sources/audit_week3_profiles.py) checks the 32 active profiles against those saved values.

The October 3 pass added PROE, explicitly defined neutral game-clock tempo, FTN four-man rush rates and reconciled team dropback counts for all 32 teams, plus verified 20+ reception counts for all 118 retained player rows. Coaching staffs, team-published depth charts and NFL practice/game designations were refreshed. The incompatible Darren Waller row was removed; Zay Flowers and Deebo Samuel route/YPRR issues and the Khalil Shakir yardage conflict are documented. Both the original profile audit and the [October 3 source audit](2026/sources/oct3-audit-result.json) pass. See the [verification report](2026/sources/OCT3-VERIFICATION.md) for definitions, evidence, corrections and remaining gaps.

Three games remain noise dominated. Route share remains **UNVERIFIED** because the current public FTN charting feed does not contain all-player routes run, and the separate participation release stops at 2025. The verified dropback denominators are saved for a compatible numerator. Game-day actives remain pending; Monday game designations may still change. New England's first RG slot is blank in its official chart and is explicitly unresolved. These limitations permit conditional matchup research but must remain visible in projections.

## Pass 1. NFC West

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Los Angeles Rams | 1–2 | -0.03 (T-16/32) | -0.11 (T-7/32) | [los-angeles-rams](2026/los-angeles-rams.md) |
| San Francisco 49ers | 3–0 | +0.32 (1/32) | -0.04 (15/32) | [san-francisco-49ers](2026/san-francisco-49ers.md) |
| Seattle Seahawks | 2–1 | +0.02 (10/32) | -0.21 (T-1/32) | [seattle-seahawks](2026/seattle-seahawks.md) |
| Arizona Cardinals | 1–2 | +0.00 (T-13/32) | +0.10 (28/32) | [arizona-cardinals](2026/arizona-cardinals.md) |

## Pass 2. NFC East

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Dallas Cowboys | 1–2 | +0.13 (4/32) | +0.14 (T-31/32) | [dallas-cowboys](2026/dallas-cowboys.md) |
| New York Giants | 2–1 | -0.08 (T-18/32) | +0.08 (27/32) | [new-york-giants](2026/new-york-giants.md) |
| Philadelphia Eagles | 2–1 | -0.11 (T-21/32) | +0.02 (T-22/32) | [philadelphia-eagles](2026/philadelphia-eagles.md) |
| Washington Commanders | 1–2 | -0.02 (15/32) | +0.03 (24/32) | [washington-commanders](2026/washington-commanders.md) |

## Pass 3. AFC West

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Kansas City Chiefs | 3–0 | +0.12 (T-5/32) | -0.14 (T-5/32) | [kansas-city-chiefs](2026/kansas-city-chiefs.md) |
| Denver Broncos | 2–1 | -0.14 (24/32) | -0.02 (T-19/32) | [denver-broncos](2026/denver-broncos.md) |
| Los Angeles Chargers | 0–3 | -0.20 (T-29/32) | -0.03 (T-16/32) | [los-angeles-chargers](2026/los-angeles-chargers.md) |
| Las Vegas Raiders | 3–0 | -0.03 (T-16/32) | -0.17 (3/32) | [las-vegas-raiders](2026/las-vegas-raiders.md) |

## Pass 4. AFC North

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Cincinnati Bengals | 2–1 | +0.03 (9/32) | -0.11 (T-7/32) | [cincinnati-bengals](2026/cincinnati-bengals.md) |
| Baltimore Ravens | 2–1 | +0.14 (3/32) | -0.03 (T-16/32) | [baltimore-ravens](2026/baltimore-ravens.md) |
| Pittsburgh Steelers | 2–1 | -0.22 (31/32) | -0.07 (12/32) | [pittsburgh-steelers](2026/pittsburgh-steelers.md) |
| Cleveland Browns | 2–1 | -0.11 (T-21/32) | -0.03 (T-16/32) | [cleveland-browns](2026/cleveland-browns.md) |

## Pass 5. AFC East

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Buffalo Bills | 3–0 | +0.16 (2/32) | +0.05 (25/32) | [buffalo-bills](2026/buffalo-bills.md) |
| Miami Dolphins | 0–3 | -0.15 (T-25/32) | +0.11 (29/32) | [miami-dolphins](2026/miami-dolphins.md) |
| New York Jets | 1–2 | +0.01 (T-11/32) | -0.06 (T-13/32) | [new-york-jets](2026/new-york-jets.md) |
| New England Patriots | 1–2 | -0.19 (28/32) | -0.10 (T-10/32) | [new-england-patriots](2026/new-england-patriots.md) |

## Pass 6. AFC South

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Indianapolis Colts | 1–2 | -0.08 (T-18/32) | +0.14 (T-31/32) | [indianapolis-colts](2026/indianapolis-colts.md) |
| Houston Texans | 0–3 | -0.09 (20/32) | -0.02 (T-19/32) | [houston-texans](2026/houston-texans.md) |
| Jacksonville Jaguars | 2–1 | +0.12 (T-5/32) | -0.15 (4/32) | [jacksonville-jaguars](2026/jacksonville-jaguars.md) |
| Tennessee Titans | 0–3 | -0.11 (T-21/32) | +0.00 (21/32) | [tennessee-titans](2026/tennessee-titans.md) |

## Pass 7. NFC North

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| Detroit Lions | 2–1 | +0.11 (7/32) | +0.12 (30/32) | [detroit-lions](2026/detroit-lions.md) |
| Green Bay Packers | 1–2 | -0.15 (T-25/32) | +0.02 (T-22/32) | [green-bay-packers](2026/green-bay-packers.md) |
| Chicago Bears | 2–1 | +0.07 (8/32) | -0.10 (T-10/32) | [chicago-bears](2026/chicago-bears.md) |
| Minnesota Vikings | 3–0 | -0.16 (27/32) | -0.21 (T-1/32) | [minnesota-vikings](2026/minnesota-vikings.md) |

## Pass 8. NFC South

| Team | Record | Offensive EPA/play | Defensive EPA/play allowed | Profile |
|---|:---:|:---:|:---:|---|
| New Orleans Saints | 1–2 | +0.00 (T-13/32) | +0.06 (26/32) | [new-orleans-saints](2026/new-orleans-saints.md) |
| Tampa Bay Buccaneers | 0–3 | -0.23 (32/32) | -0.14 (T-5/32) | [tampa-bay-buccaneers](2026/tampa-bay-buccaneers.md) |
| Atlanta Falcons | 1–2 | -0.20 (T-29/32) | -0.11 (T-7/32) | [atlanta-falcons](2026/atlanta-falcons.md) |
| Carolina Panthers | 1–2 | +0.01 (T-11/32) | -0.06 (T-13/32) | [carolina-panthers](2026/carolina-panthers.md) |

## Data gates

- **Missing metrics:** Route shares, flagged routes/YPRR, unresolved personnel categories and provider-specific falsifier/pressure details, opponent-adjusted rates, final actives, weather and market comparison remain UNVERIFIED where applicable. Missing values are not zero.
- **Denominator discipline:** Raw `pass == 1` includes no-play and two-point rows and omits spikes. The saved attempts + sacks + scrambles reconciliation covers 96 team-games; compatible route-provider eligibility is still required.
- **Provider separation:** Sumer cumulative EPA/ranks, Sharp pressure/scheme, nflverse game EPA/PROE/custom tempo, and FTN four-man rush remain separate. The displayed table records are through Week 3. No current roster status is inferred from an old statistical row.
- **Next analysis:** Apply the October 3 availability adjustments, confirm replacement quarterbacks and game-day actives, and retrieve the matchup's weather and executable market before pricing.
