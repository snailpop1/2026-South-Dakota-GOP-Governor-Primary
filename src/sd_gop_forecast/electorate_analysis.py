from __future__ import annotations

import pandas as pd


def build_electorate_snapshot(
    composition: pd.DataFrame,
    support: pd.DataFrame,
    favorability: pd.DataFrame,
    issues: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    composition = composition.copy()
    support = support.copy()
    favorability = favorability.copy()
    issues = issues.copy()

    support_long = support.melt(
        id_vars=["dimension", "group_name", "undecided", "source_url", "notes"],
        value_vars=["dusty_johnson", "toby_doeden", "larry_rhoden", "jon_hansen"],
        var_name="candidate_key",
        value_name="support_pct",
    )
    support_long["candidate"] = support_long["candidate_key"].map(
        {
            "dusty_johnson": "Dusty Johnson",
            "toby_doeden": "Toby Doeden",
            "larry_rhoden": "Larry Rhoden",
            "jon_hansen": "Jon Hansen",
        }
    )

    subgroup_leaders = (
        support_long.sort_values(["dimension", "group_name", "support_pct"], ascending=[True, True, False])
        .groupby(["dimension", "group_name"], as_index=False)
        .first()[["dimension", "group_name", "candidate", "support_pct"]]
        .rename(columns={"candidate": "leader", "support_pct": "leader_support_pct"})
    )

    candidate_strength = (
        support_long.groupby(["candidate"], as_index=False)["support_pct"]
        .mean()
        .rename(columns={"support_pct": "avg_subgroup_support_pct"})
        .sort_values("avg_subgroup_support_pct", ascending=False)
        .reset_index(drop=True)
    )

    favorability["net_favorable"] = favorability["favorable"] - favorability["unfavorable"]
    upside = (
        favorability.groupby("candidate", as_index=False)[["dont_recognize", "net_favorable"]]
        .mean()
        .rename(columns={"dont_recognize": "avg_dont_recognize_pct", "net_favorable": "avg_net_favorable"})
        .sort_values("avg_dont_recognize_pct", ascending=False)
        .reset_index(drop=True)
    )

    return {
        "composition": composition,
        "support": support,
        "subgroup_leaders": subgroup_leaders,
        "candidate_strength": candidate_strength,
        "favorability_upside": upside,
        "issues": issues,
    }
