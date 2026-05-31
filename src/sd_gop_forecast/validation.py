from __future__ import annotations

import math

import pandas as pd

from .config import SIMULATION_CONFIG


def _check_close(name: str, value: float, expected: float, tolerance: float = 1e-6) -> dict[str, object]:
    return {
        "check_name": name,
        "status": "pass" if math.isclose(value, expected, abs_tol=tolerance) else "fail",
        "observed_value": value,
        "expected_value": expected,
    }


def run_validation_suite(
    baseline_summary: pd.DataFrame,
    runoff_summary: pd.DataFrame,
    meta_summary: dict,
    scenario_details: dict[str, pd.DataFrame],
    source_manifest: pd.DataFrame,
) -> pd.DataFrame:
    checks: list[dict[str, object]] = []
    checks.append(
        _check_close(
            "baseline_probabilities_sum_to_one",
            float(baseline_summary["p_win_nomination"].sum()),
            1.0,
            tolerance=1e-4,
        )
    )
    checks.append(
        _check_close(
            "runoff_pair_probabilities_match_runoff_rate",
            float(runoff_summary["p_pair_of_all_sims"].sum()),
            float(meta_summary["p_runoff"]),
            tolerance=2e-3,
        )
    )
    checks.append(
        {
            "check_name": "market_overlay_within_cap",
            "status": "pass" if SIMULATION_CONFIG["market_blend_cap"] <= 0.25 else "fail",
            "observed_value": SIMULATION_CONFIG["market_blend_cap"],
            "expected_value": "<= 0.25",
        }
    )
    checks.append(
        {
            "check_name": "source_manifest_includes_modeled_inputs",
            "status": "pass" if int(source_manifest["model_consumes"].sum()) >= 5 else "fail",
            "observed_value": int(source_manifest["model_consumes"].sum()),
            "expected_value": ">= 5",
        }
    )

    for scenario_key, detail in scenario_details.items():
        checks.append(
            _check_close(
                f"scenario_{scenario_key}_probabilities_sum_to_one",
                float(detail["p_win_nomination"].sum()),
                1.0,
                tolerance=1e-4,
            )
        )

    return pd.DataFrame(checks)
