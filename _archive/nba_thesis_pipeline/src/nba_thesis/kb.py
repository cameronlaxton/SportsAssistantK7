"""Loads the shared betting-kb guardrails for Track B, and only Track B.

The knowledge base is shared with the NFL project, which runs Track A (the math-first
Quantitative Prediction Engine). This module is the boundary between the tracks:

* It reads the guardrail files listed in settings (KBA 02, 03, 07 by default) verbatim,
  so edits to the KB flow into every system prompt with no copy to keep in sync.
* It extracts the TRACK B and UNIVERSAL rule blocks from KBA 11 and drops TRACK A.
* It refuses to load Track A files (devig/simulation/Kelly material). If those reach the
  prompt, the model starts producing probabilities, which Track B forbids.

Missing files are a hard error: the guardrails are load-bearing, so the engine does not
run without them.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from nba_thesis.config import Settings

# Files the index describes as the Track A spine. Never loaded by this engine.
TRACK_A_FILES = frozenset({
    "01-edge-and-market-framework.md",
    "05-simulation-and-calibration-toolkit.md",
    "08-staking-and-bankroll.md",
    "sim_toolkit.py",
})

# Load-bearing for every Track B prompt; the engine refuses to run without them.
REQUIRED_FILES = frozenset({"07-reasoning-discipline-and-guardrails.md"})

_BLOCK_HEADER = re.compile(r"^===\s*(.+?)\s*===$")


class TrackIsolationError(ValueError):
    """A Track A file was configured for the Track B engine."""


class KnowledgeBaseError(FileNotFoundError):
    """A required shared KB file is missing or malformed."""


@dataclass(frozen=True)
class KBDocument:
    name: str
    text: str


@dataclass(frozen=True)
class SharedKB:
    documents: tuple[KBDocument, ...]
    track_b_rules: str

    def render(self) -> str:
        parts = [
            "## Operating rules (betting-kb KBA 11 - Track B + Universal)",
            self.track_b_rules.strip(),
        ]
        for doc in self.documents:
            parts += [f"## Shared knowledge base: {doc.name}", doc.text.strip()]
        return "\n\n".join(parts)

    @property
    def fingerprint(self) -> str:
        """Short hash recorded on each brief, so you can tell which KB revision produced it."""
        return hashlib.sha256(self.render().encode()).hexdigest()[:12]


def extract_track_b_rules(operating_guide_text: str) -> str:
    """Return the TRACK B and UNIVERSAL blocks from KBA 11's custom-instructions fence.

    Both blocks must sit inside the same fenced block; TRACK A (and any text before the first
    '=== ... ===' header) is dropped.
    """
    lines = operating_guide_text.splitlines()
    fences = [i for i, ln in enumerate(lines) if ln.strip().startswith("```")]
    for open_, close in zip(fences[::2], fences[1::2]):
        blocks: dict[str, list[str]] = {}
        current = None
        for ln in lines[open_ + 1:close]:
            header = _BLOCK_HEADER.match(ln.strip())
            if header:
                current = header.group(1).upper()
                blocks[current] = [ln]
            elif current:
                blocks[current].append(ln)
        track_b = next((k for k in blocks if k.startswith("TRACK B")), None)
        universal = next((k for k in blocks if k.startswith("UNIVERSAL")), None)
        if track_b or universal:
            if not (track_b and universal):
                raise KnowledgeBaseError("KBA 11's instruction fence needs both a '=== TRACK B ... ===' "
                                         "and a '=== UNIVERSAL ... ===' block")
            return "\n\n".join("\n".join(blocks[k]).strip() for k in (track_b, universal))
    raise KnowledgeBaseError("KBA 11 has no fenced '=== TRACK B ... ===' block; the dual-track rules are required")


def _check_bare_name(name: str) -> None:
    """KB entries are file names inside kb_root, so './08-...' cannot alias past TRACK_A_FILES."""
    if Path(name).name != name or name in ("", ".", ".."):
        raise TrackIsolationError(f"KB entries must be bare file names inside kb_root, got {name!r}")


def load_shared_kb(settings: Settings) -> SharedKB:
    for name in (*settings.kb_files, settings.operating_guide):
        _check_bare_name(name)
    blocked = TRACK_A_FILES.intersection(settings.kb_files)
    if blocked:
        raise TrackIsolationError(
            f"Track A files configured for the Track B engine: {sorted(blocked)}. "
            "Remove them from [kb].files in config/settings.toml."
        )
    missing_required = REQUIRED_FILES.difference(settings.kb_files)
    if missing_required:
        raise KnowledgeBaseError(f"Required guardrail files not configured: {sorted(missing_required)}")

    root = settings.kb_root
    if not root.is_dir():
        raise KnowledgeBaseError(f"Shared KB not found at {root} (set [paths].kb_root or NBA_THESIS_KB_ROOT)")

    docs = []
    for name in settings.kb_files:
        path = root / name
        if not path.is_file():
            raise KnowledgeBaseError(f"Shared KB file missing: {path}")
        docs.append(KBDocument(name=name, text=path.read_text(encoding="utf-8")))

    guide = root / settings.operating_guide
    if not guide.is_file():
        raise KnowledgeBaseError(f"Operating guide missing: {guide}")
    rules = extract_track_b_rules(guide.read_text(encoding="utf-8"))
    return SharedKB(documents=tuple(docs), track_b_rules=rules)


def kb_path(settings: Settings, name: str) -> Path:
    return settings.kb_root / name
