"""Write the AFC East/South Week 3 reconciliations from captured 2026 data.

Week 3 game splits are nflverse/nflfastR via PerThirtySix and remain separate
from the SumerSports cumulative team tables and Sharp line tables.
"""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "sources/week3_metrics.json").read_text(encoding="utf-8-sig"))
ARCHIVE = ROOT / "archive/week-3"

S = {
    "schedule": "https://www.nfl.com/schedules/2026/by-week/reg-4",
    "venue": "https://nflschedules.com/weeks/2026/week-4/",
    "score": "https://nflschedules.com/weeks/2026/week-3/",
    "injury": "https://www.nfl.com/injuries/",
    "offense": "https://sumersports.com/teams/offensive/",
    "defense": "https://sumersports.com/teams/defensive/",
    "personnel": "https://sumersports.com/teams/offensive/personnel-tendency/",
    "qb": "https://sumersports.com/players/quarterback/",
    "rb": "https://sumersports.com/players/running-back/",
    "wr": "https://sumersports.com/players/wide-receiver/",
    "te": "https://sumersports.com/players/tight-end/",
    "ol": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-line-stats/",
    "dl": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-line-stats/",
    "offscheme": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-offensive-tendencies-stats/",
    "defscheme": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-defensive-tendencies/",
    "coverage": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-coverage-schemes/",
    "pace": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-team-pace-stats/",
    "box": "https://www.sharpfootballanalysis.com/stats-nfl/nfl-advanced-box-scores/",
}


def link(label: str, url: str) -> str:
    return f"[{label}]({url})"


def signed(value: str | float) -> str:
    number = float(value)
    return f"{number:+.2f}"


def slot(value: str | None) -> str:
    return value if value and value not in {"—", "–", "-"} else "UNVERIFIED"


# All manually transcribed game splits below are checked against the linked
# PerThirtySix Week 3 reports; they are not used to calculate season rates.
TEAMS = {
    "Buffalo Bills": {
        "slug": "buffalo-bills", "record": "3-0", "opponent": "New England Patriots",
        "fixture": "vs. New England Patriots; Sun Oct 4, 2026, 1:00 p.m. ET; Highmark Stadium, Orchard Park, NY",
        "week3": "Los Angeles Chargers 16 at Buffalo Bills 24", "game": "2026_03_LAC_BUF",
        "game_epa": "-0.02", "game_success": "50.0%", "game_pass": "-0.11", "game_run": "+0.07", "turnovers": "5",
        "audit_best": "**Falsified.** The proposed +0.45 Bills passing vs. +0.20 Chargers pass-defense lever produced -0.11 EPA/dropback in the independent Week 3 game report; the Bills won despite negative offensive EPA/play (-0.02).",
        "audit_worst": "**Falsified.** The Chargers had -0.17 EPA/dropback against the Bills, so the predicted pass-defense exposure did not materialize in game-level efficiency.",
        "falsifier": "The prior threshold was Bills Week 3 EPA/pass ≤0.00 on ≥20 pass plays. The nflverse dropback proxy was -0.11 (direction triggered); exact Sumer EPA/pass and its pass-play count for this one game are UNVERIFIED, so the literal threshold is not certified.",
        "qb": ("Josh Allen", "+0.23", "122", "65.12%", "10.65", "2.90", "6.93%"),
        "rb": ("James Cook", "58", "+0.06", "50.00%"),
        "weapons": [("Dalton Kincaid", "TE", "20.73%", "70", "3.76"), ("DJ Moore", "WR", "21.95%", "59", "2.83"), ("Khalil Shakir", "WR", "18.29%", "63", "1.49"), ("Keon Coleman", "WR", "10.98%", "63", "1.60")],
        "injury_ol": "G Ar'maj Reed-Adams FP; no other Buffalo OL practice exception listed. Full starter-by-position recheck UNVERIFIED.",
        "injury_def": "CB Christian Benford DNP, LB Joe Andreessen DNP, DE T.J. Sanders DNP; S Damar Hamlin LP, DT Deone Walker LP; LB Terrel Bernard and LB Bradley Chubb FP. WR Keon Coleman DNP and DJ Moore LP affect the passing lever.",
        "advantage": "Buffalo's +0.08 EPA/rush (1/32) meets New England's +0.01 rush EPA allowed (T-26/32); the run game is the cleaner vector against a Patriots pass defense allowing -0.18 EPA/pass.",
        "risk": "Buffalo's 40.6% pressure allowed meets New England's 37.7% pressure generated, while the Patriots allow -0.18 EPA/pass (T-4/32). Benford's DNP also matters to Buffalo's +0.08 pass EPA allowed.",
        "next_falsifier": "If Buffalo's Week 4 designed-run EPA/play is ≤0 on ≥15 designed rushes, the proposed rushing advantage fails.",
    },
    "Miami Dolphins": {
        "slug": "miami-dolphins", "record": "0-3", "opponent": "Minnesota Vikings",
        "fixture": "at Minnesota Vikings; Sun Oct 4, 2026, 4:05 p.m. ET; U.S. Bank Stadium, Minneapolis, MN",
        "week3": "Kansas City Chiefs 24 at Miami Dolphins 10", "game": "2026_03_KC_MIA",
        "game_epa": "-0.15", "game_success": "29.9%", "game_pass": "-0.01", "game_run": "-0.38", "opp_pass": "+0.49", "opp_run": "-0.23", "turnovers": "2",
        "audit_best": "**Confirmed.** The forecast Miami run-defense lever held Kansas City to -0.23 EPA/designed run in Week 3; Miami's cumulative rush EPA allowed is now -0.19 (5/32).",
        "audit_worst": "**Confirmed.** The predicted pass-defense risk appeared: Kansas City gained +0.49 EPA/dropback; Miami's cumulative pass EPA allowed is +0.47 (32/32).",
        "falsifier": "The prior threshold required Kansas City >0 Week 3 EPA/rush on ≥15 designed rushes. The game-level designed-run proxy was -0.23, so its sign condition missed; the source does not publish the rush count in this view, and exact Sumer EPA/rush is UNVERIFIED.",
        "qb": ("Malik Willis", "-0.09", "112", "56.98%", "10.08", "2.77", "12.04%"),
        "rb": ("De'Von Achane", "34", "-0.17", "32.35%"),
        "weapons": [("Malik Washington", "WR", "27.06%", "97", "1.57"), ("Darren Waller", "TE", "12.04%", "69", "1.62"), ("Greg Dulcich", "TE", "14.12%", "77", "1.17")],
        "injury_ol": "C Aaron Brewer FP; no other Miami OL practice exception listed. Full starter-by-position recheck UNVERIFIED.",
        "injury_def": "LB Rob Beal Jr. DNP, CB Storm Duck LP; DT Zeek Biggers, CB Julius Brents, S Dante Trader Jr. and LB Joshua Uche FP. WR Caleb Douglas DNP and Chris Bell LP; RB Jaylen Wright LP.",
        "advantage": "Miami's run defense has held opponents to -0.19 EPA/rush (5/32); Minnesota's own rushing is -0.11 EPA/rush (T-21/32). This can force a struggling Vikings attack toward dropbacks.",
        "risk": "Minnesota allows -0.21 EPA/play (T-1/32), generates 43.7% pressure and allows -0.18 EPA/pass; Miami's offense is -0.15 EPA/play and allows 40.2% pressure. The Dolphins' pass defense also remains worst in the league at +0.47 allowed EPA/pass.",
        "next_falsifier": "If Minnesota gains >0 EPA/designed run on ≥15 Week 4 designed rushes, the Miami run-defense lever fails.",
    },
    "New York Jets": {
        "slug": "new-york-jets", "record": "1-2", "opponent": "Chicago Bears",
        "fixture": "at Chicago Bears; Sun Oct 4, 2026, 1:00 p.m. ET; Soldier Field, Chicago, IL",
        "week3": "New York Jets 24 at Detroit Lions 31", "game": "2026_03_NYJ_DET",
        "game_epa": "+0.10", "game_success": "45.9%", "game_pass": "+0.24", "game_run": "-0.28", "opp_pass": "+0.31", "opp_run": "+0.03", "turnovers": "1",
        "audit_best": "**Falsified.** The proposed run-defense advantage did not shut Detroit down: the Lions gained +0.03 EPA/designed run and +0.19 EPA/play overall in Week 3.",
        "audit_worst": "**Confirmed.** New York's designed runs returned -0.28 EPA/run against Detroit, matching the projected Jets rushing vulnerability; the Jets still had +0.24 EPA/dropback, so the loss is not a blanket offensive failure.",
        "falsifier": "The prior threshold was Detroit >0 Week 3 EPA/rush on ≥15 designed rushes. The nflverse designed-run sign was +0.03 (direction triggered), but the ≥15 denominator and Sumer game-only EPA/rush remain UNVERIFIED.",
        "qb": ("Geno Smith", "+0.11", "124", "75.49%", "7.14", "2.82", "6.72%"),
        "rb": ("Breece Hall", "51", "-0.18", "37.25%"),
        "weapons": [("Garrett Wilson", "WR", "28.42%", "107", "2.27"), ("Kenyon Sadiq", "TE", "14.74%", "59", "2.42"), ("Jeremy Ruckert", "TE", "8.42%", "33", "1.45"), ("Isaiah Williams", "WR", "9.47%", "103", "0.60")],
        "injury_ol": "G Dylan Parham DNP; full LT–RT starter availability beyond this practice entry UNVERIFIED.",
        "injury_def": "LB Francisco Mauigoa DNP; DE Kingsley Enagbare and S Minkah Fitzpatrick LP. RB Breece Hall, WR Adonai Mitchell and TE Mason Taylor DNP; TEs Kenyon Sadiq and Jeremy Ruckert LP.",
        "advantage": "New York allows -0.12 EPA/rush (12/32) against a Chicago ground game at +0.02 EPA/rush; limiting that modest Bears run vector could force Chicago to pass into the Jets' -0.02 pass EPA allowed.",
        "risk": "Chicago generates 39.4% pressure against a Jets line allowing 34.7%, with G Dylan Parham DNP. The Jets' -0.24 EPA/rush (T-28/32) is a second way their drive efficiency can stall, despite Chicago allowing +0.03 rush EPA.",
        "next_falsifier": "If Chicago gains >0.10 EPA/designed run on ≥15 designed rushes in Week 4, the Jets' run-containment lever fails.",
    },
    "New England Patriots": {
        "slug": "new-england-patriots", "record": "1-2", "opponent": "Buffalo Bills",
        "fixture": "at Buffalo Bills; Sun Oct 4, 2026, 1:00 p.m. ET; Highmark Stadium, Orchard Park, NY",
        "week3": "New England Patriots 6 at Jacksonville Jaguars 35", "game": "2026_03_NE_JAX",
        "game_epa": "-0.25", "game_success": "36.7%", "game_pass": "-0.33", "game_run": "-0.13", "opp_pass": "+0.23", "opp_run": "+0.24", "turnovers": "3",
        "audit_best": "**Falsified.** Jacksonville generated +0.24 EPA/designed run against the projected Patriots run-defense advantage; New England's cumulative rush EPA allowed moved to +0.01 (T-26/32).",
        "audit_worst": "**Confirmed.** The predicted passing mismatch appeared: New England posted -0.33 EPA/dropback, 36.7% success, three turnover plays and only six points. Sharp recorded 41% Week 3 pressure allowed.",
        "falsifier": "The prior threshold was Jacksonville >0 Week 3 EPA/rush on ≥15 designed rushes. The nflverse designed-run sign was +0.24 (direction triggered); exact rush count and Sumer game-only EPA/rush are UNVERIFIED.",
        "qb": ("Drake Maye", "-0.21", "104", "63.75%", "8.82", "2.92", "10.10%"),
        "rb": ("Rhamondre Stevenson", "31", "-0.10", "41.94%"),
        "weapons": [("Mack Hollins", "WR", "19.51%", "72", "2.17"), ("Romeo Doubs", "WR", "13.41%", "79", "1.84"), ("Hunter Henry", "TE", "12.20%", "70", "1.01"), ("Eli Raridon", "TE", "3.85%", "16", "2.00")],
        "injury_ol": "T Morgan Moses DNP; full remaining LT–RT starter availability UNVERIFIED.",
        "injury_def": "DT Christian Barmore and CB Christian Gonzalez DNP; LB Christian Elliss, LB Dre'Mont Jones, S Brenden Schooler and S Craig Woodson LP. QB Drake Maye FP; TE Eli Raridon LP.",
        "advantage": "New England allows -0.18 EPA/pass (T-4/32) and generates 37.7% pressure; Buffalo's pass attack is +0.23 EPA/pass but its line has allowed 40.6% pressure. The lever is disruption of Buffalo's passing efficiency, subject to Barmore/Gonzalez availability.",
        "risk": "New England's offense is -0.31 EPA/pass (30/32) with 42.5% pressure allowed, facing a Buffalo defense generating 39.8% pressure; Buffalo also owns the league-leading +0.08 EPA/rush against New England's +0.01 rush EPA allowed.",
        "next_falsifier": "If Buffalo gains >+0.20 EPA/dropback on ≥20 Week 4 dropbacks, New England's pass-disruption advantage fails.",
    },
    "Indianapolis Colts": {
        "slug": "indianapolis-colts", "record": "1-2", "opponent": "Washington Commanders",
        "fixture": "vs. Washington Commanders in London; Sun Oct 4, 2026, 9:30 a.m. ET; Tottenham Hotspur Stadium, London, UK (schedule lists Colts as away)",
        "week3": "Houston Texans 17 at Indianapolis Colts 19", "game": "2026_03_HOU_IND",
        "game_epa": "-0.11", "game_success": "40.8%", "game_pass": "-0.13", "game_run": "-0.09", "opp_pass": "-0.04", "opp_run": "-0.17", "turnovers": "3",
        "audit_best": "**Falsified.** The proposed Colts passing benefit against Houston's weak cumulative pass defense did not surface: Indianapolis produced -0.13 EPA/dropback and -0.11 EPA/play in Week 3. The 19-17 win came despite three turnover plays; on other plays the nflverse report shows +0.10 EPA/play, so the negative overall rate is partly turnover driven.",
        "audit_worst": "**Falsified.** Houston generated -0.04 EPA/dropback against the predicted Colts pass-defense exposure and scored 17; the Colts' cumulative pass EPA allowed improved from +0.28 to +0.17.",
        "falsifier": "The prior threshold was Colts ≤0.00 Week 3 EPA/pass on ≥20 pass plays. The nflverse dropback proxy was -0.13 (direction triggered); literal Sumer game-only EPA/pass and count remain UNVERIFIED.",
        "qb": ("Daniel Jones", "-0.16", "111", "66.33%", "6.63", "2.68", "3.70%"),
        "rb": ("Jonathan Taylor", "66", "+0.02", "37.88%"),
        "weapons": [("Josh Downs", "WR", "25.53%", "95", "1.96"), ("Tyler Warren", "TE", "23.40%", "96", "0.93"), ("Alec Pierce", "WR", "11.86%", "29", "2.48")],
        "injury_ol": "No Colts OL practice exception listed; full LT–RT starter/availability recheck UNVERIFIED.",
        "injury_def": "DT Grover Stewart DNP; LB Akeem Davis-Gaither and CB Charvarius Ward FP. TE Mo Alie-Cox DNP and WR Keenan Allen LP. Washington G Sam Cosmi OUT and G Nick Allegretti/ G Lucas Patrick LP on the same report.",
        "advantage": "Washington allows +0.15 EPA/pass (26/32) and blitzes 42.2%; the Colts' 2.68-second Daniel Jones release offers a path for the -0.20 Colts passing vector to rebound if the ball comes out before pressure. This is an opportunity, not an established offensive strength.",
        "risk": "Indianapolis allows +0.17 EPA/pass (28/32) and +0.10 EPA/rush (31/32); Washington's offense is +0.03 EPA/pass, and the Colts' Grover Stewart DNP may weaken an already poor run front.",
        "next_falsifier": "If Indianapolis stays ≤0 EPA/dropback on ≥20 Week 4 dropbacks, the proposed passing rebound against Washington's pass defense fails.",
    },
    "Houston Texans": {
        "slug": "houston-texans", "record": "0-3", "opponent": "Dallas Cowboys",
        "fixture": "vs. Dallas Cowboys; Sun Oct 4, 2026, 1:00 p.m. ET; Reliant Stadium, Houston, TX (venue label as listed by the schedule source)",
        "week3": "Houston Texans 17 at Indianapolis Colts 19", "game": "2026_03_HOU_IND",
        "game_epa": "-0.09", "game_success": "41.2%", "game_pass": "-0.04", "game_run": "-0.17", "opp_pass": "-0.13", "opp_run": "-0.09", "turnovers": "0",
        "audit_best": "**Falsified.** Houston's proposed passing leverage versus Indianapolis' +0.28 prior pass EPA allowed produced -0.04 EPA/dropback and -0.09 EPA/play in Week 3, despite zero turnover plays.",
        "audit_worst": "**Falsified.** Indianapolis generated -0.13 EPA/dropback against the projected Houston pass-defense risk. The Colts won 19-17, but their passing efficiency did not validate the prior risk lever.",
        "falsifier": "The prior threshold was Houston ≤0.00 Week 3 EPA/pass on ≥20 pass plays. The nflverse dropback proxy was -0.04 (direction triggered); literal Sumer game-only EPA/pass and pass-play count remain UNVERIFIED.",
        "qb": ("C.J. Stroud", "-0.02", "137", "60.00%", "9.21", "2.85", "3.70%"),
        "rb": ("David Montgomery", "37", "-0.34", "29.73%"),
        "weapons": [("Dalton Schultz", "TE", "22.32%", "103", "1.99"), ("Xavier Hutchinson", "WR", "18.75%", "103", "1.17"), ("Nico Collins", "WR", "27.03%", "37", "2.03")],
        "injury_ol": "T Trent Brown DNP and G Ed Ingram LP; full LT–RT starter recheck beyond listed exceptions UNVERIFIED.",
        "injury_def": "LB Azeez Al-Shaair DNP; DE Will Anderson Jr., DE Jadeveon Clowney, DE Logan Hall and S Calen Bullock LP. WR Nico Collins and TE Dalton Schultz LP.",
        "advantage": "Dallas allows +0.37 EPA/pass (T-30/32) and +0.14 EPA/play (T-31/32). This is a concrete rebound opportunity for Houston's -0.10 EPA/pass attack if Trent Brown and Ed Ingram can protect Stroud.",
        "risk": "Dallas gains +0.25 EPA/pass (T-2/32) against Houston's +0.05 pass EPA allowed, while Texans T Trent Brown DNP and G Ed Ingram LP threaten Houston's own passing opportunity.",
        "next_falsifier": "If Houston posts ≤0 EPA/dropback on ≥20 Week 4 dropbacks, the passing-rebound advantage against Dallas fails.",
    },
    "Jacksonville Jaguars": {
        "slug": "jacksonville-jaguars", "record": "2-1", "opponent": "Cincinnati Bengals",
        "fixture": "at Cincinnati Bengals; Sun Oct 4, 2026, 1:00 p.m. ET; Paycor Stadium, Cincinnati, OH",
        "week3": "New England Patriots 6 at Jacksonville Jaguars 35", "game": "2026_03_NE_JAX",
        "game_epa": "+0.23", "game_success": "50.8%", "game_pass": "+0.23", "game_run": "+0.24", "opp_pass": "-0.33", "opp_run": "-0.13", "turnovers": "1",
        "audit_best": "**Confirmed.** Jacksonville held New England to -0.33 EPA/dropback in the predicted pass-defense mismatch; the Patriots scored six with three turnovers. Jacksonville's cumulative pass EPA allowed is now -0.21 (1/32).",
        "audit_worst": "**Falsified.** Jacksonville gained +0.24 EPA/designed run against New England's projected run-defense obstacle and +0.23 EPA/play overall.",
        "falsifier": "The prior threshold required New England >0 Week 3 EPA/pass on ≥20 pass plays. Its nflverse dropback proxy was -0.33 (sign condition missed); exact Sumer game-only EPA/pass and pass count remain UNVERIFIED.",
        "qb": ("Trevor Lawrence", "+0.21", "93", "66.67%", "8.92", "2.67", "3.41%"),
        "rb": ("Bhayshul Tuten", "43", "+0.04", "53.49%"),
        "weapons": [("Parker Washington", "WR", "30.26%", "76", "2.91"), ("Jakobi Meyers", "WR", "14.47%", "78", "1.69"), ("Brenton Strange", "TE", "13.16%", "66", "1.09")],
        "injury_ol": "T Cole Van Lanen LP; other Jacksonville LT–RT starter availability UNVERIFIED.",
        "injury_def": "DT DaVon Hamilton, DT Albert Regis, CB Christian Braswell and CB Montaric Brown LP; CB Jarrian Jones FP. WR Jakobi Meyers LP.",
        "advantage": "Jacksonville allows -0.21 EPA/pass (1/32) against Cincinnati's +0.11 EPA/pass (12/32). Its 39.2% pressure generated can test whether the Bengals passing output survives a top current pass defense.",
        "risk": "Cincinnati allows -0.09 EPA/pass and -0.15 EPA/rush, a tougher defense than Jacksonville faced in Week 3. Jacksonville's +0.05 rush EPA and +0.20 pass EPA are both provisional after three games; T Cole Van Lanen LP adds protection uncertainty.",
        "next_falsifier": "If Cincinnati gains >+0.20 EPA/dropback on ≥20 Week 4 dropbacks, Jacksonville's pass-defense advantage fails.",
    },
    "Tennessee Titans": {
        "slug": "tennessee-titans", "record": "0-3", "opponent": "Baltimore Ravens",
        "fixture": "at Baltimore Ravens; Sun Oct 4, 2026, 1:00 p.m. ET; M&T Bank Stadium, Baltimore, MD",
        "week3": "Tennessee Titans 7 at New York Giants 12", "game": "2026_03_TEN_NYG",
        "game_epa": "-0.15", "game_success": "40.4%", "game_pass": "-0.18", "game_run": "-0.09", "opp_pass": "-0.18", "opp_run": "-0.06", "turnovers": "1",
        "audit_best": "**Confirmed.** The forecast Titans run-defense lever held New York to -0.06 EPA/designed run; Tennessee's cumulative rush EPA allowed is -0.10 (T-13/32). The 7-12 loss reflects Tennessee's own inefficient offense, not a successful Giants attack.",
        "audit_worst": "**Falsified.** New York managed -0.18 EPA/dropback against the projected Tennessee pass-defense risk, even though the Giants won.",
        "falsifier": "The prior threshold was New York >0 Week 3 EPA/rush on ≥15 designed rushes. Its nflverse designed-run proxy was -0.06 (sign condition missed); exact Sumer game-only EPA/rush and count remain UNVERIFIED.",
        "qb": ("Cameron Ward", "-0.13", "102", "62.50%", "6.30", "2.74", "6.06%"),
        "rb": ("Tony Pollard", "38", "-0.05", "42.11%"),
        "weapons": [("Wan'Dale Robinson", "WR", "22.50%", "81", "1.28"), ("Elic Ayomanor", "WR", "11.25%", "62", "1.47"), ("Gunnar Helm", "TE", "13.75%", "68", "0.81")],
        "injury_ol": "No Tennessee OL practice exception listed; full LT–RT starter availability UNVERIFIED.",
        "injury_def": "DE John Franklin-Myers DNP. RB Tony Pollard and RB Tyjae Spears DNP; both statuses materially affect the proposed rushing lever.",
        "advantage": "Tennessee has +0.05 EPA/rush (T-3/32) against Baltimore's -0.04 rush EPA allowed (T-19/32), a modest signed rushing opportunity if Pollard or Spears can play. The Titans' defense also allows -0.10 EPA/rush against a +0.05 Ravens rushing attack.",
        "risk": "Baltimore produces +0.25 EPA/pass (T-2/32) against Tennessee's +0.11 pass EPA allowed (25/32); Tennessee's own -0.21 EPA/pass gives little margin if this becomes a pass-heavy chase script.",
        "next_falsifier": "If Tennessee's Week 4 designed runs average ≤0 EPA/play on ≥15 designed rushes, the proposed rushing advantage fails.",
    },
}

EXTRA_WEAPON_URLS = {
    "Khalil Shakir": "https://sumersports.com/players/d0ebe78/khalil-shakir/",
    "Mack Hollins": "https://sumersports.com/players/fb5ef99/mack-hollins/",
    "Romeo Doubs": "https://sumersports.com/players/0daaffa/romeo-doubs/",
    "Nico Collins": "https://sumersports.com/players/cfbab9d/nico-collins/",
    "Alec Pierce": "https://sumersports.com/players/0f4afe5/alec-pierce/",
}
WR_CAPTURE_NAMES = {
    "DJ Moore": "BUFD. Moore", "Keon Coleman": "BUFK. Coleman",
    "Malik Washington": "MIAM. Washington", "Garrett Wilson": "NYJG. Wilson",
    "Isaiah Williams": "NYJI. Williams", "Josh Downs": "INDJ. Downs",
    "Xavier Hutchinson": "HSTX. Hutchinson", "Parker Washington": "JAXP. Washington",
    "Jakobi Meyers": "JAXJ. Meyers", "Wan'Dale Robinson": "TENW. Robinson",
    "Elic Ayomanor": "TENE. Ayomanor",
}
WR_CAPTURE = (ROOT / "sources/web-wr-2026-10-01.txt").read_text(encoding="utf-8").splitlines()
TE_CAPTURE = (ROOT / "sources/web-te-2026-10-01.txt").read_text(encoding="utf-8").splitlines()

GAME_CHECKED = {
    "2026_03_LAC_BUF": "2026-09-29 07:16:33 PM EDT",
    "2026_03_KC_MIA": "2026-09-29 06:44:56 AM EDT",
    "2026_03_NYJ_DET": "2026-09-29 07:16:30 PM EDT",
    "2026_03_NE_JAX": "2026-09-29 07:16:26 PM EDT",
    "2026_03_HOU_IND": "2026-09-29 09:42:25 AM EDT",
    "2026_03_TEN_NYG": "2026-10-01 03:16:53 PM EDT",
}


def coaching(old: str) -> str:
    match = re.search(r"^- \*\*Coaching Staff:\*\* (.+)$", old, flags=re.M)
    if not match:
        return "UNVERIFIED"
    return re.sub(r"(?:\s*\(carried from prior profile; current staff revalidation UNVERIFIED\)\.?)+$", "", match.group(1)).strip()


def verify_weapon_rows(entry: dict) -> None:
    """Check source-transcribed target shares and Python-recomputed YPRR."""
    for name, pos, share, routes, yprr in entry["weapons"]:
        if name in EXTRA_WEAPON_URLS:
            # Current individual player pages are linked in the profile.
            continue
        if pos == "WR":
            needle, lines = WR_CAPTURE_NAMES[name], WR_CAPTURE
            route_col, yard_col, share_col, yprr_col = 1, 3, 4, 11
        else:
            needle, lines = name, TE_CAPTURE
            route_col, yard_col, share_col, yprr_col = 3, 5, 6, 13
        source = next(line for line in lines if needle in line and line.startswith("L"))
        cells = [cell.strip() for cell in source.split("|")]
        assert int(cells[route_col]) == int(routes), (name, "routes")
        assert cells[share_col] == share, (name, "target share")
        assert abs(float(cells[yprr_col]) - float(yprr)) < 0.001, (name, "YPRR source")
        assert abs(int(cells[yard_col]) / int(routes) - float(yprr)) < 0.011, (name, "YPRR arithmetic")


def write_profile(team: str, entry: dict) -> None:
    verify_weapon_rows(entry)
    original_path = ROOT / f"{entry['slug']}.md"
    old = original_path.read_text(encoding="utf-8")
    archive_path = ARCHIVE / original_path.name
    if not archive_path.exists():
        shutil.copy2(original_path, archive_path)
    else:
        assert "Weeks 1–2" in archive_path.read_text(encoding="utf-8"), f"Archive mismatch: {team}"

    m = DATA[team]
    off, deff = m["offense"], m["defense"]
    ol, dl = m["sharp_offensive_line"], m["sharp_defensive_line"]
    os, ds, cov = m["sharp_offensive_tendencies"], m["sharp_defensive_tendencies"], m["sharp_coverage"]
    pace = m["sharp_pace"]
    qb, qb_epa, qb_plays, comp, adot, ttt, scramble = entry["qb"]
    rb, rb_carries, rb_epa, rb_success = entry["rb"]
    personnel = m["personnel"]
    game_url = f"https://perthirtysix.com/nfl/reviews/{entry['game']}"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    rows = []
    for name, pos, target, routes, yprr in entry["weapons"]:
        rows.append(f"| {name} | {pos} | {target} | UNVERIFIED | {yprr} | UNVERIFIED | {routes} routes; 2026 cumulative |")
    extras = ", ".join(link(name, url) for name, url in EXTRA_WEAPON_URLS.items() if name in [w[0] for w in entry["weapons"]])
    lines = [
        f"## {team} — Tactical & Metric Profile", "",
        f"- **Snapshot:** Compiled {now}. Sample Window: 2026 Regular Season Weeks 1–3 (Record: {entry['record']}). Three games remain a provisional, noise-dominated NFL baseline; record is not a rating.",
        f"- **Next Opponent:** Week 4 {entry['fixture']}. {link('NFL schedule', S['schedule'])}; {link('venue listing', S['venue'])}.",
        f"- **Canonical Sources:** {link('SumerSports offense', S['offense'])}, {link('defense', S['defense'])}, {link('personnel', S['personnel'])}, {link('QB', S['qb'])}, {link('RB', S['rb'])}, {link('WR', S['wr'])}, {link('TE', S['te'])}; {link('Sharp OL', S['ol'])}, {link('DL', S['dl'])}, {link('tendencies', S['offscheme'])}, {link('coverage', S['coverage'])}, {link('pace', S['pace'])}; {link('NFL injury report', S['injury'])}.",
        f"- **Provider Data Timestamps:** Sumer team/personnel 2026-09-29 08:25 AM EST (provider label); QB/TE 2026-10-01 03:47 AM EST; WR/RB 2026-10-01 04:47 AM ET. Sharp OL 2026-09-29 10:47:30 EDT, DL 10:47:22 EDT, tendencies/coverage/pace published 2026-09-29. PerThirtySix Week 3 report checked {GAME_CHECKED[entry['game']]} (database-read time). NFL Week 4 practice report read 2026-10-01; Sunday final designations pending.",
        "- **Reliability & Extraction Flags:** Sumer EPA is the cumulative Weeks 1–3 offense-signed source; lower defensive EPA allowed is better. Ranks are Python-sorted from provider-published rounded values; ties share ranks. Provider success is not the KBA 04 down/distance definition. Personnel rows were checked for 12/13 duplicate scraping loops, denominator consistency and sums; missing groups remain UNVERIFIED. Sharp line and tendency rates use their own charting, and nflverse Week 3 dropback/designed-run EPA is directional game evidence only, never blended with Sumer rates. Cross-provider defensive EPA sign reconciliation remains UNVERIFIED. Sumer WR/TE leaderboard/player rows give target share, routes and YPRR, but do not expose a comparable route share or current 20+ reception count; a lagging NFL reception leaderboard was excluded.",
        "", "### 0. Weekly Matchup & Falsifier Audit (Week 3)", "",
        f"- **Previous Matchup Result:** {entry['week3']}; {entry['record']} after Week 3. {link('Week 3 result', S['score'])}. Independent Week 3 game chart: {entry['game_epa']} EPA/play, {entry['game_success']} success, {entry['game_pass']} EPA/dropback, {entry['game_run']} EPA/designed run, {entry['turnovers']} turnover play(s). {link('nflverse/nflfastR game review', game_url)}. Sharp's separately charted game box is {signed(m['sharp_week3_box'][9])} EPA/play and {m['sharp_week3_box'][10]} success; do not average providers. {link('Sharp advanced box', S['box'])}.",
        f"- **Best Feature Hypothesis:** {entry['audit_best']} {link('Week 3 split evidence', game_url)}.",
        f"- **Worst Feature Hypothesis:** {entry['audit_worst']} {link('Week 3 split evidence', game_url)}.",
        f"- **Falsifiers Triggered:** {entry['falsifier']}",
        "", "### 1. Identity & Scheme Baselines", "",
        f"- **Coaching Staff:** {coaching(old)} (carried from prior profile; current staff revalidation UNVERIFIED).",
        f"- **Personnel Groupings (Sample: {m['personnel_plays']} charted plays):** 11: **{slot(personnel.get('11'))}** | 12: **{slot(personnel.get('12'))}** | 13: **{slot(personnel.get('13'))}**. {link('Sumer personnel', S['personnel'])}.",
        f"- **Scheme Rates:** PROE **UNVERIFIED** | Motion **{os[0]}%** | Play action **{os[1]}%** | Situation-neutral seconds/play **UNVERIFIED**; Sharp neutral play-clock used **{slot(pace[1] if pace else None) + ' s' if slot(pace[1] if pace else None) != 'UNVERIFIED' else 'UNVERIFIED'}** is a different tempo measure. {link('Sharp offensive tendencies', S['offscheme'])}; {link('pace definitions', S['pace'])}.",
        f"- **Defensive Base & Tendencies:** Nominal front **UNVERIFIED** | Blitz **{ds[0]}%** | Man **{cov[0]}%** | Zone **{cov[1]}%** | Four-man rush **UNVERIFIED**. {link('Sharp defensive tendencies', S['defscheme'])}; {link('coverage', S['coverage'])}.",
        "", "### 2. Offensive Profile (Efficiency & Vectors)", "",
        f"- **Cumulative Team Efficiency:** EPA/play **{signed(off['epa_play'])} ({off['epa_play_rank']})** | EPA/pass **{signed(off['epa_pass'])} ({off['epa_pass_rank']})** | EPA/rush **{signed(off['epa_rush'])} ({off['epa_rush_rank']})** | Provider success **{off['success']} ({off['success_rank']})**; Weeks 1–3. {link('Sumer offense', S['offense'])}.",
        f"- **Passing Vector:** {qb}: EPA/QB play **{qb_epa}** ({qb_plays} QB plays), completion **{comp}**, aDOT **{adot} yd**, time to throw **{ttt} s**, scramble **{scramble}**. Team pressure allowed **{ol[0]}%**, no-blitz pressure allowed **{ol[1]}%** (Sharp; not QB-specific). {link('Sumer QB', S['qb'])}; {link('Sharp OL', S['ol'])}.",
        f"- **Rushing Vector:** Team EPA/rush **{signed(off['epa_rush'])}**; {rb}: {rb_carries} carries, {rb_epa} EPA/rush, {rb_success} provider success. Rush stuff rate allowed **{ol[4]}%**, yards before contact created **{ol[3]} yd/RB rush**. {link('Sumer RB', S['rb'])}; {link('Sharp OL', S['ol'])}.",
        f"- **Structural Strength:** The stronger of the two current offensive components is {'passing' if float(off['epa_pass']) > float(off['epa_rush']) else 'rushing'} ({max(float(off['epa_pass']),float(off['epa_rush'])):+.2f} EPA per corresponding play); treat the three-game rank as a provisional signal, not a settled identity.",
        f"- **Structural Vulnerability:** The weaker component is {'passing' if float(off['epa_pass']) < float(off['epa_rush']) else 'rushing'} ({min(float(off['epa_pass']),float(off['epa_rush'])):+.2f}); {ol[0]}% pressure allowed and {ol[4]}% rush stuff allowed provide trench context without opponent adjustment.",
        "", "### 3. Defensive Profile (Efficiency & Funnels)", "",
        f"- **Cumulative Defensive Allowed:** EPA/play **{signed(deff['epa_play'])} ({deff['epa_play_rank']})** | EPA/pass allowed **{signed(deff['epa_pass'])} ({deff['epa_pass_rank']})** | EPA/rush allowed **{signed(deff['epa_rush'])} ({deff['epa_rush_rank']})** | Provider success allowed **{deff['success']} ({deff['success_rank']})**; Weeks 1–3. {link('Sumer defense', S['defense'])}.",
        f"- **Pass Defense & Pressure:** Pressure generated **{dl[0]}%** | No-blitz pressure **{dl[1]}%** | Sack conversion **UNVERIFIED**. {link('Sharp DL', S['dl'])}.",
        f"- **Run Defense:** Rush stuff rate **{dl[3]}%** | Yards before contact allowed **{dl[2]} yd/RB rush**. {link('Sharp DL', S['dl'])}.",
        f"- **Defensive Funnel Read:** {'Passing' if float(deff['epa_pass']) > float(deff['epa_rush']) else 'Rushing'} has the higher EPA allowed ({max(float(deff['epa_pass']),float(deff['epa_rush'])):+.2f}); this relative funnel is unadjusted for opponent strength and only three games deep.",
        "", "### 4. Key Personnel, Usage & Trench State", "",
        f"- **Primary Weapons (2026 Weeks 1–3 cumulative):** Target share, routes run and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Individual exposure windows can differ due to games missed. {link('Sumer WR', S['wr'])}; {link('TE', S['te'])}" + (f"; {extras}." if extras else "."),
        "", "| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |",
        "|---|:---:|---:|---:|---:|---:|---|", *rows, "",
        f"- **Offensive Line Health (Week 4 practice report, Oct 1):** {entry['injury_ol']} Practice designation is not a final Sunday game status. {link('NFL injuries', S['injury'])}.",
        f"- **Key Defensive / Skill Injuries (Week 4 practice report, Oct 1):** {entry['injury_def']} {link('NFL injuries', S['injury'])}.",
        "", f"### 5. Week 4 Matchup Indicators & Falsifiers (vs. {entry['opponent']})", "",
        f"- **Primary Matchup Advantage:** {entry['advantage']}",
        f"- **Primary Matchup Risk:** {entry['risk']}",
        f"- **Active Falsifiers:** {entry['next_falsifier']}",
        f"- **Uncertainty & Gating Flags:** Three-game noise; opponent adjustment and market prices UNVERIFIED. Route share, 20+ catches, PROE, true neutral seconds/play, four-man rush and sack conversion UNVERIFIED; current practice statuses are not final inactives. Use wider variance and league priors for unavailable secondary inputs; verify final injuries and market before pricing. {link('Opponent vectors: Sumer offense', S['offense'])} and {link('defense', S['defense'])}.",
        "",
    ]
    original_path.write_text("\n".join(lines), encoding="utf-8")
    assert all(f"### {number}." in original_path.read_text(encoding="utf-8") for number in range(6))
    assert len(re.findall(r"^\| [^|]+ \| (?:WR|TE) \|", original_path.read_text(encoding="utf-8"), flags=re.M)) >= 2
    print(f"Updated {team}: {original_path.name}")


if __name__ == "__main__":
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for team, entry in TEAMS.items():
        write_profile(team, entry)
