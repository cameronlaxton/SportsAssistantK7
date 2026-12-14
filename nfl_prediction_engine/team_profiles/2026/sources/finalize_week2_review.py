"""Apply the post-Week-2 official Week 3 availability review to 32 profiles.

The efficiency baseline remains the September 23 SumerSports capture. The NFL
injury article below was updated September 27 and contains Week 3 final game
designations (not game-day inactives or a complete injured-reserve list).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://amp.nfl.com/news/nfl-week-3-injury-report-player-statuses-for-all-16-games"

# Each entry is transcribed from the NFL Week 3 injury status article. A player
# not listed there has no documented designation in this source, not a clean bill
# of health. OL and defense categories are retained even when the list is empty.
STATUS = {
    "arizona-cardinals": "OL: no player listed; defense: S Dadrion Taylor-Demerson OUT (back), DL Roy Lopez QUESTIONABLE (groin), CB Max Melton QUESTIONABLE (toe)",
    "atlanta-falcons": "OL: no player listed; defense: DE Samson Ebukam OUT (hamstring), CB Billy Bowman Jr. QUESTIONABLE (Achilles)",
    "baltimore-ravens": "OL: OT Ronnie Stanley OUT (toe); defense: no player listed; other: WR Zay Flowers QUESTIONABLE (hamstring)",
    "buffalo-bills": "OL: G Ar'maj Reed-Adams QUESTIONABLE (elbow); defense: DB Jordan Hancock OUT (hamstring), DB T.J. Sanders OUT (illness), DL Ed Oliver QUESTIONABLE (hip); other: WR Keon Coleman and WR DJ Moore QUESTIONABLE",
    "carolina-panthers": "OL: no player listed; defense: LB Claudin Cherelus OUT (shoulder), LB Devin Lloyd OUT (calf), S Nick Scott OUT (rib); other: WR Jalen Coker and WR Xavier Legette QUESTIONABLE",
    "chicago-bears": "OL: no player listed; defense: DL Shemar Turner OUT (knee), LB Noah Sewell OUT (Achilles); other: QB Caleb Williams OUT (hamstring)",
    "cincinnati-bengals": "OL: no player listed; defense: DT B.J. Hill DOUBTFUL (Achilles); other: WR Andrei Iosivas OUT (thumb)",
    "cleveland-browns": "OL: G Teven Jenkins OUT (back); defense: CB Tyson Campbell QUESTIONABLE (ankle/hip/knee), S Grant Delpit QUESTIONABLE (shoulder)",
    "dallas-cowboys": "OL: no player listed; defense: LB DeMarvion Overshown OUT (hamstring), CB Cobie Durant OUT (hamstring), S Malik Hooker OUT (forearm), S P.J. Locke OUT (foot)",
    "denver-broncos": "OL: no player listed; defense: no player listed; other: RB Jonah Coleman OUT (ankle), WR Marvin Mims Jr. QUESTIONABLE (foot)",
    "detroit-lions": "OL: Ben Bartch OUT (foot); defense: DB Thomas Harper OUT (ankle)",
    "green-bay-packers": "OL: G Aaron Banks OUT (injury not specified in league article), OL Zach Bako-Bewele OUT (knee); defense: DT Warren Brinson OUT (calf), DT Anthony Campbell QUESTIONABLE (ankle), DT Javon Hargrave QUESTIONABLE (knee/concussion); other: WR Jayden Reed OUT (neck)",
    "houston-texans": "OL: Ed Ingram OUT (groin), OT Trent Brown QUESTIONABLE (knee/wrist); defense: DE Jadeveon Clowney OUT (knee), LB Jake Hummel OUT (injury not specified), S M.J. Stewart OUT (knee); other: WR Nico Collins OUT (hamstring)",
    "indianapolis-colts": "OL: no player listed; defense: CB Charvarius Ward QUESTIONABLE (groin); other: WR Ashton Dulin OUT (ankle), WR Alec Pierce OUT (heel)",
    "jacksonville-jaguars": "OL: no player listed; defense: DT Albert Regis DOUBTFUL (elbow)",
    "kansas-city-chiefs": "OL: OT Josh Simmons OUT (back); defense: DB Chamarri Conner OUT (knee)",
    "las-vegas-raiders": "OL: no player listed; defense: S Treydan Stukes OUT (concussion), DE Kwity Paye QUESTIONABLE (illness); other: TE Brock Bowers QUESTIONABLE (knee), QB Aidan O'Connell QUESTIONABLE (personal)",
    "los-angeles-chargers": "OL: G Kayode Awosika OUT (fibula), OL Trey Pipkins OUT (knee); defense: DT Dalvin Tomlinson OUT (hamstring), DB Elijah Molden OUT (hamstring), CB Rodney Shelley QUESTIONABLE (hamstring); other: WR Brenen Thompson and TE Charlie Kolar OUT, QB Trey Lance QUESTIONABLE",
    "los-angeles-rams": "OL: no player listed; defense: S Kamren Kinchens DOUBTFUL (hamstring); other: WR Puka Nacua DOUBTFUL (hip), TE Colby Parkinson QUESTIONABLE (knee). Previously reported Myles Garrett IR status was not rechecked in this article",
    "miami-dolphins": "OL: no player listed; defense: DE Robert Beal Jr. OUT (hamstring), CB Julius Brents QUESTIONABLE (knee); other: WR Caleb Douglas OUT, RB Jaylen Wright DOUBTFUL, WR Ryan Miller QUESTIONABLE",
    "minnesota-vikings": "OL: C Nick Samac OUT (knee); defense: LB Ivan Pace Jr. QUESTIONABLE (personal)",
    "new-england-patriots": "OL: no player listed; defense: LB Dre'Mont Jones OUT (shoulder), S Craig Woodson QUESTIONABLE (shoulder); other: TE Eli Raridon QUESTIONABLE (thigh)",
    "new-orleans-saints": "OL: no player listed; defense: DL Christen Miller OUT (toe), CB Martin Emerson QUESTIONABLE (shoulder); other: WR Barion Brown OUT (hamstring)",
    "new-york-giants": "OL: no player listed; defense: OLB Brian Burns QUESTIONABLE (ankle), CB Deonte Banks QUESTIONABLE (calf), S Tyler Nubin QUESTIONABLE (calf)",
    "new-york-jets": "OL: no player listed; defense: LB Francisco Mauigoa OUT (quad), S Minkah Fitzpatrick OUT (groin), DE Joseph Ossai QUESTIONABLE (foot); other: RB Kene Nwangwu and TE Mason Taylor OUT, WR Adonai Mitchell QUESTIONABLE",
    "philadelphia-eagles": "OL: OT Fred Johnson OUT (knee); defense: LB Jonathan Greenard QUESTIONABLE (pectoral); other: WR Marquise Brown OUT (ankle), TE Dallas Goedert OUT (knee)",
    "pittsburgh-steelers": "OL: G Gennings Dunker OUT (knee); defense: CB Jamel Dean QUESTIONABLE (ankle), CB Joey Porter Jr. QUESTIONABLE (conditioning); other: RB Rico Dowdle OUT, RB Jaylen Warren and WR Michael Pittman QUESTIONABLE",
    "san-francisco-49ers": "OL: no player listed; defense: DE Nick Bosa OUT (knee/calf), DE Romello Height OUT (hand), DT James Thompson Jr. OUT (ankle); other: WR Demarcus Robinson OUT, WR Mike Evans QUESTIONABLE",
    "seattle-seahawks": "OL: no player listed; defense: S Julian Love OUT (calf), S Ty Okada OUT (hamstring), DT Brandon Pili QUESTIONABLE (concussion/neck)",
    "tampa-bay-buccaneers": "OL: no player listed; defense: OLB Rueben Bain Jr. OUT (groin), LB Josiah Trotter OUT (shoulder)",
    "tennessee-titans": "OL: no player listed; defense: CB Cordale Flott QUESTIONABLE (quad); other: RB Tyjae Spears QUESTIONABLE (ankle)",
    "washington-commanders": "OL: G Samuel Cosmi OUT (concussion/throat); defense: LB Frankie Luvu OUT (groin), S Nick Cross OUT (illness); other: QB Jayden Daniels OUT (left elbow), TE Chigoziem Okonkwo OUT (hamstring)",
}

# These prior lever verdicts had been scored from the final score or an adjacent
# cumulative vector while the proposed pressure/usage mechanism itself was not
# measured. Preserve the outcome as context but score the mechanism honestly.
AUDIT_REVISIONS = {
    "baltimore-ravens": {
        "Worst Feature Hypothesis": "The prior offensive-line/injury fragility is plausible after a 17-point game, but no Week 2 pressure-allowed or lineup split isolates that mechanism. **Verdict: Inconclusive.**",
    },
    "chicago-bears": {
        "Worst Feature Hypothesis": "The prior Vikings-pressure versus Bears-protection mismatch is plausible after Chicago scored three, but a Week 2 pressure rate was not retrieved. **Verdict: Inconclusive.**",
    },
    "green-bay-packers": {
        "Worst Feature Hypothesis": "The run component struggled (−0.43 cumulative EPA/rush), but the prior 54.3% pressure-allowed versus Jets-pressure mechanism lacks a fresh protection split. **Verdict: Inconclusive.**",
    },
    "houston-texans": {
        "Worst Feature Hypothesis": "Nine sacks allowed through two games and six Week 2 points support the protection concern; the named Week 2 OL and Nico Collins participation needed to attribute the cause was not checked. **Verdict: Inconclusive.**",
    },
    "kansas-city-chiefs": {
        "Best Feature Hypothesis": "The prior file proposed underneath tackling and pressure/outlet matchups. Indianapolis scored 30, but Week 2 tackling, route and pressure splits were not retrieved. **Verdict: Inconclusive.**",
        "Worst Feature Hypothesis": "The prior file named a replacement-LT edge mismatch, quick slot separation if Sneed/Conner were limited, and interior stress if Jones played less. Indianapolis scored 30 and cumulative EPA allowed moved to −0.13, but the named lineup and pressure mechanisms were not isolated. **Verdict: Inconclusive.**",
    },
    "minnesota-vikings": {
        "Best Feature Hypothesis": "The prior pressure-against-Chicago-protection lever aligned with holding Chicago to three points, but Minnesota's Week 2 pressure rate was not retrieved. **Verdict: Inconclusive.**",
        "Worst Feature Hypothesis": "The prior quarterback disruption risk is supported by −0.09 cumulative offensive EPA/play despite the win; the exact injury/participation effect was not isolated. **Verdict: Inconclusive.**",
    },
    "new-england-patriots": {
        "Best Feature Hypothesis": "The prior pressure-defense matchup aligned with Pittsburgh scoring three and New England allowing −0.25 EPA/play cumulatively; Week 2 pressure generation was not retrieved. **Verdict: Inconclusive.**",
    },
    "new-orleans-saints": {
        "Best Feature Hypothesis": "New Orleans won 24–17 and Shough has +0.06 cumulative QB EPA/play, but Week 2 passing volume and pressure splits needed to confirm the prior passing-volume lever were not retrieved. **Verdict: Inconclusive.**",
    },
    "pittsburgh-steelers": {
        "Worst Feature Hypothesis": "The low-efficiency portion is supported by three points and −0.39 cumulative offensive EPA/play; the named protection mechanism lacks a Week 2 pressure-allowed rate. **Verdict: Inconclusive.**",
    },
    "san-francisco-49ers": {
        "Best Feature Hypothesis": "San Francisco scored 35 and reached +0.28 cumulative offensive EPA/play, but the prior combined offensive-line and defensive-pressure matchup lacks Week 2 protection/pressure splits. **Verdict: Inconclusive.**",
    },
    "seattle-seahawks": {
        "Worst Feature Hypothesis": "Lock reached +0.44 cumulative QB EPA/play and Seattle scored 31, but the prior 51.9% pressure-allowed concern cannot be scored without a Week 2 pressure-allowed rate. **Verdict: Inconclusive.**",
    },
    "tennessee-titans": {
        "Worst Feature Hypothesis": "Tennessee improved to 20 points and −0.07 cumulative offensive EPA/play, but the prior explosive-play, early-down and pressure thresholds were not remeasured. **Verdict: Inconclusive.**",
    },
    "washington-commanders": {
        "Worst Feature Hypothesis": "The prior risk concerned Washington pass protection against Dallas's rush. Washington scored 20, but its Week 2 pressure-allowed rate was not retrieved; Dallas's 37 points address Washington's defense, not the named protection lever. **Verdict: Inconclusive.**",
    },
}


def update() -> None:
    files = sorted(ROOT.glob("*.md"))
    assert len(files) == len(STATUS) == 32
    assert {path.stem for path in files} == set(STATUS)
    for path in files:
        content = path.read_text(encoding="utf-8")
        if "profile review addendum September 28, 2026" not in content:
            content = content.replace(
                "Week 2 Monday result is included in both team tables.",
                "Week 2 Monday result is included in both team tables. NFL Week 3 final injury-status article updated September 27, 2026; profile review addendum September 28, 2026.",
            )
        # The published final designations have now been checked; game-day
        # participation and injured-reserve completeness remain separate.
        content = content.replace(
            "final Week 3 offensive-line/key defender/QB designations,",
            "game-day inactive/participation confirmation and IR/depth-chart completeness,",
        )
        pattern = r"(?m)^- \*\*Trench & Injury Status \([^\n]+$"
        replacement = (
            "- **Trench & Injury Status (Week 3 final report; NFL article updated September 27):** "
            + STATUS[path.stem]
            + f". [NFL Week 3 injury report]({SOURCE}). "
            "These are pregame designations, not game-day inactives or a complete IR list."
        )
        content, count = re.subn(pattern, lambda _: replacement, content)
        assert count == 1, (path, "missing or duplicate injury line")
        for label, value in AUDIT_REVISIONS.get(path.stem, {}).items():
            audit_pattern = rf"(?m)^- \*\*{re.escape(label)}:\*\*[^\n]*$"
            audit_line = f"- **{label}:** {value}"
            content, audit_count = re.subn(audit_pattern, lambda _: audit_line, content)
            assert audit_count == 1, (path, label)
        if path.stem == "arizona-cardinals":
            content = content.replace(
                "- **Worst Feature Hypothesis:** pass-coverage exposure became the decisive weakness; the allowed pass vector is +0.16. **Verdict: Confirmed.**",
                "- **Worst Feature Hypothesis:** the prior file flagged Marvin Harrison Jr.'s low usage. **Verdict: Confirmed.** He had zero Week 2 catches and one catch for 33 yards through two games, per the Cardinals; an exact two-game target share was not retrievable from the saved SumerSports leaderboard. [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process).",
            )
            content = content.replace("**Verdict: Confirmed (directionally).**", "**Verdict: Confirmed.**")
            assert "pass-coverage exposure became the decisive weakness" not in content
            content = content.replace(
                "| Kendrick Bourne | WR | 17.46% | UNVERIFIED | 1.59 | UNVERIFIED | 54 routes run; provider share exposure may differ by games played |",
                "| Kendrick Bourne | WR | 17.46% | UNVERIFIED | 1.59 | UNVERIFIED | 54 routes run; provider share exposure may differ by games played |\n"
                "| Marvin Harrison Jr. | WR | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | One catch for 33 yards through Week 2; absent from saved SumerSports receiver leaderboard; prior low-usage risk persists [Cardinals report](https://www.azcardinals.com/news/marvin-harrison-jr-knows-noise-expectations-but-sticks-to-process) |",
            )
            assert "| Marvin Harrison Jr. | WR |" in content
        path.write_text(content, encoding="utf-8")
    print("Updated official injury designations in 32 profiles; corrected Arizona audit and usage row.")


if __name__ == "__main__":
    update()
