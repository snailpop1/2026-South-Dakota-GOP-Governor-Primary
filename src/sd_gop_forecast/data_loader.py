from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from .config import DATA_DIR


def load_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / name)


def load_yaml(name: str) -> dict[str, Any]:
    with open(DATA_DIR / name, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_all() -> dict[str, Any]:
    return {
        "polls": load_csv("polls.csv"),
        "markets": load_csv("markets.csv"),
        "finance": load_csv("finance.csv"),
        "approvals": load_csv("approvals.csv"),
        "outside_spending": load_csv("outside_spending_2026_05.csv"),
        "debate_timeline": load_csv("debate_timeline.csv"),
        "elite_signals": load_csv("elite_signals.csv"),
        "county_turnout_baseline": load_csv("county_turnout_baseline_2022.csv"),
        "source_manifest": load_csv("source_manifest.csv"),
        "assumption_registry": load_csv("assumption_registry.csv"),
        "electorate_composition": load_csv("electorate_composition_2026_04.csv"),
        "electorate_support": load_csv("electorate_support_2025_10.csv"),
        "candidate_favorability": load_csv("candidate_favorability_2025_10.csv"),
        "republican_issues": load_csv("republican_issue_environment_2026_04.csv"),
        "registration": load_csv("registration.csv"),
        "turnout_history": load_csv("turnout_history.csv"),
        "candidate_features": load_csv("candidate_features.csv"),
        "race_context": load_yaml("race_context.yaml"),
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
