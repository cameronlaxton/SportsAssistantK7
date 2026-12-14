"""
convert_profile.py — parse a markdown team profile into validated JSON.

Reads one or more of the six-section markdown profiles under
``team_profiles/2026/`` (e.g. ``indianapolis-colts.md``,
``kansas-city-chiefs.md``) and writes a JSON extraction record that validates
against the pydantic model in ``schema_validator.py``.

What the converter does and does not claim:

  * Every bold value becomes a typed ``Metric`` with a canonical ``key`` when the
    section/label/context grammar recognises it, a parsed rank (``T-21/32``), its
    own sample ``window`` and ``provider`` where the sentence names them, the
    parenthetical ``qualifier`` and sample size that followed it, and the bullet's
    source links. Numeric-looking labels such as a ``4-3`` front are categories.
  * Bold is typography, not verification. A value is ``parsed`` unless it matches
    the reconciled machine-readable evidence the profile links to (then
    ``source_supported``), or its own qualifier says it is an estimate or
    UNVERIFIED (``assumed``) or derived (``derived``). A token that does not fit
    the metric grammar is kept as text with a warning instead of a wrong number.
  * Weapons tables are read by exact header: route share (a percentage) and route
    count (a number of routes) never share a field, and status/role notes,
    UNVERIFIED cells and the raw row are preserved.
  * Each JSON records the SHA-256 of its Markdown and the converter version, is
    written atomically, and a failed conversion moves any older JSON aside
    (``.json.stale``) so it cannot pass as current. ``load_profile_json()``
    refuses a JSON whose hash no longer matches its Markdown.

Nothing is invented. A value absent from the source stays ``None``; an
``UNVERIFIED`` field is recorded as such rather than coerced to zero.

Usage
-----
    python convert_profile.py                 # convert all active 2026 profiles
    python convert_profile.py path/to/a.md b.md
    python convert_profile.py --out-dir out   # write JSON somewhere else
    python convert_profile.py --combined all-profiles.json

Requires: pydantic v2 (``pip install "pydantic>=2"``).
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from schema_validator import (
    Bullet,
    Metric,
    PersonnelGrouping,
    ProfileSection,
    QBProfile,
    QBPassingMetrics,
    SnapshotMeta,
    SourceLink,
    TeamProfile,
    UnverifiedTag,
    WeaponUsage,
    validate_profile,
)

CONVERTER_VERSION = "2.0.0"

# --------------------------------------------------------------------------- #
# Text normalisation helpers
# --------------------------------------------------------------------------- #

# Match a numeric value (sign optional). Text is normalised so the only minus
# sign we ever see is ASCII '-'.
_NUM = r"[-+]?\d+(?:\.\d+)?"
_NUM_RE = re.compile(_NUM)

# A markdown link: [text](url).
_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")

# A bold span: **...** (non-greedy).
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)

# A section heading: ### 2. Offensive Profile (Efficiency & Vectors)
_SECTION_RE = re.compile(r"^###\s+(?:(\d+)\.\s*)?(.+?)\s*$")

# A leading bullet label: - **Overall Offensive EPA/Play & Success Rate:** body
_LABEL_RE = re.compile(r"^\*\*(.+?):\*\*\s*(.*)$", re.DOTALL)

_LEADING_FILLER_RE = re.compile(
    r"^(?:and|with|of|the|a|an|versus|vs\.?|per|over|at|in|by|from|its|their)\s+",
    re.IGNORECASE,
)


def normalize_text(text: str) -> str:
    """Convert the unicode minus / non-breaking hyphen to ASCII '-'.

    Leaves en-dashes (ranges like ``1-13``) and em-dashes (titles) alone.
    """
    return text.replace("−", "-").replace("‑", "-")


def strip_links(text: str) -> str:
    """Drop links entirely (label and target)."""
    return _LINK_RE.sub("", text)


def link_labels(text: str) -> str:
    """Replace each link with its label, keeping the prose readable."""
    return _LINK_RE.sub(lambda m: m.group(1), text)


def extract_links(text: str) -> List[SourceLink]:
    return [SourceLink(label=clean_ws(m.group(1)), target=m.group(2).strip())
            for m in _LINK_RE.finditer(text)]


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------------------- #
# Clause / sentence segmentation (paren-aware, bold spans atomic)
# --------------------------------------------------------------------------- #

def _mask_bold(text: str) -> str:
    """Blank out bold contents so their punctuation never splits a clause."""
    return _BOLD_RE.sub(lambda m: "**" + "x" * len(m.group(1)) + "**", text)


_ABBREVIATION_RE = re.compile(r"(?:\b[A-Z]|\bJr|\bSr|\bSt|\bvs|\bNo)$")


def _spans(text: str, delimiters: str) -> List[Tuple[int, int]]:
    """Split at delimiters outside parentheses. A '.' only ends a clause when it is
    not a decimal point or an initial/abbreviation ("C.J. Stroud", "vs.") and is
    followed by whitespace or the end of the text."""
    spans, start, depth = [], 0, 0
    for i, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and ch in delimiters:
            if ch == "." and (not (i + 1 == len(text) or text[i + 1].isspace())
                              or _ABBREVIATION_RE.search(text, 0, i)):
                continue
            spans.append((start, i))
            start = i + 1
    spans.append((start, len(text)))
    return spans


def _span_at(spans: List[Tuple[int, int]], pos: int) -> Tuple[int, int]:
    return next((s for s in spans if s[0] <= pos <= s[1]), (0, 0))


_WINDOW_RE = re.compile(r"\bWeeks?\s+\d+(?:\s*[–-]\s*\d+)?\b")
_PROVIDERS = {"sumer": "Sumer", "sharp": "Sharp", "nflverse": "nflverse",
              "nflfastr": "nflverse (nflfastR)", "ftn": "FTN", "pfr": "PFR"}
_PROVIDER_RE = re.compile(r"\b(Sumer|Sharp|nflverse|nflfastR|FTN|PFR)\b")
_DOMAIN_PROVIDERS = (("sumersports.com", "Sumer"), ("sharpfootballanalysis.com", "Sharp"),
                     ("github.com/nflverse", "nflverse"), ("pro-football-reference.com", "PFR"),
                     ("nfl.com", "NFL"))


def _nearest(regex: re.Pattern, text: str, start: int, end: int, pos: int) -> Optional[str]:
    """The match closest before pos within [start, end), else the first after it."""
    before = [m for m in regex.finditer(text, start, pos)]
    if before:
        return before[-1].group(0)
    after = regex.search(text, pos, end)
    return after.group(0) if after else None


def _link_provider(sources: List[SourceLink]) -> Optional[str]:
    found = {name for s in sources for domain, name in _DOMAIN_PROVIDERS if domain in s.target}
    return found.pop() if len(found) == 1 else None


# --------------------------------------------------------------------------- #
# Canonical metric keys
# --------------------------------------------------------------------------- #

# (section, regex searched in the cleaned context name, key). First match wins.
_KEY_RULES = [
    (1, r"\bproe\b", "proe_pct_points"),
    (1, r"tempo", "neutral_tempo_seconds"),
    (1, r"motion", "motion_rate"),
    (1, r"play action", "play_action_rate"),
    (1, r"front", "defensive_front"),
    (1, r"four-man rush", "four_man_rush_rate"),
    (1, r"blitz", "blitz_rate"),
    (1, r"^man$", "man_rate"),
    (1, r"^zone$", "zone_rate"),
    (2, r"^epa/play$", "off_epa_play"),
    (2, r"^epa/pass$", "off_epa_pass"),
    (2, r"^epa/rush$", "off_epa_rush"),
    (2, r"success", "off_success_rate"),
    (2, r"no-blitz pressure allowed", "off_no_blitz_pressure_allowed"),
    (2, r"pressure allowed", "off_pressure_allowed"),
    (2, r"stuff allowed", "off_stuff_allowed"),
    (2, r"ybc created", "off_ybc_created"),
    (3, r"^epa/play$", "def_epa_play_allowed"),
    (3, r"^epa/pass allowed$", "def_epa_pass_allowed"),
    (3, r"^epa/rush allowed$", "def_epa_rush_allowed"),
    (3, r"success allowed", "def_success_rate_allowed"),
    (3, r"no-blitz pressure", "def_no_blitz_pressure_rate"),
    (3, r"pressure generated", "def_pressure_rate"),
    (3, r"stuff rate", "def_stuff_rate"),
    (3, r"ybc allowed", "def_ybc_allowed"),
]
_PREV_GAME_UNITS = {"EPA/play": "prev_game_epa_play", "EPA/dropback": "prev_game_epa_dropback",
                    "EPA/designed run": "prev_game_epa_designed_run"}
_NAME_NOISE_RE = re.compile(r"\b(?:historical|cumulative)\b|" + _WINDOW_RE.pattern + "|" + _PROVIDER_RE.pattern,
                            re.IGNORECASE)


def _context_name(context: str) -> str:
    return clean_ws(_NAME_NOISE_RE.sub(" ", context)).lower()


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def canonical_key(section: Optional[int], label: str, context: str, unit: Optional[str]) -> Optional[str]:
    name = _context_name(context)
    low_label = label.lower()
    if section == 0 and "previous matchup" in low_label and unit in _PREV_GAME_UNITS:
        return _PREV_GAME_UNITS[unit]
    if section == 1 and "personnel" in low_label and re.fullmatch(r"\d{2}\*?", name):
        return "personnel_" + name.rstrip("*")
    if section == 2 and unit == "EPA/QB play" and context:
        return "qb_epa_per_play:" + _slug(context)
    if section == 4 and "dropback denominator" in low_label:
        return "team_dropbacks"
    for sec, pattern, key in _KEY_RULES:
        if sec == section and re.search(pattern, name):
            return key
    return None


# --------------------------------------------------------------------------- #
# Bold-token parsing
# --------------------------------------------------------------------------- #

_TOKEN_RE = re.compile(
    r"^(?P<num>[-+]?\d+(?:\.\d+)?)\s*(?P<pct>%)?\s*(?P<unit>[^()\d]*?)\s*"
    r"(?:\((?P<rank>(?:T-)?\d+/\d+)\))?$"
)
_CATEGORY_RE = re.compile(r"^\d+-\d+(?:-\d+)?$")
_RANK_TOKEN_RE = re.compile(r"^(?:T-)?\d+\s*/\s*\d+$")
_COUNT_UNIT_RE = re.compile(
    r"\b(plays?|carries|carry|routes?|attempts?|blitzes|blitz|dropbacks?|"
    r"targets?|drives?|snaps?|games?)\b",
    re.IGNORECASE,
)
_ASSUMED_RE = re.compile(r"\b(?:UNVERIFIED|estimated?|estimates|assum(?:ed|ption)|approx(?:imate(?:ly)?)?|"
                         r"projected|guess)\b|~", re.IGNORECASE)
_DERIVED_RE = re.compile(r"\b(?:derived|computed|calculated)\b", re.IGNORECASE)
_SAMPLE_RE = re.compile(r"(\d+)(?:\s*/\s*(\d+))?\s+([A-Za-z][A-Za-z -]*[A-Za-z])")


def _leading_paren(text: str) -> Optional[str]:
    """The balanced parenthetical at the start of text (after whitespace), if any."""
    s = text.lstrip()
    if not s.startswith("("):
        return None
    depth = 0
    for i, ch in enumerate(s):
        depth += ch == "("
        depth -= ch == ")"
        if depth == 0:
            return s[: i + 1]
    return None


def _extract_context(prefix: str, fallback: str) -> str:
    """The name of a value: its clause text, minus earlier bold tokens and fillers."""
    chunk = clean_ws(_BOLD_RE.sub(" ", prefix)).rstrip(":(").strip()
    prev = None
    while chunk and chunk != prev:
        prev = chunk
        chunk = clean_ws(_LEADING_FILLER_RE.sub("", chunk))
    return chunk or fallback


def _classify_bold(token: str, context: str, section_title: str
                   ) -> Tuple[Optional[Metric], Optional[UnverifiedTag]]:
    """Turn one bold token into a Metric and/or an UnverifiedTag (no key or provenance).

    Pure-emphasis tokens (e.g. ``Conditional:``, ``Unclassified.``) return (None, None).
    """
    raw = token.strip()
    if not raw or raw.endswith(":"):
        return None, None
    ctx = context or "(unspecified)"

    # UNVERIFIED marker (may carry a qualifier: "UNVERIFIED for pricing").
    if raw.upper().startswith("UNVERIFIED"):
        qualifier = raw[len("UNVERIFIED"):].strip(" .") or None
        tag = UnverifiedTag(section=section_title, field=ctx, qualifier=qualifier, raw=raw)
        return Metric(context=ctx, raw=raw, kind="unverified", status="unverified"), tag

    # Non-numeric emphasis with no digits (e.g. "Unclassified.") — not a metric.
    if not any(ch.isdigit() for ch in raw):
        return None, None

    norm = normalize_text(raw).rstrip(" .")
    if _CATEGORY_RE.match(norm):
        return Metric(context=ctx, raw=raw, kind="category", category=norm), None
    if _RANK_TOKEN_RE.match(norm):
        return Metric(context=ctx, raw=raw, kind="rank", rank=re.sub(r"\s+", "", norm)), None
    m = _TOKEN_RE.match(norm)
    if not m:
        return Metric(context=ctx, raw=raw, kind="text",
                      warnings=["bold token does not fit the value [unit] [(rank)] grammar; kept as text"]), None
    unit = clean_ws(m.group("unit")) or None
    if m.group("pct"):
        kind, unit = "percentage", "%" if unit is None else "% " + unit
    elif unit and "EPA" in unit:
        kind = "epa"
    elif unit and _COUNT_UNIT_RE.search(unit):
        kind = "count"
    else:
        kind = "number"
    return Metric(context=ctx, raw=raw, value=float(m.group("num")), unit=unit, kind=kind,
                  rank=m.group("rank")), None


def parse_bold_tokens(body: str, section_title: str, default_context: str,
                      section_number: Optional[int] = None, label: str = "",
                      sources: Optional[List[SourceLink]] = None
                      ) -> Tuple[List[Metric], List[UnverifiedTag]]:
    """Extract every metric / UNVERIFIED tag from a bullet body (links already reduced to labels)."""
    metrics: List[Metric] = []
    tags: List[UnverifiedTag] = []
    sources = sources or []
    masked = _mask_bold(body)
    clauses = _spans(masked, "|;,.")
    sentences = _spans(masked, ".")
    matches = list(_BOLD_RE.finditer(body))
    link_provider = _link_provider(sources)
    refs = [s.target for s in sources]
    for i, match in enumerate(matches):
        c_start, c_end = _span_at(clauses, match.start())
        prev_end = matches[i - 1].end() if i else 0
        context = _extract_context(body[max(c_start, prev_end):match.start()], "")
        metric, tag = _classify_bold(match.group(1), context or default_context, section_title)
        if tag is not None:
            tags.append(tag)
        if metric is None:
            continue
        if not context and metric.unit:
            metric.context = metric.unit
        next_bold = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        trailing = body[match.end():min(c_end, next_bold)]
        qualifier = _leading_paren(trailing)
        if qualifier:
            metric.qualifier = clean_ws(qualifier)
            sample = _SAMPLE_RE.search(qualifier)
            if sample:
                metric.sample_size = int(sample.group(2) or sample.group(1))
                metric.sample_unit = sample.group(3).strip()
        if metric.value is not None:
            words = clean_ws(trailing)
            if _ASSUMED_RE.search(words):
                metric.status = "assumed"
                metric.warnings.append(f"value qualified as unverified/estimated: {words}")
                if "UNVERIFIED" in words.upper():
                    tags.append(UnverifiedTag(section=section_title, field=metric.context,
                                              qualifier=words, raw=metric.raw))
            elif _DERIVED_RE.search(words):
                metric.status = "derived"
        s_start, s_end = _span_at(sentences, match.start())
        metric.window = _nearest(_WINDOW_RE, body, s_start, s_end, match.start())
        if metric.window is None:  # a window that opens the next sentence ("Weeks 1–4, ...")
            nxt = _WINDOW_RE.match(body[s_end + 1:].lstrip()) if s_end < len(body) else None
            metric.window = nxt.group(0) if nxt else None
        if metric.window is None:  # a section scoped to one week, e.g. "Audit (Week 4)"
            titled = _WINDOW_RE.findall(section_title)
            metric.window = titled[0] if len(titled) == 1 else None
        mention = _nearest(_PROVIDER_RE, body, s_start, s_end, match.start())
        metric.provider = _PROVIDERS[mention.lower()] if mention else link_provider
        metric.key = canonical_key(section_number, label, metric.context, metric.unit)
        if metric.key and "epa" in metric.key and metric.kind == "number":
            metric.kind = "epa"
        metric.source_refs = list(refs)
        if metric.key is None and metric.kind != "unverified":
            metric.warnings.append("no canonical key for this context")
        metrics.append(metric)
    return metrics, tags


# --------------------------------------------------------------------------- #
# Reconciliation against the machine-readable evidence
# --------------------------------------------------------------------------- #

def _ev_rate(side, field):
    return lambda e: (e[side][field]["value"], e[side][field]["rank"])


def _ev_sharp(table, index):
    return lambda e: (e["sharp"][table][index], None)


# key -> (evidence path label, getter returning (displayed value, rank or None)).
_EVIDENCE = {
    "off_epa_play": ("offense/epa_play", _ev_rate("offense", "epa_play")),
    "off_epa_pass": ("offense/epa_pass", _ev_rate("offense", "epa_pass")),
    "off_epa_rush": ("offense/epa_rush", _ev_rate("offense", "epa_rush")),
    "off_success_rate": ("offense/success", _ev_rate("offense", "success")),
    "def_epa_play_allowed": ("defense/epa_play", _ev_rate("defense", "epa_play")),
    "def_epa_pass_allowed": ("defense/epa_pass", _ev_rate("defense", "epa_pass")),
    "def_epa_rush_allowed": ("defense/epa_rush", _ev_rate("defense", "epa_rush")),
    "def_success_rate_allowed": ("defense/success", _ev_rate("defense", "success")),
    "personnel_11": ("personnel/11", lambda e: (e["personnel"].get("11"), None)),
    "personnel_12": ("personnel/12", lambda e: (e["personnel"].get("12"), None)),
    "personnel_13": ("personnel/13", lambda e: (e["personnel"].get("13"), None)),
    "proe_pct_points": ("proe", lambda e: (e["proe"], None)),
    "neutral_tempo_seconds": ("tempo", lambda e: (e["tempo"], None)),
    "four_man_rush_rate": ("four_man/rate", lambda e: (e["four_man"]["rate"], None)),
    "team_dropbacks": ("dropbacks", lambda e: (e["dropbacks"], None)),
    "prev_game_epa_play": ("week4/epa_play", lambda e: (e["week4"]["epa_play"], None)),
    "prev_game_epa_dropback": ("week4/pass_epa", lambda e: (e["week4"]["pass_epa"], None)),
    "prev_game_epa_designed_run": ("week4/run_epa", lambda e: (e["week4"]["run_epa"], None)),
    "motion_rate": ("sharp/offensive-tendencies/0", _ev_sharp("offensive-tendencies", 0)),
    "play_action_rate": ("sharp/offensive-tendencies/1", _ev_sharp("offensive-tendencies", 1)),
    "blitz_rate": ("sharp/defensive-tendencies/0", _ev_sharp("defensive-tendencies", 0)),
    "man_rate": ("sharp/coverage/0", _ev_sharp("coverage", 0)),
    "zone_rate": ("sharp/coverage/1", _ev_sharp("coverage", 1)),
    "off_pressure_allowed": ("sharp/offensive-line/0", _ev_sharp("offensive-line", 0)),
    "off_no_blitz_pressure_allowed": ("sharp/offensive-line/1", _ev_sharp("offensive-line", 1)),
    "off_ybc_created": ("sharp/offensive-line/3", _ev_sharp("offensive-line", 3)),
    "off_stuff_allowed": ("sharp/offensive-line/4", _ev_sharp("offensive-line", 4)),
    "def_pressure_rate": ("sharp/defensive-line/0", _ev_sharp("defensive-line", 0)),
    "def_no_blitz_pressure_rate": ("sharp/defensive-line/1", _ev_sharp("defensive-line", 1)),
    "def_ybc_allowed": ("sharp/defensive-line/2", _ev_sharp("defensive-line", 2)),
    "def_stuff_rate": ("sharp/defensive-line/3", _ev_sharp("defensive-line", 3)),
}


@functools.lru_cache(maxsize=8)
def _load_evidence(path: str, mtime: float) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _decimals(raw: str) -> int:
    m = re.search(r"\d+(?:\.(\d+))?", raw)
    return len(m.group(1) or "") if m else 0


def reconcile(metrics: List[Metric], evidence: dict, evidence_ref: str) -> None:
    """Mark parsed metrics that match the evidence record as source_supported.

    A value matches when it equals the evidence value at the precision the profile
    displays; a stated rank must match exactly. A mismatch keeps the metric
    ``parsed`` and records a warning.
    """
    for m in metrics:
        if m.value is None or m.status != "parsed":
            continue
        if m.key and m.key.startswith("qb_epa_per_play:"):
            slug = m.key.split(":", 1)[1]
            index = next((i for i, q in enumerate(evidence.get("quarterbacks", []))
                          if q.get("sumer") and _slug(q["sumer"]["name"]) == slug), None)
            if index is None:
                m.warnings.append("no Sumer QB evidence row for this passer")
                continue
            path = f"quarterbacks/{index}/sumer/cells/3"
            getter = (lambda e, i=index: (e["quarterbacks"][i]["sumer"]["cells"][3], None))
        elif m.key in _EVIDENCE:
            path, getter = _EVIDENCE[m.key]
        else:
            continue
        try:
            expected, rank = getter(evidence)
            expected = float(str(expected).rstrip("%"))
        except (KeyError, IndexError, TypeError, ValueError):
            m.warnings.append(f"no usable evidence value at {path}")
            continue
        tolerance = 0.5 * 10 ** -_decimals(normalize_text(m.raw)) + 1e-9
        if abs(m.value - expected) <= tolerance and (m.rank is None or rank is None or m.rank == rank):
            m.status = "source_supported"
            m.source_refs.append(f"{evidence_ref}#{path}")
        else:
            m.warnings.append(f"does not match evidence {path} (expected {expected}, rank {rank})")


# --------------------------------------------------------------------------- #
# Structural parsing
# --------------------------------------------------------------------------- #

def split_header_and_sections(text: str) -> Tuple[str, str, List[Tuple[Optional[int], str, str]]]:
    """Return (h2_title, header_block, [(number, title, body), ...])."""
    lines = text.splitlines()

    h2_title = ""
    for line in lines:
        if line.startswith("## ") and not line.startswith("### "):
            h2_title = line[3:].strip()
            break

    # Everything up to the first '### ' is the header block.
    section_starts = [i for i, ln in enumerate(lines) if _SECTION_RE.match(ln)]
    header_end = section_starts[0] if section_starts else len(lines)
    header_block = "\n".join(lines[:header_end])

    sections: List[Tuple[Optional[int], str, str]] = []
    for idx, start in enumerate(section_starts):
        end = section_starts[idx + 1] if idx + 1 < len(section_starts) else len(lines)
        m = _SECTION_RE.match(lines[start])
        number = int(m.group(1)) if m and m.group(1) else None
        title = m.group(2).strip() if m else lines[start].strip()
        body = "\n".join(lines[start + 1: end])
        sections.append((number, title, body))
    return h2_title, header_block, sections


def parse_bullet(raw_line: str, section_title: str, section_number: Optional[int] = None) -> Bullet:
    """Parse one bullet's text (without the leading '- ')."""
    stripped = raw_line.strip()
    label_match = _LABEL_RE.match(stripped)
    if label_match:
        label = clean_ws(label_match.group(1))
        remainder = label_match.group(2)
    else:
        label = "(unlabeled)"
        remainder = stripped

    sources = extract_links(remainder)
    body = normalize_text(link_labels(remainder))
    metrics, tags = parse_bold_tokens(body, section_title, default_context=label,
                                      section_number=section_number, label=label, sources=sources)
    return Bullet(label=label, text=clean_ws(body), raw=stripped, sources=sources,
                  metrics=metrics, unverified=tags)


def parse_section_body(number: Optional[int], title: str, body: str
                       ) -> Tuple[ProfileSection, List[str]]:
    """Parse a section into a ProfileSection; also return raw markdown table lines."""
    bullets: List[Bullet] = []
    table_lines: List[str] = []
    loose: List[str] = []

    for raw in body.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        if stripped.startswith("- "):
            bullets.append(parse_bullet(stripped[2:], title, number))
        elif stripped.startswith("|"):
            table_lines.append(stripped)
        else:
            loose.append(stripped)

    # Any loose prose in the section still gets scanned for stray bold metrics.
    if loose:
        joined = " ".join(loose)
        sources = extract_links(joined)
        note_body = normalize_text(link_labels(joined))
        metrics, tags = parse_bold_tokens(note_body, title, default_context="(note)",
                                          section_number=number, label="(note)", sources=sources)
        if metrics or tags:
            bullets.append(Bullet(label="(note)", text=clean_ws(note_body), raw=joined,
                                  sources=sources, metrics=metrics, unverified=tags))

    return ProfileSection(number=number, title=title, bullets=bullets), table_lines


# --------------------------------------------------------------------------- #
# Targeted extractors (typed structures on top of the generic metrics)
# --------------------------------------------------------------------------- #

_PERSONNEL_RE = re.compile(r"\b(\d{2})\**\s*(?:personnel\s*)?:?\s*(?:\*\*)?\s*([\d.]+)\s*%")
_PERSONNEL_STAR_RE = re.compile(r"\*\*\s*([\d.]+)\s*%[^*]*separately coded\s*(\d{2}\\?\*)")
_PERSONNEL_DENOM_RE = re.compile(r"(\d+)[\w\s-]*?charted plays")


def extract_personnel(sections_raw: List[Tuple[Optional[int], str, str]]
                      ) -> Tuple[List[PersonnelGrouping], Optional[int]]:
    """Pull offensive personnel package rates from section 1."""
    groupings: List[PersonnelGrouping] = []
    denom: Optional[int] = None
    for _number, title, body in sections_raw:
        if "Identity" not in title and "Scheme" not in title:
            continue
        for raw in body.splitlines():
            if "personnel" not in raw.lower():
                continue
            text = normalize_text(raw)
            seen = set()
            for pkg, rate in _PERSONNEL_RE.findall(text):
                if pkg not in seen:
                    seen.add(pkg)
                    groupings.append(PersonnelGrouping(package=pkg, rate_pct=float(rate)))
            for rate, pkg in _PERSONNEL_STAR_RE.findall(text):
                pkg = pkg.replace("\\", "")
                if pkg not in seen:
                    seen.add(pkg)
                    groupings.append(PersonnelGrouping(package=pkg, rate_pct=float(rate)))
            dm = _PERSONNEL_DENOM_RE.search(text)
            if dm:
                denom = int(dm.group(1))
    return groupings, denom


_INLINE_WEAPON_RE = re.compile(
    r"([A-Z][A-Za-z.'’-]+)\s+(" + _NUM + r")%\s*/\s*(" + _NUM + r")%\s*/\s*(" + _NUM + r")"
)
_ROUTES_RESPECTIVELY_RE = re.compile(r"respectively\s*\*\*\s*([0-9/\s]+?)\s*\*\*")

# Exact normalized header -> WeaponUsage field. Unknown headers stay in raw_row with a warning.
_WEAPON_HEADERS = {
    "player": "player",
    "pos": "position",
    "position": "position",
    "target share": "target_share_pct",
    "air-yard share": "air_yard_share_pct",
    "air yard share": "air_yard_share_pct",
    "route share": "route_share_pct",
    "routes": "route_count",
    "sample routes for yprr": "route_count",
    "yprr": "yprr",
    "explosive receptions (20+)": "explosive_receptions",
    "explosive (20+)": "explosive_receptions",
    "status / role note": "status_note",
    "notes": "status_note",
    "receiving yards (box score)": "receiving_yards",
    "receiving yards (recap)": "receiving_yards",
}
_INT_FIELDS = ("route_count", "explosive_receptions")
_CELL_RE = re.compile(r"^(?P<num>[-+]?\d+(?:\.\d+)?)\s*(?P<pct>%)?\s*(?P<note>\(.*\)|[A-Za-z][\w\s-]*)?$")
_PROVIDER_ROUTES_RE = re.compile(r"\b(\d+)\s+provider routes\b")


def _header_key(cell: str) -> str:
    return clean_ws(cell.replace("*", "")).lower()


def _parse_cell(field: str, cell: str, weapon: dict) -> None:
    """Set one numeric field from a table cell, recording UNVERIFIED and annotations."""
    text = clean_ws(normalize_text(cell).replace("*", ""))
    if not text:
        return
    if text.upper().startswith("UNVERIFIED"):
        weapon["unverified_fields"].append(field)
        return
    m = _CELL_RE.match(text)
    if not m:
        weapon["warnings"].append(f"{field}: unparsed cell {text!r}")
        return
    value = float(m.group("num"))
    if field in _INT_FIELDS:
        if not value.is_integer():
            weapon["warnings"].append(f"{field}: non-integer count {text!r}")
            return
        value = int(value)
    weapon[field] = value
    if m.group("note"):
        weapon["cell_notes"][field] = m.group("note").strip()


def extract_weapons_from_table(table_lines: List[str]) -> List[WeaponUsage]:
    """Parse a markdown pipe table of pass-catcher / back usage by exact header."""
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in table_lines]
    if len(rows) < 2:
        return []
    headers = [_header_key(h) for h in rows[0]]
    fields = [_WEAPON_HEADERS.get(h) for h in headers]
    if "player" not in fields:
        return []
    unknown = [rows[0][i] for i, f in enumerate(fields) if f is None]

    weapons: List[WeaponUsage] = []
    for cells in rows[1:]:
        # Skip the |---|---| separator row.
        if all(set(c) <= set("-: ") for c in cells) or not any(cells):
            continue
        raw_row = {rows[0][i]: cells[i] for i in range(min(len(cells), len(rows[0])))}
        w: dict = {"unverified_fields": [], "warnings": [], "cell_notes": {}, "flags": [],
                   "raw_row": raw_row}
        if unknown:
            w["warnings"].append(f"unrecognised columns kept in raw_row: {unknown}")
        for field, cell in zip(fields, cells):
            if field is None:
                continue
            if field == "player":
                w["player"] = clean_ws(link_labels(cell))
            elif field == "position":
                w["position"] = clean_ws(cell) or None
            elif field == "status_note":
                w["status_note"] = clean_ws(cell) or None
            else:
                _parse_cell(field, cell, w)
        if not w.get("player"):
            continue
        pos = re.search(r"\((WR|TE|RB|FB|QB)\)\s*$", w["player"])
        if pos and not w.get("position"):
            w["position"] = pos.group(1)
        note = w.get("status_note") or ""
        w["flags"] = [clean_ws(part) for part in note.split(";") if clean_ws(part)]
        if "route_count" not in w and "route_count" not in w["unverified_fields"]:
            counts = _PROVIDER_ROUTES_RE.findall(note)
            if len(counts) == 1:
                w["route_count"] = int(counts[0])
                w["route_count_basis"] = "provider routes (status note)"
            elif len(counts) > 1:
                w["warnings"].append(f"ambiguous provider route counts in note: {counts}")
        elif "route_count" in w:
            w["route_count_basis"] = next(rows[0][i] for i, f in enumerate(fields) if f == "route_count")
        weapons.append(WeaponUsage(**w))
    return weapons


def extract_weapons_inline(section_body: str) -> List[WeaponUsage]:
    """Parse the inline 'Name X% / Y% / Z' weapons format (no pipe table)."""
    text = normalize_text(section_body)
    weapons: List[WeaponUsage] = []
    for name, tgt, air, yprr in _INLINE_WEAPON_RE.findall(text):
        weapons.append(WeaponUsage(
            player=name,
            target_share_pct=float(tgt),
            air_yard_share_pct=float(air),
            yprr=float(yprr),
        ))

    # Route denominators are listed separately: "respectively **28 / 27 / 25 / 15 / 22**".
    rm = _ROUTES_RESPECTIVELY_RE.search(text)
    if rm:
        routes = [int(n) for n in re.findall(r"\d+", rm.group(1))]
        if len(routes) == len(weapons):
            for w, r in zip(weapons, routes):
                w.route_count = r
                w.route_count_basis = "route denominators listed 'respectively'"
    return weapons


def extract_weapons(sections_raw: List[Tuple[Optional[int], str, str]],
                    table_map: Dict[int, List[str]]) -> List[WeaponUsage]:
    for i, (_number, title, body) in enumerate(sections_raw):
        if "Personnel" not in title and "Star" not in title:
            continue
        table_lines = table_map.get(i, [])
        if table_lines:
            return extract_weapons_from_table(table_lines)
        return extract_weapons_inline(body)
    return []


_QB_NAME_RE = re.compile(
    r"([A-Z][A-Za-z.'’-]+(?:\s+[A-Z][A-Za-z.'’-]+){1,3})\s+(?:first|is listed first)"
)
_QB_BACKUP_RE = re.compile(
    r",\s*([A-Z][A-Za-z.'’-]+(?:\s+[A-Z][A-Za-z.'’-]+){0,3})\s+second"
)


def _search_num(patterns: List[str], text: str) -> Optional[float]:
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return float(m.group(1))
    return None


def extract_quarterback(sections_raw: List[Tuple[Optional[int], str, str]]
                        ) -> Optional[QBProfile]:
    availability = None
    passers = []
    for number, _title, body in sections_raw:
        for raw in body.splitlines():
            if number == 4 and "**Quarterback Availability:**" in raw:
                availability = clean_ws(strip_links(raw.split("**Quarterback Availability:**", 1)[1]))
            if number != 2 or "**Passing Vector:**" not in raw:
                continue
            text = normalize_text(strip_links(raw.split("**Passing Vector:**", 1)[1])).replace("**", "")
            # Each player's row ends at a semicolon or the provider-use note.
            text = text.split("Listed in descending", 1)[0]
            for row in text.split(";"):
                match = re.match(r"\s*([^:]+):\s*(.+)", row)
                if not match:
                    continue
                name, metrics = match.groups()
                epa = _search_num([
                    r"(" + _NUM + r")\s*EPA/QB play",
                    r"EPA/(?:QB play|play)\s*(" + _NUM + r")",
                ], metrics)
                plays = _search_num([r"(\d+)\s*(?:(?:cumulative|provider)\s+)?QB plays"], metrics)
                passers.append(QBPassingMetrics(
                    name=clean_ws(name), epa_per_play=epa,
                    note=clean_ws(metrics) if epa is None and plays is None else None,
                    qb_plays=int(plays) if plays is not None else None,
                    completion_pct=_search_num([r"completion\s*(" + _NUM + r")%"], metrics),
                    adot=_search_num([r"aDOT\s*(" + _NUM + r")"], metrics),
                    time_to_throw_seconds=_search_num([r"(?:TTT|time to throw)\s*(" + _NUM + r")\s*s"], metrics),
                    scramble_rate_pct=_search_num([r"scramble(?: rate)?\s*(" + _NUM + r")%"], metrics),
                ))
    if passers:
        return QBProfile(**passers[0].model_dump(),
                         depth_chart=[p.name for p in passers if p.name],
                         backups=passers[1:], availability=availability)

    # Retain support for the original section-4 profile format.
    for _number, title, body in sections_raw:
        if "Personnel" not in title and "Star" not in title:
            continue
        for raw in body.splitlines():
            if "**Quarterback Profile:**" not in raw:
                continue
            text = normalize_text(strip_links(raw))
            name_m = _QB_NAME_RE.search(text)
            backup_m = _QB_BACKUP_RE.search(text)
            depth = []
            if name_m:
                depth.append(clean_ws(name_m.group(1)))
            if backup_m:
                depth.append(clean_ws(backup_m.group(1)))

            epa = _search_num([
                r"\*\*\s*(" + _NUM + r")\s*QB EPA/play\s*\*\*",
                r"EPA/play\s*\*\*\s*(" + _NUM + r")\s*\*\*",
            ], text)
            qb_plays = _search_num([r"\*\*\s*(\d+)\s*QB plays\s*\*\*"], text)
            scramble = _search_num([
                r"\*\*\s*([\d.]+)\s*%\s*scramble rate\s*\*\*",
                r"scramble rate\s*\*\*\s*([\d.]+)\s*%\s*\*\*",
            ], text)
            completion = _search_num([r"\*\*\s*([\d.]+)\s*%\s*completions?\s*\*\*"], text)

            return QBProfile(
                name=clean_ws(name_m.group(1)) if name_m else None,
                depth_chart=depth,
                epa_per_play=epa,
                qb_plays=int(qb_plays) if qb_plays is not None else None,
                scramble_rate_pct=scramble,
                completion_pct=completion,
                availability=availability,
            )
    return None


# --------------------------------------------------------------------------- #
# Header / snapshot parsing
# --------------------------------------------------------------------------- #

_SNAPSHOT_RE = re.compile(r"\*\*Snapshot:\*\*\s*(.+)")
_MEASURE_RE = re.compile(r"\*\*Measurement rules:\*\*\s*(.+)")
_PROVIDER_TS_RE = re.compile(r"\*\*Provider Data Timestamps:\*\*\s*(.+)")
_WEEK_RE = re.compile(r"Week\s+(\d+)\s+(at|versus|vs\.?)\s+(.+?)(?=;|\s+only\b|$)", re.IGNORECASE)
_NEXT_RE = re.compile(r"\*\*Next Opponent:\*\*\s*(.+)")
_SEASON_RE = re.compile(r"\b(20\d{2})\b")
_UPDATED_RE = re.compile(r"Updated\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})\s+UTC")
_WINDOW_LINE_RE = re.compile(r"Sample Window:\**\s*(.+?)\s*\(")


def _header_line(header_block: str, regex: re.Pattern) -> Optional[str]:
    for para in header_block.split("\n"):
        m = regex.search(para)
        if m:
            return clean_ws(strip_links(m.group(1)))
    return None


def parse_snapshot(header_block: str, fallback_season: Optional[int]
                   ) -> Tuple[SnapshotMeta, int]:
    snapshot_line = _header_line(header_block, _SNAPSHOT_RE)
    measurement_line = _header_line(header_block, _MEASURE_RE)
    next_line = _header_line(header_block, _NEXT_RE)

    week = None
    opponent = None
    sample = None
    search_src = (next_line or snapshot_line or header_block).replace("**", "")
    bye_match = re.search(r"Week\s+(\d+)\s+\(?BYE\b", search_src, re.IGNORECASE)
    is_home = None
    venue = None
    wm = _WEEK_RE.search(normalize_text(search_src))
    if wm:
        week = int(wm.group(1))
        opponent = clean_ws(wm.group(3)).rstrip(".")
        is_home = wm.group(2).lower() != "at"
        sample = clean_ws(wm.group(0))
    if next_line:
        parts = next_line.split(";")
        if len(parts) >= 3:
            venue = clean_ws(parts[2]).rstrip(" .")

    season = fallback_season
    sm = _SEASON_RE.search(snapshot_line or header_block or "")
    if sm:
        season = int(sm.group(1))
    if season is None:
        raise ValueError("could not determine season from profile or path")

    updated_at = None
    um = _UPDATED_RE.search(snapshot_line or "")
    if um:
        updated_at = datetime.fromisoformat(f"{um.group(1)}T{um.group(2)}:00+00:00").isoformat()
    window = _WINDOW_LINE_RE.search((snapshot_line or "").replace("**", ""))
    header_sources = extract_links(header_block)
    evidence = next((s.target for s in header_sources if "machine-readable evidence" in s.label.lower()), None)

    meta = SnapshotMeta(
        snapshot_line=snapshot_line,
        updated_at=updated_at,
        sample_window=clean_ws(window.group(1)) if window else None,
        measurement_line=measurement_line,
        provider_timestamps_line=_header_line(header_block, _PROVIDER_TS_RE),
        week=week,
        opponent=opponent,
        sample=sample,
        next_opponent_line=next_line,
        venue=venue,
        is_home=is_home,
        neutral_site="neutral site" in search_src.lower(),
        is_bye=bye_match is not None,
        bye_week=int(bye_match.group(1)) if bye_match else None,
        header_sources=header_sources,
        evidence_file=evidence,
    )
    return meta, season


# --------------------------------------------------------------------------- #
# Top-level conversion
# --------------------------------------------------------------------------- #

def convert(md_path: Path, link_root: Optional[Path] = None) -> TeamProfile:
    """Convert one profile. Relative links (the evidence file) resolve against link_root,
    which defaults to the profile's own directory; a staged copy passes the active one."""
    md_path = Path(md_path)
    text = normalize_text(md_path.read_text(encoding="utf-8"))

    h2_title, header_block, sections_raw = split_header_and_sections(text)

    # Title is "<Team> — Tactical & Metric Profile"; tolerate em/en/hyphen dashes.
    team = re.split(r"\s+[—–-]\s+", h2_title)[0].strip()
    if not team:
        team = md_path.stem.replace("-", " ").title()

    fallback_season = None
    ssm = _SEASON_RE.search(md_path.parent.name)
    if ssm:
        fallback_season = int(ssm.group(1))

    snapshot, season = parse_snapshot(header_block, fallback_season)

    # Parse each section, keeping any table lines keyed by section index.
    sections: List[ProfileSection] = []
    table_map: Dict[int, List[str]] = {}
    for i, (number, title, body) in enumerate(sections_raw):
        section, table_lines = parse_section_body(number, title, body)
        sections.append(section)
        if table_lines:
            table_map[i] = table_lines

    personnel_groupings, personnel_denom = extract_personnel(sections_raw)
    weapons = extract_weapons(sections_raw, table_map)
    quarterback = extract_quarterback(sections_raw)

    all_metrics: List[Metric] = []
    all_unverified: List[UnverifiedTag] = []
    for section in sections:
        for bullet in section.bullets:
            all_metrics.extend(bullet.metrics)
            all_unverified.extend(bullet.unverified)

    if snapshot.evidence_file:
        evidence_path = (Path(link_root or md_path.parent) / snapshot.evidence_file).resolve()
        if evidence_path.exists():
            data = _load_evidence(str(evidence_path), evidence_path.stat().st_mtime)
            if md_path.stem in data:
                reconcile(all_metrics, data[md_path.stem], snapshot.evidence_file)

    counts = {
        "sections": len(sections),
        "bullets": sum(len(s.bullets) for s in sections),
        "metrics": len(all_metrics),
        "metrics_keyed": sum(1 for m in all_metrics if m.key),
        "metric_warnings": sum(len(m.warnings) for m in all_metrics),
        "unverified": len(all_unverified),
        "personnel_groupings": len(personnel_groupings),
        "weapons": len(weapons),
    }
    for status in ("parsed", "source_supported", "derived", "assumed", "unverified"):
        counts[f"metrics_{status}"] = sum(1 for m in all_metrics if m.status == status)

    profile = TeamProfile(
        team=team,
        season=season,
        source_file=md_path.name,
        source_sha256=_sha256(md_path),
        converter_version=CONVERTER_VERSION,
        snapshot=snapshot,
        personnel_groupings=personnel_groupings,
        personnel_play_denominator=personnel_denom,
        weapons=weapons,
        quarterback=quarterback,
        sections=sections,
        metrics=all_metrics,
        unverified=all_unverified,
        counts=counts,
    )

    # Round-trip through the validator so the emitted object is guaranteed valid.
    return validate_profile(profile.model_dump(mode="json"))


class StaleProfileError(ValueError):
    """A profile JSON does not belong to the current Markdown or converter."""


def load_profile_json(md_path: Path, json_path: Optional[Path] = None) -> TeamProfile:
    """Load the JSON for a Markdown profile, refusing one that is stale.

    The JSON must record the SHA-256 of the current Markdown and the current
    converter version; otherwise reconvert rather than price from it.
    """
    md_path = Path(md_path)
    json_path = Path(json_path) if json_path else md_path.with_suffix(".json")
    profile = validate_profile(json.loads(json_path.read_text(encoding="utf-8")))
    if profile.source_sha256 != _sha256(md_path):
        raise StaleProfileError(f"{json_path.name} was built from a different {md_path.name}; reconvert")
    if profile.converter_version != CONVERTER_VERSION:
        raise StaleProfileError(f"{json_path.name} was built by converter {profile.converter_version}, "
                                f"current is {CONVERTER_VERSION}; reconvert")
    return profile


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


PROFILE_STEM_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)+")


def is_profile(path: Path) -> bool:
    """Team profiles are lowercase slugs (``indianapolis-colts.md``); inventories such as
    ``CURRENT.md`` or ``README.md`` that share the folder are not profiles."""
    return path.suffix == ".md" and bool(PROFILE_STEM_RE.fullmatch(path.stem))


def default_inputs() -> List[Path]:
    base = Path(__file__).resolve().parent / "team_profiles" / "2026"
    return sorted(p for p in base.glob("*.md") if is_profile(p))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", type=Path,
                        help="Markdown profile(s) to convert (default: all active 2026 profiles).")
    parser.add_argument("--out-dir", type=Path, default=None,
                        help="Directory for the JSON output (default: alongside each source).")
    parser.add_argument("--combined", type=Path, default=None,
                        help="Also write all profiles into a single JSON array at this path.")
    parser.add_argument("--indent", type=int, default=2, help="JSON indent (default: 2).")
    args = parser.parse_args()

    inputs = args.files or default_inputs()

    combined: List[dict] = []
    failures = 0
    for md_path in inputs:
        out_dir = args.out_dir or md_path.parent
        out_path = out_dir / (md_path.stem + ".json")
        if not md_path.exists():
            print(f"SKIP  {md_path}  (not found)")
            failures += 1
            continue
        try:
            profile = convert(md_path)
        except Exception as exc:  # noqa: BLE001 - report and continue
            failures += 1
            print(f"FAIL  {md_path}\n      {type(exc).__name__}: {exc}")
            if out_path.exists():
                stale = out_path.with_name(out_path.name + ".stale")
                os.replace(out_path, stale)
                print(f"      moved the previous JSON aside: {stale.name}")
            continue

        data = profile.model_dump(mode="json")
        _atomic_write(out_path, json.dumps(data, indent=args.indent, ensure_ascii=False) + "\n")
        combined.append(data)
        c = profile.counts
        print(f"OK    {md_path.name} -> {out_path.name}  "
              f"[{profile.team}, {profile.season}] "
              f"{c['metrics']} metrics ({c['metrics_source_supported']} source-supported, "
              f"{c['metrics_parsed']} parsed only, {c['metrics_assumed']} assumed, "
              f"{c['unverified']} UNVERIFIED), {c['weapons']} weapons, "
              f"{c['personnel_groupings']} personnel groupings")

    if args.combined and combined:
        _atomic_write(args.combined, json.dumps(combined, indent=args.indent, ensure_ascii=False) + "\n")
        print(f"OK    combined -> {args.combined}  ({len(combined)} profiles)")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
