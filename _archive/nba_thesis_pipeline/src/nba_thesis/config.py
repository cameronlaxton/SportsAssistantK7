"""Settings loaded from config/settings.toml, with a few environment overrides."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from nba_thesis.schemas.common import Confidence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SETTINGS_FILE = PROJECT_ROOT / "config" / "settings.toml"


@dataclass(frozen=True)
class Settings:
    project_root: Path
    kb_root: Path
    data_dir: Path
    kb_files: tuple[str, ...]
    operating_guide: str
    model: str = "claude-opus-5-5"
    effort: str = "high"
    red_team_effort: str = "high"
    max_tokens: int = 64000
    refusal_fallback: bool = True
    injury_report_max_age_hours: float = 6.0
    market_max_age_hours: float = 3.0
    profile_max_age_days: float = 7.0
    bet_min_confidence: Confidence = Confidence.MEDIUM

    def with_data_dir(self, data_dir: Path) -> Settings:
        return replace(self, data_dir=data_dir)


def _resolve(base: Path, value: str) -> Path:
    p = Path(value)
    return p if p.is_absolute() else (base / p).resolve()


def load_settings(path: Path | None = None) -> Settings:
    path = path or DEFAULT_SETTINGS_FILE
    with open(path, "rb") as f:
        raw = tomllib.load(f)

    paths, kb, llm = raw.get("paths", {}), raw.get("kb", {}), raw.get("llm", {})
    fresh, policy = raw.get("freshness", {}), raw.get("policy", {})

    kb_root = os.environ.get("NBA_THESIS_KB_ROOT") or paths.get("kb_root", "../_core_kb")
    data_dir = os.environ.get("NBA_THESIS_DATA_DIR") or paths.get("data_dir", "data")

    return Settings(
        project_root=PROJECT_ROOT,
        kb_root=_resolve(PROJECT_ROOT, kb_root),
        data_dir=_resolve(PROJECT_ROOT, data_dir),
        kb_files=tuple(kb.get("files", ())),
        operating_guide=kb.get("operating_guide", "11-llm-operating-guide.md"),
        model=os.environ.get("NBA_THESIS_MODEL") or llm.get("model", "claude-opus-5-5"),
        effort=llm.get("effort", "high"),
        red_team_effort=llm.get("red_team_effort", "high"),
        max_tokens=int(llm.get("max_tokens", 64000)),
        refusal_fallback=bool(llm.get("refusal_fallback", True)),
        injury_report_max_age_hours=float(fresh.get("injury_report_max_age_hours", 6)),
        market_max_age_hours=float(fresh.get("market_max_age_hours", 3)),
        profile_max_age_days=float(fresh.get("profile_max_age_days", 7)),
        bet_min_confidence=Confidence(policy.get("bet_min_confidence", "medium")),
    )
