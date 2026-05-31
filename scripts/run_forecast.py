from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sd_gop_forecast.config import CACHE_DIR, OUTPUT_DIR, RUNOFF_TRANSFER, SIMULATION_CONFIG
from sd_gop_forecast.data_loader import load_all, write_json
from sd_gop_forecast.electorate_analysis import build_electorate_snapshot
from sd_gop_forecast.feature_engineering import aggregate_polls, build_candidate_table, prepare_polls, score_candidates
from sd_gop_forecast.market_signals import aggregate_market_probabilities, blend_market_into_summary, prepare_markets
from sd_gop_forecast.models import run_forecast
from sd_gop_forecast.reporting import save_probability_chart, write_report
from sd_gop_forecast.scenario_analysis import build_sensitivity_summary, run_scenarios
from sd_gop_forecast.trend_analysis import build_trend_summary
from sd_gop_forecast.validation import run_validation_suite


def build_electorate_takeaways(snapshot) -> list[str]:
    composition = snapshot["composition"]
    age = composition[composition["dimension"] == "age"].sort_values("share_pct", ascending=False)
    region = composition[composition["dimension"] == "region"].sort_values("share_pct", ascending=False)
    gender = composition[composition["dimension"] == "gender"].sort_values("share_pct", ascending=False)
    takeaways = [
        f"The electorate skews older: voters age 50+ make up {age[age['group_name'].isin(['50-64', '65+'])]['share_pct'].sum():.1f}% of the April 2026 likely GOP electorate.",
        f"{region.iloc[0]['group_name']} is the largest regional bloc at {region.iloc[0]['share_pct']:.1f}% of likely GOP primary voters.",
        f"The electorate is modestly male: {gender.iloc[0]['group_name']} voters account for {gender.iloc[0]['share_pct']:.1f}%.",
    ]
    return takeaways


def build_uncertainty_drivers(model_summary, blended_summary, meta_summary, scenario_summary) -> list[str]:
    model_top = model_summary.sort_values("p_win_nomination", ascending=False).iloc[0]
    blended_top = blended_summary.sort_values("p_win_nomination", ascending=False).iloc[0]
    runoff_driver = f"Runoff risk is the biggest uncertainty: the model sends the race to a runoff {meta_summary['p_runoff'] * 100:.1f}% of the time."
    market_gap = abs(model_top["p_win_nomination"] - blended_top["market_p_win_nomination"])
    market_driver = (
        f"Markets materially disagree with the model on the top candidate by about {market_gap * 100:.1f} points."
        if market_gap >= 0.05
        else "Markets do not dramatically disagree with the model leader."
    )
    winner_flips = int(scenario_summary["top_pick"].nunique())
    scenario_driver = (
        f"Scenario sensitivity remains meaningful: {winner_flips} different winners appear across the scenario set."
        if winner_flips > 1
        else "Scenario sensitivity is limited: the same winner holds across the scenario set."
    )
    return [runoff_driver, market_driver, scenario_driver]


def print_terminal_report(
    model_summary,
    blended_summary,
    meta_summary,
    runoff_summary,
    electorate_takeaways,
    uncertainty_drivers,
    race_context,
) -> None:
    model_top = model_summary.sort_values("p_win_nomination", ascending=False).iloc[0]
    blended_sorted = blended_summary.sort_values("p_win_nomination", ascending=False).reset_index(drop=True)
    top_pair = runoff_summary.iloc[0] if not runoff_summary.empty else None

    print("2026 South Dakota GOP Governor Primary Forecast")
    print(f"As of {race_context['as_of_date']}")
    print()
    print(f"Official model call: {model_top['candidate']} ({model_top['p_win_nomination'] * 100:.1f}%)")
    if "model_p_win_nomination" in blended_sorted.columns:
        print(f"Market-blended leader: {blended_sorted.iloc[0]['candidate']} ({blended_sorted.iloc[0]['p_win_nomination'] * 100:.1f}%)")
    print()
    print("Runoff outlook:")
    print(f"  Runoff happens: {meta_summary['p_runoff'] * 100:.1f}%")
    print(f"  No runoff: {meta_summary['p_no_runoff'] * 100:.1f}%")
    if top_pair is not None:
        print(
            f"  Most likely runoff: {top_pair['candidate_a']} vs {top_pair['candidate_b']} "
            f"({top_pair['p_pair_of_all_sims'] * 100:.1f}% of all simulations)"
        )
    print()
    print("Nominee odds:")
    for _, row in blended_sorted.iterrows():
        print(
            f"  {row['candidate']}: model {row['model_p_win_nomination'] * 100:.1f}% | "
            f"market {row['market_p_win_nomination'] * 100:.1f}% | "
            f"blended {row['p_win_nomination'] * 100:.1f}%"
        )
    print()
    print("Electorate takeaways:")
    for line in electorate_takeaways:
        print(f"  {line}")
    print()
    print("Uncertainty drivers:")
    for line in uncertainty_drivers:
        print(f"  {line}")
    print()
    print(f"Forecast complete. Outputs written to {OUTPUT_DIR}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    bundle = load_all()
    all_polls = bundle["polls"]
    prepared_polls = prepare_polls(all_polls, bundle["race_context"]["as_of_date"])
    prepared_markets = prepare_markets(bundle["markets"], bundle["race_context"]["as_of_date"])
    trend_summary = build_trend_summary(all_polls)
    electorate_snapshot = build_electorate_snapshot(
        bundle["electorate_composition"],
        bundle["electorate_support"],
        bundle["candidate_favorability"],
        bundle["republican_issues"],
    )
    market_probabilities = aggregate_market_probabilities(prepared_markets)
    poll_average = aggregate_polls(prepared_polls)
    candidate_table = build_candidate_table(
        poll_average=poll_average,
        finance=bundle["finance"],
        approvals=bundle["approvals"],
        candidate_features=bundle["candidate_features"],
    )
    candidate_table = score_candidates(candidate_table)

    baseline_artifacts = run_forecast(candidate_table, undecided_share=float(poll_average["undecided"]))
    blended_summary = blend_market_into_summary(
        baseline_artifacts.summary,
        market_probabilities,
        blend_weight=SIMULATION_CONFIG["market_blend_cap"],
    )

    scenario_summary, scenario_details = run_scenarios(
        candidate_table,
        undecided_share=float(poll_average["undecided"]),
        market_probabilities=market_probabilities,
        market_blend_weight=SIMULATION_CONFIG["market_blend_cap"],
    )
    scenario_sensitivity = build_sensitivity_summary(blended_summary, scenario_details)

    validation_summary = run_validation_suite(
        baseline_summary=blended_summary,
        runoff_summary=baseline_artifacts.runoff_summary,
        meta_summary=baseline_artifacts.meta_summary,
        scenario_details=scenario_details,
        source_manifest=bundle["source_manifest"],
    )

    electorate_takeaways = build_electorate_takeaways(electorate_snapshot)
    uncertainty_drivers = build_uncertainty_drivers(
        baseline_artifacts.summary,
        blended_summary,
        baseline_artifacts.meta_summary,
        scenario_summary,
    )

    print_terminal_report(
        model_summary=baseline_artifacts.summary,
        blended_summary=blended_summary,
        meta_summary=baseline_artifacts.meta_summary,
        runoff_summary=baseline_artifacts.runoff_summary,
        electorate_takeaways=electorate_takeaways,
        uncertainty_drivers=uncertainty_drivers,
        race_context=bundle["race_context"],
    )

    blended_summary.to_csv(OUTPUT_DIR / "forecast_summary.csv", index=False)
    baseline_artifacts.summary.to_csv(OUTPUT_DIR / "baseline_model_summary.csv", index=False)
    candidate_table.to_csv(OUTPUT_DIR / "candidate_table.csv", index=False)
    baseline_artifacts.runoff_summary.to_csv(OUTPUT_DIR / "runoff_summary.csv", index=False)
    scenario_summary.to_csv(OUTPUT_DIR / "scenario_summary.csv", index=False)
    scenario_sensitivity.to_csv(OUTPUT_DIR / "scenario_sensitivity.csv", index=False)
    validation_summary.to_csv(OUTPUT_DIR / "validation_summary.csv", index=False)
    trend_summary.to_csv(OUTPUT_DIR / "trend_summary.csv", index=False)
    electorate_snapshot["composition"].to_csv(OUTPUT_DIR / "electorate_composition.csv", index=False)
    electorate_snapshot["support"].to_csv(OUTPUT_DIR / "electorate_support.csv", index=False)
    electorate_snapshot["subgroup_leaders"].to_csv(OUTPUT_DIR / "electorate_subgroup_leaders.csv", index=False)
    electorate_snapshot["candidate_strength"].to_csv(OUTPUT_DIR / "electorate_candidate_strength.csv", index=False)
    electorate_snapshot["favorability_upside"].to_csv(OUTPUT_DIR / "electorate_favorability_upside.csv", index=False)
    electorate_snapshot["issues"].to_csv(OUTPUT_DIR / "electorate_issue_environment.csv", index=False)
    bundle["outside_spending"].to_csv(OUTPUT_DIR / "outside_spending.csv", index=False)
    bundle["debate_timeline"].to_csv(OUTPUT_DIR / "debate_timeline.csv", index=False)
    bundle["elite_signals"].to_csv(OUTPUT_DIR / "elite_signals.csv", index=False)
    bundle["county_turnout_baseline"].to_csv(OUTPUT_DIR / "county_turnout_baseline.csv", index=False)
    bundle["source_manifest"].to_csv(OUTPUT_DIR / "source_manifest.csv", index=False)
    bundle["assumption_registry"].to_csv(OUTPUT_DIR / "assumption_registry.csv", index=False)
    all_polls.to_csv(OUTPUT_DIR / "all_polls_archive.csv", index=False)
    prepared_polls.to_csv(OUTPUT_DIR / "prepared_polls.csv", index=False)
    prepared_markets.to_csv(OUTPUT_DIR / "prepared_markets.csv", index=False)
    bundle["registration"].to_csv(OUTPUT_DIR / "registration_history.csv", index=False)
    bundle["turnout_history"].to_csv(OUTPUT_DIR / "turnout_history.csv", index=False)
    baseline_artifacts.simulation_frame.head(5000).to_csv(OUTPUT_DIR / "simulation_sample.csv", index=False)
    for scenario_key, detail in scenario_details.items():
        detail.to_csv(OUTPUT_DIR / f"scenario_{scenario_key}_detail.csv", index=False)

    save_probability_chart(blended_summary, OUTPUT_DIR / "nomination_probabilities.png")
    write_report(
        OUTPUT_DIR / "forecast_report.md",
        candidate_table,
        blended_summary,
        bundle["race_context"],
        prepared_polls,
        scenario_summary,
        bundle["source_manifest"],
        validation_summary,
        electorate_takeaways,
        uncertainty_drivers,
    )
    write_json(
        OUTPUT_DIR / "forecast_summary.json",
        {
            "as_of_date": bundle["race_context"]["as_of_date"],
            "official_model_top_pick": baseline_artifacts.summary.sort_values("p_win_nomination", ascending=False).iloc[0]["candidate"],
            "market_blended_top_pick": blended_summary.sort_values("p_win_nomination", ascending=False).iloc[0]["candidate"],
            "baseline_win_probabilities": baseline_artifacts.summary.set_index("candidate")["p_win_nomination"].to_dict(),
            "market_blended_probabilities": blended_summary.set_index("candidate")["p_win_nomination"].to_dict(),
            "runoff_probabilities": baseline_artifacts.meta_summary,
            "electorate_takeaways": electorate_takeaways,
            "uncertainty_drivers": uncertainty_drivers,
        },
    )


if __name__ == "__main__":
    main()
