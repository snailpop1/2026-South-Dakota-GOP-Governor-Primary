from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from .config import OUTPUT_DIR


def save_probability_chart(summary: pd.DataFrame, path: Path) -> None:
    sns.set_theme(style="whitegrid")
    chart_df = summary.copy()
    chart_df["p_win_nomination"] *= 100
    plt.figure(figsize=(10, 6))
    ax = sns.barplot(data=chart_df, x="p_win_nomination", y="candidate", hue="candidate", palette="deep")
    legend = ax.get_legend()
    if legend is not None:
        legend.remove()
    ax.set_xlabel("Probability of Winning Nomination (%)")
    ax.set_ylabel("")
    ax.set_title("2026 South Dakota GOP Governor Primary Forecast")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f", padding=4)
    plt.tight_layout()
    plt.savefig(path, dpi=180)
    plt.close()


def write_report(
    report_path: Path,
    candidate_table: pd.DataFrame,
    summary: pd.DataFrame,
    race_context: dict,
    polls: pd.DataFrame,
    scenario_summary: pd.DataFrame,
    source_manifest: pd.DataFrame,
    validation_summary: pd.DataFrame,
    electorate_takeaways: list[str],
    uncertainty_drivers: list[str],
) -> None:
    top = summary.iloc[0]
    feature_table = candidate_table[
        [
            "candidate",
            "poll_avg",
            "adjusted_vote_mean",
            "raised_usd",
            "self_funding_share",
            "net_gop_approval",
            "ensemble_score",
        ]
    ].round(3)

    lines = [
        "# Forecast Report",
        "",
        f"As of **{race_context['as_of_date']}**, the model's top forecast is **{top['candidate']}**.",
        "",
        "## Headline",
        "",
        f"- Official output uses a transparent baseline model with capped market overlay as a context layer.",
        f"- Top blended forecast: **{top['candidate']}** at **{top['p_win_nomination'] * 100:.1f}%**.",
        "",
        "## Nomination Win Probabilities",
        "",
    ]
    for _, row in summary.iterrows():
        detail = ""
        if "model_p_win_nomination" in row.index and "market_p_win_nomination" in row.index:
            detail = (
                f", model {row['model_p_win_nomination'] * 100:.1f}%, "
                f"market {row['market_p_win_nomination'] * 100:.1f}%"
            )
        lines.append(
            f"- **{row['candidate']}**: {row['p_win_nomination'] * 100:.1f}% "
            f"(first-round avg {row['avg_first_round_vote']:.1f}%, runoff make-rate {row['p_make_runoff'] * 100:.1f}%{detail})"
        )

    lines.extend(
        [
            "",
            "## Electorate Takeaways",
            "",
        ]
    )
    for takeaway in electorate_takeaways:
        lines.append(f"- {takeaway}")

    lines.extend(
        [
            "",
            "## Uncertainty Drivers",
            "",
        ]
    )
    for driver in uncertainty_drivers:
        lines.append(f"- {driver}")

    lines.extend(
        [
            "",
            "## Scenario Summary",
            "",
        ]
    )
    for _, row in scenario_summary.iterrows():
        lines.append(
            f"- {row['scenario_label']}: {row['top_pick']} "
            f"({row['top_pick_probability'] * 100:.1f}%), runoff {row['runoff_probability'] * 100:.1f}%"
        )

    lines.extend(
        [
            "",
            "## Poll Input",
            "",
        ]
    )

    for _, poll in polls.iterrows():
        lines.append(
            f"- {poll['pollster']} ({poll['end_date']}): Johnson {poll['dusty_johnson']} / "
            f"Doeden {poll['toby_doeden']} / Rhoden {poll['larry_rhoden']} / Hansen {poll['jon_hansen']} / "
            f"Undecided {poll['undecided']} | weight {poll['weight']:.3f}"
        )

    lines.extend(
        [
            "",
            "## Candidate Feature Table",
            "",
            feature_table.to_csv(index=False).strip(),
            "",
            "## Provenance Tiers",
            "",
            f"- Verified datasets: {int((source_manifest['confidence_tier'] == 'verified').sum())}",
            f"- Inferred datasets: {int((source_manifest['confidence_tier'] == 'inferred').sum())}",
            f"- Experimental datasets: {int((source_manifest['confidence_tier'] == 'experimental').sum())}",
            "",
            "## Validation",
            "",
        ]
    )
    for _, row in validation_summary.iterrows():
        lines.append(f"- {row['check_name']}: {row['status']}")

    lines.extend(
        [
            "",
            "## Caveats",
            "",
            "- This is a transparent hybrid model, not a black-box trained on a massive historical gubernatorial-primary dataset.",
            "- Internal polling is downweighted.",
            "- Prediction markets are used only as a light overlay on final nomination odds, not as the main forecast engine.",
            "- County-level turnout baselines are included for reference, but current county-level candidate preference polling remains limited.",
            f"- If a major endorsement, scandal, or vote-result update lands after {race_context['as_of_date']}, the forecast should be rerun.",
        ]
    )

    report_path.write_text("\n".join(lines), encoding="utf-8")
