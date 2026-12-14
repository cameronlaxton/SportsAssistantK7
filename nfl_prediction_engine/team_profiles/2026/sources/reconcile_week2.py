from __future__ import annotations

import re
import shutil
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(__file__).resolve().parent


def lines(name: str) -> list[str]:
    return (SOURCE / f"web-{name}-2026-09-23.txt").read_text(encoding="utf-8").splitlines()


def clean(value: str) -> str:
    return re.sub(r"cite\d+†([^]+)", r"\1", value).strip()


def rows(name: str) -> list[dict]:
    result = []
    for line in lines(name):
        if not re.search(r"^L\d+: .*\| 2026  \|", line):
            continue
        content = line.split(": ", 1)[1]
        cells = [clean(x) for x in content.split("|")]
        match = re.search(r"†(\d+)\. ([^]+)", content.split("|", 1)[0])
        if match:
            name_value = match.group(2)
        else:
            team_text = content.split("|", 1)[0].split("", 1)[-1]
            name_value = re.sub(r"^\d+\.\s*", "", team_text.strip()).strip()
        logo = re.search(r"cite(\d+)†Image: logo", content)
        result.append({"name": name_value, "logo": logo.group(1) if logo else None, "cells": cells})
    return result


def rb_rows() -> list[dict]:
    result = []
    codes = sorted(set(CODE.values()), key=len, reverse=True)
    for line in lines("rb"):
        match = re.match(r"^L\d+: \d+cite\d+†([^]+) \|", line)
        if not match:
            continue
        label = match.group(1)
        code = next((x for x in codes if label.startswith(x)), None)
        if code is None:
            continue
        cells = [clean(x) for x in line.split(": ", 1)[1].split("|")]
        result.append({"team": code, "name": label[len(code):], "cells": cells})
    return result


TEAMS = {
    "Arizona Cardinals": "arizona-cardinals", "Atlanta Falcons": "atlanta-falcons",
    "Baltimore Ravens": "baltimore-ravens", "Buffalo Bills": "buffalo-bills",
    "Carolina Panthers": "carolina-panthers", "Chicago Bears": "chicago-bears",
    "Cincinnati Bengals": "cincinnati-bengals", "Cleveland Browns": "cleveland-browns",
    "Dallas Cowboys": "dallas-cowboys", "Denver Broncos": "denver-broncos",
    "Detroit Lions": "detroit-lions", "Green Bay Packers": "green-bay-packers",
    "Houston Texans": "houston-texans", "Indianapolis Colts": "indianapolis-colts",
    "Jacksonville Jaguars": "jacksonville-jaguars", "Kansas City Chiefs": "kansas-city-chiefs",
    "Las Vegas Raiders": "las-vegas-raiders", "Los Angeles Chargers": "los-angeles-chargers",
    "Los Angeles Rams": "los-angeles-rams", "Miami Dolphins": "miami-dolphins",
    "Minnesota Vikings": "minnesota-vikings", "New England Patriots": "new-england-patriots",
    "New Orleans Saints": "new-orleans-saints", "New York Giants": "new-york-giants",
    "New York Jets": "new-york-jets", "Philadelphia Eagles": "philadelphia-eagles",
    "Pittsburgh Steelers": "pittsburgh-steelers", "San Francisco 49ers": "san-francisco-49ers",
    "Seattle Seahawks": "seattle-seahawks", "Tampa Bay Buccaneers": "tampa-bay-buccaneers",
    "Tennessee Titans": "tennessee-titans", "Washington Commanders": "washington-commanders",
}

GAMES = [
    ("Atlanta Falcons", "Green Bay Packers", "Thu Sep 24", "8:15 p.m. ET", "Lambeau Field, Green Bay, WI"),
    ("Los Angeles Chargers", "Buffalo Bills", "Sun Sep 27", "1:00 p.m. ET", "Highmark Stadium, Orchard Park, NY"),
    ("Carolina Panthers", "Cleveland Browns", "Sun Sep 27", "1:00 p.m. ET", "Huntington Bank Field, Cleveland, OH"),
    ("New York Jets", "Detroit Lions", "Sun Sep 27", "1:00 p.m. ET", "Ford Field, Detroit, MI"),
    ("Houston Texans", "Indianapolis Colts", "Sun Sep 27", "1:00 p.m. ET", "Lucas Oil Stadium, Indianapolis, IN"),
    ("New England Patriots", "Jacksonville Jaguars", "Sun Sep 27", "1:00 p.m. ET", "EverBank Stadium, Jacksonville, FL"),
    ("Kansas City Chiefs", "Miami Dolphins", "Sun Sep 27", "1:00 p.m. ET", "Hard Rock Stadium, Miami Gardens, FL"),
    ("Tennessee Titans", "New York Giants", "Sun Sep 27", "1:00 p.m. ET", "MetLife Stadium, East Rutherford, NJ"),
    ("Cincinnati Bengals", "Pittsburgh Steelers", "Sun Sep 27", "1:00 p.m. ET", "Acrisure Stadium, Pittsburgh, PA"),
    ("Seattle Seahawks", "Washington Commanders", "Sun Sep 27", "1:00 p.m. ET", "Northwest Stadium, Landover, MD"),
    ("Arizona Cardinals", "San Francisco 49ers", "Sun Sep 27", "4:05 p.m. ET", "Levi's Stadium, Santa Clara, CA"),
    ("Minnesota Vikings", "Tampa Bay Buccaneers", "Sun Sep 27", "4:05 p.m. ET", "Raymond James Stadium, Tampa, FL"),
    ("Baltimore Ravens", "Dallas Cowboys", "Sun Sep 27", "4:25 p.m. ET", "Maracanã Stadium, Rio de Janeiro, Brazil"),
    ("Las Vegas Raiders", "New Orleans Saints", "Sun Sep 27", "4:25 p.m. ET", "Caesars Superdome, New Orleans, LA"),
    ("Los Angeles Rams", "Denver Broncos", "Sun Sep 27", "8:20 p.m. ET", "Empower Field at Mile High, Denver, CO"),
    ("Philadelphia Eagles", "Chicago Bears", "Mon Sep 28", "8:15 p.m. ET", "Soldier Field, Chicago, IL"),
]

WEEK2 = [
    ("Detroit Lions", "Buffalo Bills", 31, 41), ("Carolina Panthers", "Atlanta Falcons", 34, 3),
    ("New Orleans Saints", "Baltimore Ravens", 24, 17), ("Minnesota Vikings", "Chicago Bears", 9, 3),
    ("Cleveland Browns", "Tampa Bay Buccaneers", 23, 19), ("New England Patriots", "Pittsburgh Steelers", 20, 3),
    ("Cincinnati Bengals", "Houston Texans", 20, 6), ("Jacksonville Jaguars", "Denver Broncos", 13, 20),
    ("Las Vegas Raiders", "Los Angeles Chargers", 26, 14), ("Philadelphia Eagles", "Tennessee Titans", 24, 20),
    ("Seattle Seahawks", "Arizona Cardinals", 31, 7), ("Washington Commanders", "Dallas Cowboys", 20, 37),
    ("Miami Dolphins", "San Francisco 49ers", 13, 35), ("Indianapolis Colts", "Kansas City Chiefs", 30, 33),
    ("New York Giants", "Los Angeles Rams", 6, 28), ("Green Bay Packers", "New York Jets", 20, 17),
]

COACHES = {
    "Arizona Cardinals": "Mike LaFleur / Nathaniel Hackett / Nick Rallis",
    "Atlanta Falcons": "Kevin Stefanski / Tommy Rees / Jeff Ulbrich",
    "Baltimore Ravens": "Jesse Minter / Declan Doyle / Anthony Weaver",
    "Buffalo Bills": "Joe Brady / Pete Carmichael / Jim Leonhard",
    "Carolina Panthers": "Dave Canales / Brad Idzik / Ejiro Evero",
    "Chicago Bears": "Ben Johnson / Press Taylor / Dennis Allen",
    "Cincinnati Bengals": "Zac Taylor / Dan Pitcher / Al Golden",
    "Cleveland Browns": "Todd Monken / Travis Switzer / Mike Rutenberg",
    "Dallas Cowboys": "Brian Schottenheimer / Klayton Adams / Christian Parker",
    "Denver Broncos": "Sean Payton / Davis Webb / Vance Joseph",
    "Detroit Lions": "Dan Campbell / Drew Petzing / Kelvin Sheppard",
    "Green Bay Packers": "Matt LaFleur / Adam Stenavich / Jonathan Gannon",
    "Houston Texans": "DeMeco Ryans / Nick Caley / Matt Burke",
    "Indianapolis Colts": "Shane Steichen / Jim Bob Cooter / Lou Anarumo",
    "Jacksonville Jaguars": "Liam Coen / Grant Udinski / Anthony Campanile",
    "Kansas City Chiefs": "Andy Reid / Eric Bieniemy / Steve Spagnuolo",
    "Las Vegas Raiders": "Klint Kubiak / Andrew Janocko / Rob Leonard",
    "Los Angeles Chargers": "Jim Harbaugh / Mike McDaniel / Chris O'Leary",
    "Los Angeles Rams": "Sean McVay / Nate Scheelhaase / Chris Shula",
    "Miami Dolphins": "Jeff Hafley / Bobby Slowik / Sean Duggan",
    "Minnesota Vikings": "Kevin O'Connell / Wes Phillips / Brian Flores",
    "New England Patriots": "Mike Vrabel / Josh McDaniels / Zak Kuhr",
    "New Orleans Saints": "Kellen Moore / Doug Nussmeier / Brandon Staley",
    "New York Giants": "John Harbaugh / Matt Nagy / Dennard Wilson",
    "New York Jets": "Aaron Glenn / Frank Reich / Brian Duker",
    "Philadelphia Eagles": "Nick Sirianni / Sean Mannion / Vic Fangio",
    "Pittsburgh Steelers": "Mike McCarthy / Brian Angelichio / Patrick Graham",
    "San Francisco 49ers": "Kyle Shanahan / Klay Kubiak / Raheem Morris",
    "Seattle Seahawks": "Mike Macdonald / Brian Fleury / Aden Durde",
    "Tampa Bay Buccaneers": "Todd Bowles / Zac Robinson / HC Bowles calls defense",
    "Tennessee Titans": "Robert Saleh / Brian Daboll / Gus Bradley",
    "Washington Commanders": "Dan Quinn / David Blough / Daronte Jones",
}

QBS = {
    "Arizona Cardinals": ["Jacoby Brissett"], "Atlanta Falcons": ["Cooper Rush", "Jack Strand"],
    "Baltimore Ravens": ["Lamar Jackson"], "Buffalo Bills": ["Josh Allen"],
    "Carolina Panthers": ["Bryce Young", "Kenny Pickett"], "Chicago Bears": ["Caleb Williams", "Tyson Bagent"],
    "Cincinnati Bengals": ["Joe Burrow"], "Cleveland Browns": ["Deshaun Watson"],
    "Dallas Cowboys": ["Dak Prescott"], "Denver Broncos": ["Bo Nix"],
    "Detroit Lions": ["Jared Goff"], "Green Bay Packers": ["Jordan Love"],
    "Houston Texans": ["C.J. Stroud"], "Indianapolis Colts": ["Daniel Jones"],
    "Jacksonville Jaguars": ["Trevor Lawrence", "Nick Mullens"], "Kansas City Chiefs": ["Patrick Mahomes"],
    "Las Vegas Raiders": ["Kirk Cousins"], "Los Angeles Chargers": ["Justin Herbert"],
    "Los Angeles Rams": ["Matthew Stafford", "Stetson Bennett"], "Miami Dolphins": ["Malik Willis"],
    "Minnesota Vikings": ["Carson Wentz", "Kyler Murray"], "New England Patriots": ["Drake Maye"],
    "New Orleans Saints": ["Tyler Shough"], "New York Giants": ["Jaxson Dart", "Jameis Winston"],
    "New York Jets": ["Geno Smith"], "Philadelphia Eagles": ["Jalen Hurts"],
    "Pittsburgh Steelers": ["Aaron Rodgers", "Mason Rudolph"], "San Francisco 49ers": ["Brock Purdy", "Mac Jones"],
    "Seattle Seahawks": ["Drew Lock", "Sam Darnold"], "Tampa Bay Buccaneers": ["Baker Mayfield"],
    "Tennessee Titans": ["Cameron Ward"], "Washington Commanders": ["Jayden Daniels", "Marcus Mariota"],
}

WR_LOGO = dict(zip(
    "5 7 9 11 13 15 17 19 22 24 26 29 32 34 36 38 41 44 46 48 50 52 54 56 59 67 70 72 76 78 86 98".split(),
    "SEA NO LA DET CAR DAL GB JAX PHI CLV CIN BLT MIN LV DEN NYJ CHI LAC MIA IND SF WAS KC BUF NE TB ARZ HST ATL TEN NYG PIT".split(),
))
TE_LOGO = dict(zip(
    "5 7 9 11 13 15 17 19 21 23 25 27 29 31 33 35 37 39 41 43 45 47 51 55 57 59 61 63 65 76 79 85".split(),
    "BUF HST KC ARZ NO NYG DET BLT SF PHI GB PIT CIN CLV LAC NE MIN TB CAR DEN LV LA DAL TEN JAX NYJ MIA CHI IND SEA ATL WAS".split(),
))
CODE = dict(zip(
    TEAMS,
    "ARZ ATL BLT BUF CAR CHI CIN CLV DAL DEN DET GB HST IND JAX KC LV LAC LA MIA MIN NE NO NYG NYJ PHI PIT SF SEA TB TEN WAS".split(),
))

# Week 1 lever audit. A verdict describes the proposed mechanism, not the win/loss.
AUDIT = {
    "Arizona Cardinals": ("Falsified — the projected run-front/pressure advantage did not contain Seattle; Arizona allowed 31 and its two-game pass EPA allowed reached +0.16.", "Confirmed — pass-coverage exposure became the decisive weakness; the allowed pass vector is +0.16.", "No numeric prior falsifier was specified; the expected defensive hold failed."),
    "Atlanta Falcons": ("Falsified — the projected defensive edge did not contain Carolina's 34 points; pass EPA allowed is now −0.06 after a strong Week 1.", "Confirmed — the low-ceiling QB/offense risk persisted: three points, −0.44 cumulative offensive EPA/play.", "Literal aDOT/completion improvement for Rush was slight, but did not lift efficiency; no quantitative threshold was stated."),
    "Baltimore Ravens": ("Inconclusive — Henry/run efficiency remained positive (+0.17 cumulative EPA/rush), but the combined run-and-pressure mechanism was not isolated in the 24–17 loss.", "Confirmed — the forecast offensive-line/injury fragility coincided with a 17-point output and a lower offensive EPA/play than Week 1.", "Prior availability and pressure thresholds were not quantified; direct trigger UNVERIFIED."),
    "Buffalo Bills": ("Inconclusive — the active file already covered both Weeks 1–2 when created; no earlier Week 2 matchup lever exists to score.", "Inconclusive — no earlier Week 2 risk lever exists to score.", "No Week 2 falsifier was documented before the Thursday game."),
    "Carolina Panthers": ("Confirmed — the offense scored 34 at Atlanta and retained +0.10 cumulative EPA/play.", "Falsified — the forecast repeat of the Week 1 defensive collapse did not occur; allowed EPA/play improved to −0.06.", "Triggered: the explicitly stated run-defense improvement occurred; allowed rush EPA improved from +0.34 Week 1 to +0.07 cumulative."),
    "Chicago Bears": ("Falsified — Week 1 offensive explosiveness did not carry into Minnesota; Chicago scored three and cumulative EPA/play fell to +0.11.", "Confirmed — the projected Vikings pressure/protection mismatch coincided with the offensive shutdown.", "The proposed Vikings pass-rush outlier falsifier did not trigger by outcome; fresh cumulative pressure rate is UNVERIFIED."),
    "Cincinnati Bengals": ("Confirmed — the defensive-front lever produced four sacks and held Houston to six points. [NFL Week 2 review](https://www.nfl.com/news/2026-nfl-season-week-2-what-we-learned-from-sunday-s-games).", "Falsified — low Chase involvement did not persist: two Week 2 TD catches and 20% published cumulative target share.", "Triggered: Chase's published target share rose from 11.76% Week 1 to 20% cumulative."),
    "Cleveland Browns": ("Inconclusive — the run-defense lever needs Week 2 rush-only charting; the two-game allowed rush EPA is +0.02.", "Falsified — the Week 1 pass-defense catastrophe did not repeat to the same degree; allowed EPA/play improved to +0.05 cumulative.", "The prior file gave no numerical pass-defense trigger; stabilization is directionally observed."),
    "Dallas Cowboys": ("Confirmed — offense scored 37 against Washington and rose to +0.20 EPA/play, third in the refreshed league table.", "Inconclusive — the projected linebacker/secondary absence mechanism cannot be isolated from 20 points allowed; defense remains 30th by allowed EPA/play.", "No quantitative prior falsifier; replacement-player impact UNVERIFIED."),
    "Denver Broncos": ("Confirmed — defense held Jacksonville to 13 despite Denver's low offensive efficiency.", "Inconclusive — the projected protection problem remains unmeasured in a fresh two-game pressure table, despite −0.17 offensive EPA/play.", "Fresh pressure-allowed rate required to decide the prior protection falsifier: UNVERIFIED."),
    "Detroit Lions": ("Inconclusive — the active file already covered both Weeks 1–2 when created; no earlier Week 2 matchup lever exists to score.", "Inconclusive — no earlier Week 2 risk lever exists to score.", "No Week 2 falsifier was documented before the Thursday game."),
    "Green Bay Packers": ("Inconclusive — Green Bay won in overtime, but the projected offensive mechanism is unconfirmed with −0.21 cumulative EPA/play.", "Confirmed — the protection/rushing risk persisted in process terms; rush EPA is −0.43, although a fresh pressure-allowed rate is UNVERIFIED.", "The stated protection-improvement falsifier is UNVERIFIED without a fresh two-game pressure rate."),
    "Houston Texans": ("Falsified — the proposed positive-EPA ground game did not carry into the two-game aggregate (−0.08 EPA/rush).", "Confirmed — the offensive-line/weapon availability concern coincided with nine sacks across two games and six Week 2 points.", "Collins and line participation at Week 2 kickoff require official snap/inactive verification; precise trigger UNVERIFIED."),
    "Indianapolis Colts": ("Confirmed — the offense rebounded to 30 points at Kansas City and cumulative EPA/play rose to −0.06, though still negative.", "Confirmed — defensive leakage persisted; allowed EPA/play reached league-worst +0.22.", "Early-down and slot-specific falsifiers remain UNVERIFIED without play-level splits."),
    "Jacksonville Jaguars": ("Inconclusive — a current pressure split is needed to isolate the projected front-vs-Denver protection advantage.", "Inconclusive — Jacksonville lost a 10-point lead at altitude, but game sequence alone cannot establish altitude as the cause.", "The stated improved rushing/protection tests are UNVERIFIED without Week 2 split data."),
    "Kansas City Chiefs": ("Confirmed — offense rose to +0.13 cumulative EPA/play and scored 33 against Indianapolis.", "Confirmed — Week 1 defensive dominance regressed; the Colts scored 30 and allowed EPA/play is now −0.13.", "Specific Sneed/LT/Jones availability mechanisms remain UNVERIFIED; no numeric trigger was given."),
    "Las Vegas Raiders": ("Confirmed — defense held the Chargers to 14 and has −0.25 cumulative allowed EPA/play.", "Confirmed — the projected run-game efficiency risk shows in −0.29 cumulative EPA/rush despite a 26–14 win.", "Bowers availability and Jeanty game-only split remain UNVERIFIED; no precise prior cutoff was stated."),
    "Los Angeles Chargers": ("Inconclusive — the run-defense lever needs Week 2 rush-only detail; allowed rush EPA is −0.22 cumulative.", "Confirmed — offense remained near the bottom (−0.26 EPA/play) in a second 14-point loss.", "Fresh pressure-allowed rate is UNVERIFIED, so the exact line-pressure falsifier cannot be scored."),
    "Los Angeles Rams": ("Inconclusive — Nacua was inactive, removing the proposed receiver lever; Donald did return and the defense held New York to six.", "Falsified — the projected pass-protection weakness did not manifest against New York: NFL Next Gen Stats reported Stafford pressure on 15.2% of Week 2 dropbacks.", "The prior file offered no numeric falsifier; Nacua availability itself blocked the named receiver test."),
    "Miami Dolphins": ("Inconclusive — the proposed run-defense hold was swamped by pass-defense leakage; allowed rush EPA is −0.14 cumulative.", "Confirmed — the offense scored 13 against San Francisco and remains −0.14 EPA/play; pass defense also worsened to +0.46 allowed EPA/pass.", "No numeric prior trigger; fresh offensive-line pressure split UNVERIFIED."),
    "Minnesota Vikings": ("Confirmed — Minnesota held Chicago's previously explosive offense to three points.", "Confirmed in process, despite victory — QB disruption left the Vikings at −0.09 cumulative offensive EPA/play.", "Kyler Murray return/participation trigger UNVERIFIED pending Week 3 practice report."),
    "New England Patriots": ("Confirmed — the pressure-defense matchup held Pittsburgh to three points; allowed EPA/play improved to −0.25 cumulative.", "Inconclusive — Maye's turnover-under-pressure mechanism needs game-only dropback data; the Patriots won 20–3.", "No stated numeric turnover threshold; direct falsifier UNVERIFIED."),
    "New Orleans Saints": ("Confirmed — the passing-volume lever helped produce a 24–17 road win; Shough stands at +0.06 EPA/play cumulative.", "Falsified — Baltimore's projected pressure/offense advantage did not decide the game in its favor.", "No numeric prior falsifier; fresh Saints pressure-allowed figure UNVERIFIED."),
    "New York Giants": ("Falsified — the proposed Giants offensive efficiency advantage failed after Dart's first-drive knee injury; New York scored six.", "Confirmed — the projected secondary exposure materialized with Adams' eight catches, 195 yards and two TDs.", "No numeric prior falsifier; Dart's exit materially changed the matchup conditions."),
    "New York Jets": ("Inconclusive — low-mistake quarterback play remained plausible, but the offense slid to −0.03 EPA/play cumulative in an overtime loss.", "Confirmed — the earlier provider uncertainty resolved toward a negative SumerSports two-game offensive read.", "No precise prior threshold; cross-provider sign discrepancy remains unblended."),
    "Philadelphia Eagles": ("Inconclusive — Tennessee scored 20 and lost by four; the projected mismatch was smaller than the Week 1 baseline implied.", "Confirmed — early-down/offensive efficiency fragility persisted despite 2–0; EPA/play is −0.01 cumulative.", "First-down and play-action split triggers UNVERIFIED; no numeric falsifier was stated."),
    "Pittsburgh Steelers": ("Confirmed — the defense stayed strong (−0.26 allowed EPA/play cumulative) even in defeat.", "Confirmed — the projected protection/low-efficiency offense scored only three and sits at −0.39 EPA/play.", "No direct Week 2 pressure-rate verification; exact pressure falsifier UNVERIFIED."),
    "San Francisco 49ers": ("Confirmed — offensive line/pass matchup generated 35 points and +0.28 cumulative offensive EPA/play.", "Inconclusive — receiver concentration concerns need refreshed route/target exposure and health context.", "A diversified-route falsifier was not quantified; current provider share can be audited, but full route share is UNVERIFIED."),
    "Seattle Seahawks": ("Confirmed — defense held Arizona to seven and improved to −0.24 cumulative allowed EPA/play.", "Falsified as an outcome hypothesis — Lock produced +0.44 EPA/play cumulative, though current team pressure allowed is UNVERIFIED.", "The stated pass-protection-improvement falsifier remains UNVERIFIED without a fresh pressure rate."),
    "Tampa Bay Buccaneers": ("Inconclusive — Mayfield's aDOT rose to 9.08 cumulative, but offense remained −0.19 EPA/play in a 23–19 loss.", "Confirmed — offensive efficiency remained negative and the team fell to 0–2.", "Downfield-attempt direction changed, but no efficiency threshold was stated; exact trigger inconclusive."),
    "Tennessee Titans": ("Inconclusive — the defense kept Philadelphia close, but opponent-adjusted mechanism needs play-level splits.", "Falsified — the projected offensive floor did not repeat; Tennessee scored 20 and improved to −0.07 EPA/play cumulative.", "Explosive-play-rate increase was the explicit prior falsifier; current Week 2 explosive rate UNVERIFIED."),
    "Washington Commanders": ("Inconclusive — Daniels' rushing lever needs Week 2 rush-only charting; offense produced 20.", "Confirmed as an output risk — Dallas scored 37 and Washington's allowed EPA/play reached +0.09; fresh pressure-allowed mechanism UNVERIFIED.", "The prior protection hypothesis had no numeric pressure cutoff; Daniels/Mariota participation must be verified."),
}

INJURIES = {
    "Atlanta Falcons": "Sept 22 team report: CB A.J. Terrell placed on IR; DE Samson Ebukam DNP; T Jawaan Taylor full, QB Michael Penix full, QB Tua Tagovailoa full. Final Week 3 roles/designations UNVERIFIED. [Team report](https://www.packers.com/news/packers-falcons-injury-report-sept-22-2026).",
    "Green Bay Packers": "Sept 22 team report: OL Zach Bako-Bewele and G Aaron Banks DNP; G/T Anthony Belton and Donovan Jennings limited; DT Warren Brinson DNP; DT Javon Hargrave limited. Wednesday/final designation UNVERIFIED. [Team report](https://www.packers.com/news/packers-falcons-injury-report-sept-22-2026).",
    "Los Angeles Rams": "Week 2: Aaron Donald made his 2026 debut and played 32 defensive snaps; Puka Nacua (hip) was inactive. Week 3 status for Nacua, the line, and Garrett on prior-file IR requires a new official report: UNVERIFIED. [Rams recap](https://www.therams.com/news/game-recap-rams-defeat-giants-28-6-on-monday-night-football); [NFL review](https://www.nfl.com/news/giants-rams-on-monday-night-football-what-we-learned-from-los-angeles-28-6-win).",
    "New York Giants": "Dart left Week 2 with a left-knee injury; the club said Sept 22 evaluation was ongoing. Andrew Thomas (groin) and Brian Burns (ankle) were hurt late; Malik Nabers returned after a shoulder issue. Week 3 practice/final status UNVERIFIED. [Giants update](https://www.giants.com/news/jaxson-dart-knee-injury-update-status-jameis-winston); [NFL review](https://www.nfl.com/news/giants-rams-on-monday-night-football-what-we-learned-from-los-angeles-28-6-win).",
    "Chicago Bears": "Caleb Williams left Week 2 with a hamstring injury; current Week 3 participation and offensive-line availability UNVERIFIED. [NFL news](https://www.nfl.com/news/series/around-the-nfl-news).",
    "Minnesota Vikings": "Kyler Murray's return from the prior-file concussion designation and current offensive-line/front-seven status UNVERIFIED; Wentz has the larger two-game QB sample.",
    "Washington Commanders": "Daniels and Mariota both have cumulative QB plays; their Week 2 snap context and current QB/OL defensive-starter status UNVERIFIED.",
    "Houston Texans": "Nine sacks allowed through two games is documented in the prior profile; current Trent Brown/Ed Ingram practice status and front-seven absences UNVERIFIED.",
    "Indianapolis Colts": "Alec Pierce, Sauce Gardner, and Charvarius Ward dealt with Week 2 injuries; current Week 3 designations UNVERIFIED. Daniel Jones owns the two-game QB sample; Richardson was backup in the archived Week 1 depth chart and his current groin/availability status is UNVERIFIED. [NFL Week 2 review](https://www.nfl.com/news/2026-nfl-season-week-2-what-we-learned-from-sunday-s-games).",
    "Kansas City Chiefs": "Week 2 Colts scored 30, while Kansas City allowed −0.23 cumulative EPA/pass. Fresh two-game pressure generated, no-blitz pressure and pass-rush personnel health are UNVERIFIED, so pass-rush causality cannot be isolated from coverage. [Chiefs recap](https://www.chiefs.com/news/chiefs-defeat-colts-33-30-in-overtime-thriller-on-sunday-night-football).",
}

DIVISIONS = [
    ("1. NFC West", ["Los Angeles Rams", "San Francisco 49ers", "Seattle Seahawks", "Arizona Cardinals"],
     "MNF: Giants 6 at Rams 28; both sides now have two-game tables. San Francisco is 2nd in offensive EPA/play and Arizona allows +0.16 EPA/pass."),
    ("2. NFC East", ["Dallas Cowboys", "New York Giants", "Philadelphia Eagles", "Washington Commanders"],
     "Dallas is 3rd on offense and 30th on defense; the prior rank-4 claim was from an earlier snapshot. Giants' Week 2 loss was shaped by Dart's first-drive knee injury."),
    ("3. AFC West", ["Kansas City Chiefs", "Denver Broncos", "Los Angeles Chargers", "Las Vegas Raiders"],
     "Denver's refreshed offense is 27th, not 32nd. Kansas City is 10th in defensive EPA allowed; fresh pass-rush pressure rates remain UNVERIFIED."),
    ("4. AFC North", ["Cincinnati Bengals", "Baltimore Ravens", "Pittsburgh Steelers", "Cleveland Browns"],
     "Cincinnati is 2–0 with −0.09 offensive EPA/play. Baltimore's offense is 4th, but its defense is 16th after the Saints loss."),
    ("5. AFC East", ["Buffalo Bills", "Miami Dolphins", "New York Jets", "New England Patriots"],
     "Buffalo leads the league at +0.29 offensive EPA/play. Miami's allowed pass EPA is +0.46, 32nd by the rounded-value sort."),
    ("6. AFC South", ["Indianapolis Colts", "Houston Texans", "Jacksonville Jaguars", "Tennessee Titans"],
     "Houston allowed nine sacks through two games per the prior profile, including four against Cincinnati per NFL. Jacksonville lost a 10-point lead at Denver. Daniel Jones, not Richardson, owns Indianapolis's two-game QB line."),
    ("7. NFC North", ["Detroit Lions", "Green Bay Packers", "Chicago Bears", "Minnesota Vikings"],
     "Detroit's current attack is pass-led (+0.19 pass, −0.10 rush), so the earlier multi-vector label needs restraint. Green Bay has a documented OL injury cluster; Chicago scored three against Minnesota."),
    ("8. NFC South", ["New Orleans Saints", "Tampa Bay Buccaneers", "Atlanta Falcons", "Carolina Panthers"],
     "New Orleans is 1–1 after the road upset at Baltimore. Atlanta is 32nd in offensive EPA/play and EPA/pass (−0.72)."),
]


def number(cell: str) -> float:
    return float(cell.replace("%", "").replace(",", ""))


def signed(cell: str) -> str:
    value = number(cell)
    return f"{value:+.2f}".replace("+0.00", "0.00").replace("-0.00", "0.00")


def rank(data: list[dict], key: int, value: float, descending: bool) -> str:
    values = [number(item["cells"][key]) for item in data]
    ahead = sum(other > value if descending else other < value for other in values)
    tied = sum(other == value for other in values)
    return f"{'T-' if tied > 1 else ''}{ahead + 1}/32"


def implied_target_denominator(row: dict) -> int | None:
    cells = row["cells"]
    if number(cells[6]) <= 0:
        return None
    estimated_targets = round(number(cells[3]) * number(cells[12]))
    return round(estimated_targets / (number(cells[6]) / 100)) if estimated_targets else None


def source_record(team: str) -> str:
    for line in lines("standings"):
        if " | " in line and team in clean(line.split("|", 1)[0]):
            cells = [clean(x) for x in line.split("|")]
            if cells[1].strip().isdigit() and cells[2].strip().isdigit():
                return f"{cells[1].strip()}–{cells[2].strip()}"
    raise ValueError(f"missing standings: {team}")


def source_game(team: str) -> tuple[str, str, str, str, bool]:
    for away, home, date, time, venue in GAMES:
        if team == away:
            return home, date, time, venue, True
        if team == home:
            return away, date, time, venue, False
    raise ValueError(f"missing game: {team}")


def week2_result(team: str) -> str:
    for away, home, ascore, hscore in WEEK2:
        if team in (away, home):
            suffix = " (OT)" if {away, home} in (
                {"Indianapolis Colts", "Kansas City Chiefs"},
                {"Green Bay Packers", "New York Jets"},
            ) else ""
            return f"{away} {ascore}, {home} {hscore}{suffix}"
    raise ValueError(f"missing Week 2 score: {team}")


def build() -> None:
    captured_utc = datetime.now(timezone.utc)
    indy_time = captured_utc.astimezone(timezone(timedelta(hours=-4)))
    snapshot = f"{captured_utc:%Y-%m-%d %H:%M UTC} / {indy_time:%Y-%m-%d %H:%M} Indianapolis EDT"
    offense = rows("offense")
    defense = rows("defense")
    qb_rows = {r["name"]: r for r in rows("qb")}
    wr = rows("wr")
    te = rows("te")
    backs = rb_rows()
    personnel = rows("personnel")
    if len(offense) != 32 or len(defense) != 32 or len(TEAMS) != 32 or len(AUDIT) != 32:
        raise ValueError("Incomplete league table, team, or audit coverage")
    if any(number(offense[i]["cells"][2]) < number(offense[i + 1]["cells"][2]) for i in range(31)):
        raise ValueError("Offensive EPA/play source table is not descending")
    if any(number(defense[i]["cells"][2]) > number(defense[i + 1]["cells"][2]) for i in range(31)):
        raise ValueError("Defensive allowed EPA/play source table is not ascending")
    off = {r["name"]: r for r in offense}
    de = {r["name"]: r for r in defense}
    if set(off) != set(TEAMS) or set(de) != set(TEAMS):
        raise ValueError(f"Table/team mismatch: {set(TEAMS) - set(off)}, {set(TEAMS) - set(de)}")

    archive = ROOT / "archive" / "week-2"
    archive.mkdir(parents=True, exist_ok=True)
    for team, slug in TEAMS.items():
        current = ROOT / f"{slug}.md"
        prior = archive / f"{slug}.md"
        if not prior.exists():
            shutil.copy2(current, prior)
        if team in ("Los Angeles Rams", "New York Giants"):
            week1 = ROOT / "archive" / "week-1" / f"{slug}.md"
            week1.parent.mkdir(parents=True, exist_ok=True)
            if not week1.exists():
                shutil.copy2(current, week1)

    for team, slug in TEAMS.items():
        o, d = off[team]["cells"], de[team]["cells"]
        opp, date, time, venue, away = source_game(team)
        oo, od = off[opp]["cells"], de[opp]["cells"]
        qnames = QBS[team]
        if any(name not in qb_rows for name in qnames):
            raise ValueError(f"QB missing: {team}")
        qb = [qb_rows[name] for name in qnames]
        qb.sort(key=lambda x: number(x["cells"][3]), reverse=True)

        # Offense and defense are both from the offense's EPA perspective.
        matchups = [
            (number(o[5]) + number(od[5]), "team-pass"),
            (number(o[6]) + number(od[6]), "team-rush"),
            (-(number(oo[5]) + number(d[5])), "opp-pass"),
            (-(number(oo[6]) + number(d[6])), "opp-rush"),
        ]
        best_kind = max(matchups)[1]
        risk_kind = min(matchups)[1]

        def vector(kind: str, as_risk: bool = False) -> str:
            if kind == "team-pass":
                return f"{team} passing ({signed(o[5])} EPA/pass) against {opp} pass defense ({signed(od[5])} allowed EPA/pass)"
            if kind == "team-rush":
                return f"{team} rushing ({signed(o[6])} EPA/rush) against {opp} run defense ({signed(od[6])} allowed EPA/rush)"
            if kind == "opp-pass":
                return f"{team} pass defense ({signed(d[5])} allowed EPA/pass) against {opp} passing ({signed(oo[5])} EPA/pass)"
            return f"{team} run defense ({signed(d[6])} allowed EPA/rush) against {opp} rushing ({signed(oo[6])} EPA/rush)"

        falsifier = {
            "team-pass": f"If {team} produces ≤0.00 Week 3 EPA/pass on at least 20 pass plays, the proposed passing lever fails.",
            "team-rush": f"If {team} produces ≤0.00 Week 3 EPA/rush on at least 15 designed rushes, the proposed rushing lever fails.",
            "opp-pass": f"If {opp} produces >0.00 Week 3 EPA/pass on at least 20 pass plays, the proposed pass-defense lever fails.",
            "opp-rush": f"If {opp} produces >0.00 Week 3 EPA/rush on at least 15 designed rushes, the proposed run-defense lever fails.",
        }[best_kind]
        extra = ""
        if team == "New York Giants" or opp == "New York Giants":
            extra = " Dart's Week 3 availability is a separate pregame condition."

        p_rows = [r for r in personnel if r["name"] == team and r["cells"][2] in {"11", "12", "13"}]
        p_by_group = {r["cells"][2]: r for r in p_rows}
        p_total = {r["cells"][3] for r in p_rows}
        p_sum = sum(number(r["cells"][5]) for r in p_rows)
        clean_personnel = len(p_total) <= 1 and p_sum <= 100.01
        p_values = []
        for group in ("11", "12", "13"):
            if group in p_by_group and clean_personnel:
                p_values.append(f"{group}: {p_by_group[group]['cells'][5]}")
            else:
                p_values.append(f"{group}: UNVERIFIED")
        p_denom = next(iter(p_total)) if p_total else "UNVERIFIED"
        epa_reconciles = (
            p_denom != "UNVERIFIED"
            and abs(number(o[3]) / number(p_denom) - number(o[2])) <= 0.011
        )

        weapon_rows = []
        for table, mapping, pos in ((wr, WR_LOGO, "WR"), (te, TE_LOGO, "TE")):
            weapon_rows.extend((r, pos) for r in table if mapping.get(r["logo"]) == CODE[team])
        denominators = [implied_target_denominator(r) for r, _ in weapon_rows]
        counts = Counter(value for value in denominators if value is not None)
        denominator_mode, denominator_support = counts.most_common(1)[0] if counts else (None, 0)
        weapon_rows.sort(key=lambda rp: number(rp[0]["cells"][6]), reverse=True)
        weapon_rows = weapon_rows[:4]
        weapon_lines = []
        for r, pos in weapon_rows:
            c = r["cells"]
            share = c[6]
            note = f"{c[3]} routes run; provider share exposure may differ by games played"
            implied = implied_target_denominator(r)
            if denominator_support >= 2 and implied is not None and abs(implied - denominator_mode) > 2:
                share = f"UNVERIFIED two-game share (provider {c[6]}; implied target denominator {implied} vs team mode {denominator_mode})"
                note = f"{c[3]} routes; provider exposure window differs"
            if team == "Los Angeles Rams" and r["name"] == "Puka Nacua":
                share = "UNVERIFIED two-game share (provider 33.33% in active game)"
                note = "20 Week 1 routes; inactive Week 2 (hip)"
            weapon_lines.append(f"| {r['name']} | {pos} | {share} | UNVERIFIED | {c[13]} | UNVERIFIED | {note} |")
        if not weapon_lines:
            weapon_lines = ["| UNVERIFIED | — | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | Source listing missing |"]

        team_backs = [r for r in backs if r["team"] == CODE[team]]
        team_backs.sort(key=lambda r: number(r["cells"][1]), reverse=True)
        lead_back = team_backs[0] if team_backs else None
        if lead_back and number(lead_back["cells"][13]) >= 15:
            c = lead_back["cells"]
            weapon_lines.append(f"| {lead_back['name']} | RB | {c[13]} | UNVERIFIED | UNVERIFIED | UNVERIFIED | {c[9]} catches; routes not published in RB table |")

        qblines = []
        for item in qb:
            c = item["cells"]
            qblines.append(f"{item['name']}: EPA/play **{signed(c[5])}** ({c[3]} QB plays), completion **{c[11]}**, aDOT **{c[10]}**, time to throw **{c[13]} s**, scramble rate **{c[8]}**")

        best, worst, prior_falsifier = AUDIT[team]
        ofrank = rank(offense, 2, number(o[2]), True)
        dfrank = rank(defense, 2, number(d[2]), False)
        orankp = rank(offense, 5, number(o[5]), True)
        orankr = rank(offense, 6, number(o[6]), True)
        drankp = rank(defense, 5, number(d[5]), False)
        drankr = rank(defense, 6, number(d[6]), False)

        injury = INJURIES.get(team, "No post-Week 2 official team practice report was verified for this profile at the snapshot. Offensive-line starters/practice status and key defensive absences for Week 3: UNVERIFIED; prior Week 2 designations are stale.")
        if team == "Cincinnati Bengals":
            process = "The 2–0 record coexists with negative offensive EPA/play; defense and situational finishing have carried results."
        elif team == "Denver Broncos":
            process = "The Week 2 win does not erase a 27th-ranked two-game offense; defense remains a separate, stronger vector."
        elif team == "Dallas Cowboys":
            process = "Third-ranked offensive EPA/play and 30th-ranked allowed EPA/play create high game-to-game variance; the 1–1 record alone obscures both."
        elif team == "New York Giants":
            process = "The 28–6 Week 2 loss includes an early Dart injury and Winston relief; the two-game offensive average mixes two QB contexts."
        elif team == "Los Angeles Rams":
            process = "The 28–6 Monday rebound occurred with Donald active and Nacua inactive; do not extrapolate either one-game lineup as a fixed identity."
        else:
            process = f"Two games remain noise dominated; {source_record(team)} is an outcome, while {signed(o[2])} offensive and {signed(d[2])} allowed EPA/play are provisional process reads."

        rb_line = (f"{lead_back['name']}: {lead_back['cells'][1]} carries, {signed(lead_back['cells'][2])} EPA/rush, {lead_back['cells'][8]} provider success; "
                   if lead_back else "Primary RB: UNVERIFIED; ")

        text = f"""## {team} — Tactical & Metric Profile

- **Snapshot:** Compiled {snapshot}. Sample Window: 2026 Regular Season Weeks 1–2 (Record: {source_record(team)}).
- **Next Opponent:** Week 3 {'at ' if away else 'vs. '}{opp}; {date}, 2026, {time}; {venue}. [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-3); [venue list](https://nflschedules.com/weeks/2026/week-3/).
- **Canonical Sources:** [SumerSports offense](https://sumersports.com/teams/offensive/), [defense](https://sumersports.com/teams/defensive/), [QB](https://sumersports.com/players/quarterback/), [WR](https://sumersports.com/players/wide-receiver/), [TE](https://sumersports.com/players/tight-end/); [NFL standings](https://www.nfl.com/standings/league/2026/reg) and [Week 2 results](https://www.nfl.com/scores/2026/week-2).
- **Provider Data Timestamps:** SumerSports team/personnel pages: 09-22-2026 04:37 AM EST (provider label); QB/WR/TE pages: 09-23-2026 05:22 AM EST. Week 2 Monday result is included in both team tables.
- **Reliability & Extraction Flags:** SumerSports EPA is offense-signed; lower defensive EPA allowed is better. EPA/pass and EPA/rush ranks below are Python-sorted from published two-decimal values (ties shared); provider EPA/play table order was checked. Published total offensive EPA divided by the personnel-page play count {'reconciles with' if epa_reconciles else 'does NOT independently reconcile with'} rounded EPA/play for this team; {'the play denominator is therefore only a personnel-page count' if not epa_reconciles else 'rounding tolerance 0.011 EPA/play'}. Provider success is not KBA 04 down/distance success. Personnel rows were screened for denominator mismatch/sum over 100%; missing groups stay UNVERIFIED. Sharp pressure tables retrieved earlier in the project were stale after Week 1. Sharp-versus-Sumer defensive EPA sign reconciliation for the same two-game window is UNVERIFIED; no blending. Four-man rush, PROE, motion, no-blitz pressure, route share and explosive receptions lack a verified current series.

### 0. Weekly Matchup & Falsifier Audit (Week 2)

- **Previous Matchup Result:** {week2_result(team)}. {process}
- **Best Feature Hypothesis:** {best.split(' — ', 1)[-1]} **Verdict: {best.split(' — ', 1)[0]}.**
- **Worst Feature Hypothesis:** {worst.split(' — ', 1)[-1]} **Verdict: {worst.split(' — ', 1)[0]}.**
- **Falsifiers Triggered:** {prior_falsifier}

### 1. Identity & Scheme Baselines

- **Coaching Staff:** HC / OC / DC: {COACHES[team]} (carried from prior profile; current staff revalidation UNVERIFIED).
- **Personnel Groupings (Sample: {p_denom} charted plays):** {' | '.join(p_values)}. {'Denominator and sum checks passed for shown rows.' if clean_personnel else 'Rows failed a denominator/sum check; all rates UNVERIFIED.'} [SumerSports personnel](https://sumersports.com/teams/offensive/personnel-tendency/).
- **Scheme Rates:** PROE **UNVERIFIED** | Motion **UNVERIFIED** | Situation-neutral seconds/play **UNVERIFIED**.
- **Defensive Base & Tendencies:** Nominal front **UNVERIFIED** | Blitz **UNVERIFIED** | Man **UNVERIFIED** | Zone **UNVERIFIED** | Four-man rush **UNVERIFIED**.

### 2. Offensive Profile (Efficiency & Vectors)

- **Cumulative Team Efficiency:** EPA/play **{signed(o[2])} ({ofrank})** | EPA/pass **{signed(o[5])} ({orankp})** | EPA/rush **{signed(o[6])} ({orankr})** | Provider success **{o[4]}**; Weeks 1–2. [SumerSports offense](https://sumersports.com/teams/offensive/).
- **Passing Vector:** {'; '.join(qblines)}. Pressure allowed **UNVERIFIED**; no-blitz pressure allowed **UNVERIFIED**. QB table lists plays, not a confirmed team dropback denominator. [SumerSports QB](https://sumersports.com/players/quarterback/).
- **Rushing Vector:** Team EPA/rush **{signed(o[6])}**; {rb_line}rush stuff rate allowed **UNVERIFIED**. [SumerSports RB](https://sumersports.com/players/running-back/) (updated 09-23-2026 06:22 AM ET; abbreviated RB names as published).
- **Structural Strength:** Best available two-game attack vector is {'passing' if number(o[5]) >= number(o[6]) else 'rushing'} ({signed(o[5] if number(o[5]) >= number(o[6]) else o[6])} EPA per corresponding play). Treat the rank as provisional.
- **Structural Vulnerability:** Weaker attack vector is {'rushing' if number(o[5]) >= number(o[6]) else 'passing'} ({signed(o[6] if number(o[5]) >= number(o[6]) else o[5])} EPA per corresponding play); protection, game script and opponent strength require separate verification.

### 3. Defensive Profile (Efficiency & Funnels)

- **Cumulative Defensive Allowed:** EPA/play **{signed(d[2])} ({dfrank})** | EPA/pass allowed **{signed(d[5])} ({drankp})** | EPA/rush allowed **{signed(d[6])} ({drankr})** | Provider success allowed **{d[4]}**; Weeks 1–2. [SumerSports defense](https://sumersports.com/teams/defensive/).
- **Pass Defense & Pressure:** Pressure generated **UNVERIFIED** | No-blitz pressure **UNVERIFIED** | Sack conversion **UNVERIFIED**.
- **Run Defense:** Rush stuff rate **UNVERIFIED** | Yards before contact allowed **UNVERIFIED**.
- **Defensive Funnel Read:** {'Passing' if number(d[5]) > number(d[6]) else 'Rushing'} has the higher allowed EPA ({signed(d[5] if number(d[5]) > number(d[6]) else d[6])}); provisional relative funnel only, with no opponent adjustment.

### 4. Key Personnel, Usage & Trench State

- **Primary Weapons (SumerSports published two-game season table; individual exposure windows may differ):** Target share and YPRR are provider values; route share and 20+ reception counts are UNVERIFIED. Routes run are shown to retain denominator context.

| Player | Pos | Target Share | Route Share | YPRR | Explosive Receptions (20+) | Status / Role Note |
|---|:---:|---:|---:|---:|---:|---|
{chr(10).join(weapon_lines)}

- **Trench & Injury Status (post-Week 2 review, September 23):** {injury}

### 5. Week 3 Matchup Indicators & Falsifiers (vs. {opp})

- **Primary Matchup Advantage:** {vector(best_kind)}. This is the strongest signed two-game vector contrast available, a hypothesis rather than a priced edge.
- **Primary Matchup Risk:** {vector(risk_kind, True)}. This is the weakest signed contrast and requires game-script/personnel adjustment.
- **Active Falsifiers:** {falsifier}{extra}
- **Uncertainty & Gating Flags:** UNVERIFIED: PROE, motion, situation-neutral pace, coverage and four-man rush splits, fresh cumulative pressure allowed/generated and rush-stuff rates, route shares and 20+ receptions, final Week 3 offensive-line/key defender/QB designations, opponent-adjusted rates and two-game shrinkage, current market price and devigged comparison, calibration, and game-day weather where relevant. Apply league priors and variance shrinkage for UNVERIFIED inputs; do not block pricing or analysis.
"""
        (ROOT / f"{slug}.md").write_text(text, encoding="utf-8")
    index = [
        "# NFL Persistent Team Profiles — Week 2 Reconciliation",
        "",
        "Updated September 23, 2026. All 32 active profiles cover the 2026 regular-season Weeks 1–2 sample and follow [INSTRUCTIONAL-GUIDE.md](INSTRUCTIONAL-GUIDE.md). Earlier active versions were preserved in [archive/week-2](2026/archive/week-2/); Rams and Giants Week 1 reads were also copied to [archive/week-1](2026/archive/week-1/).",
        "",
        "Canonical rate source: [SumerSports offense](https://sumersports.com/teams/offensive/) and [defense](https://sumersports.com/teams/defensive/), both stamped September 22, 2026 04:37 AM EST by the provider. Records: [NFL standings](https://www.nfl.com/standings/league/2026/reg). Week 3 fixtures: [NFL schedule](https://www.nfl.com/schedules/2026/by-week/reg-3). Ranks are from the two-game SumerSports tables; lower defensive allowed EPA is better. Two games are provisional; UNVERIFIED inputs are proxied with league priors and variance shrinkage rather than blocking analysis.",
        "",
    ]
    for title, teams, note in DIVISIONS:
        index.extend([f"## Pass {title}", "", f"- **Reconciliation:** {note}", "",
                      "| Team | Record | Offensive EPA/play rank | Defensive allowed EPA/play rank | Profile |",
                      "|---|:---:|:---:|:---:|---|"])
        for team in teams:
            index.append(f"| {team} | {source_record(team)} | {rank(offense, 2, number(off[team]['cells'][2]), True)} | {rank(defense, 2, number(de[team]['cells'][2]), False)} | [{TEAMS[team]}](2026/{TEAMS[team]}.md) |")
        index.append("")
    index.extend(["## Open data gates", "", "- **UNVERIFIED:** Fresh cumulative pressure and rush-stuff rates, PROE, motion, route shares, 20+ reception counts, same-window Sharp/Sumer defensive sign reconciliation, final Week 3 injury designations, live market/de-vig comparison, and calibrated opponent adjustment. Rates are not zeros.", ""])
    (ROOT.parent / "README.md").write_text("\n".join(index), encoding="utf-8")
    flat = [team for _, members, _ in DIVISIONS for team in members]
    assert len(flat) == len(set(flat)) == 32 and set(flat) == set(TEAMS)
    for title, members, _ in DIVISIONS:
        for team in members:
            content = (ROOT / f"{TEAMS[team]}.md").read_text(encoding="utf-8")
            assert f"(Record: {source_record(team)})" in content, (title, team, "record")
            assert f"Weeks 1–2" in content, (title, team, "sample")
            assert all(f"### {section}." in content for section in range(6)), (title, team, "schema")
            assert "- **Active Falsifiers:**" in content and "- **Pricing Gating Check:**" in content
        print(title, "validated", len(members), "profiles")
    assert len(list((ROOT / "archive" / "week-2").glob("*.md"))) == 32
    print("updated", len(TEAMS), "profiles; archived previous versions; rebuilt index")


if __name__ == "__main__":
    build()
