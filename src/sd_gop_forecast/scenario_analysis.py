from __future__ import annotations

import pandas as pd

from .config import CANDIDATES, SCENARIO_DEFINITIONS
from .market_signals import blend_market_into_summary
from .models import run_forecast


def apply_vote_adjustments(candidate_table: pd.DataFrame, adjustments: dict[str, float]) -> pd.DataFrame:
    df = candidate_table.copy()
    df["scenario_adjustment"] = df["candidate"].map(adjustments).fillna(0.0)
    df["adjusted_vote_mean"] = df["adjusted_vote_mean"] + df["scenario_adjustment"]
    return df


def run_scenarios(
    baseline_candidate_table: pd.DataFrame,
    undecided_share: float,
    market_probabilities: pd.Series,
    market_blend_weight: float,
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    scenario_rows = []
    scenario_details: dict[str, pd.DataFrame] = {}

    for scenario_key, scenario in SCENARIO_DEFINITIONS.items():
        scenario_table = apply_vote_adjustments(baseline_candidate_table, scenario["vote_adjustments"])
        artifacts = run_forecast(
            scenario_table,
            undecided_share=undecided_share,
            seed=42,
            runoff_bias=scenario["runoff_bias"],
        )
        blended = blend_market_into_summary(artifacts.summary, market_probabilities, blend_weight=market_blend_weight)
        top = blended.sort_values("p_win_nomination", ascending=False).iloc[0]
        scenario_rows.append(
            {
                "scenario_key": scenario_key,
                "scenario_label": scenario["label"],
                "top_pick": top["candidate"],
                "top_pick_probability": top["p_win_nomination"],
                "runoff_probability": artifacts.meta_summary["p_runoff"],
                "note": scenario["note"],
            }
        )
        detail = blended[["candidate", "p_win_nomination", "model_p_win_nomination", "market_p_win_nomination"]].copy()
        detail.insert(0, "scenario_key", scenario_key)
        scenario_details[scenario_key] = detail

    scenario_summary = pd.DataFrame(scenario_rows)
    return scenario_summary, scenario_details


def build_sensitivity_summary(
    baseline_summary: pd.DataFrame,
    scenario_details: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    baseline = baseline_summary.set_index("candidate")["p_win_nomination"]
    rows = []
    for scenario_key, detail in scenario_details.items():
        scenario_probs = detail.set_index("candidate")["p_win_nomination"]
        for candidate in CANDIDATES:
            rows.append(
                {
                    "scenario_key": scenario_key,
                    "candidate": candidate,
                    "delta_vs_baseline": scenario_probs[candidate] - baseline[candidate],
                }
            )

    df = pd.DataFrame(rows)
    sensitivity = (
        df.groupby("candidate", as_index=False)["delta_vs_baseline"]
        .agg(max_upside="max", max_downside="min")
        .sort_values("max_upside", ascending=False)
        .reset_index(drop=True)
    )
    return sensitivity
