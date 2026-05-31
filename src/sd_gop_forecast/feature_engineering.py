from __future__ import annotations

import numpy as np
import pandas as pd

from .config import CANDIDATES, SIMULATION_CONFIG


def _pollster_quality_weight(sponsor_type: str) -> float:
    if sponsor_type == "independent":
        return SIMULATION_CONFIG["independent_poll_weight"]
    if sponsor_type == "media":
        return SIMULATION_CONFIG["media_poll_weight"]
    if sponsor_type == "internal":
        return SIMULATION_CONFIG["internal_poll_weight"]
    return 0.8


def prepare_polls(polls: pd.DataFrame, as_of_date: str) -> pd.DataFrame:
    df = polls.copy()
    df = df[df["include_in_model"] == 1].copy()
    df["end_date"] = pd.to_datetime(df["end_date"])
    as_of = pd.Timestamp(as_of_date)
    df["days_old"] = (as_of - df["end_date"]).dt.days.clip(lower=0)
    df["recency_weight"] = np.exp(-np.log(2) * df["days_old"] / SIMULATION_CONFIG["poll_half_life_days"])
    df["sample_weight"] = np.sqrt(df["sample"] / df["sample"].max())
    df["quality_weight"] = df["sponsor_type"].map(_pollster_quality_weight)
    df["pollster_reliability"] = df["pollster_reliability"].fillna(0.9)
    df["sample_quality"] = df["sample_quality"].fillna(1.0)
    df["sponsor_connection_strength"] = df["sponsor_connection_strength"].fillna(0.0)
    df["connection_weight"] = 1.0 - (
        df["sponsor_connection_strength"].clip(lower=0.0, upper=1.0) * SIMULATION_CONFIG["max_connection_penalty"]
    )
    df["weight"] = (
        df["recency_weight"]
        * df["sample_weight"]
        * df["quality_weight"]
        * df["pollster_reliability"]
        * df["sample_quality"]
        * df["connection_weight"]
    )
    return df


def aggregate_polls(prepared_polls: pd.DataFrame) -> pd.Series:
    weighted = {}
    total_weight = prepared_polls["weight"].sum()
    for candidate in CANDIDATES + ["undecided"]:
        col = candidate.lower().replace(" ", "_")
        weighted[candidate] = (prepared_polls[col] * prepared_polls["weight"]).sum() / total_weight
    return pd.Series(weighted, name="poll_average")


def build_candidate_table(
    poll_average: pd.Series,
    finance: pd.DataFrame,
    approvals: pd.DataFrame,
    candidate_features: pd.DataFrame,
) -> pd.DataFrame:
    df = candidate_features.copy()
    finance = finance.copy()
    finance["candidate"] = finance["candidate"].astype(str)
    df = df.merge(finance, on="candidate", how="left")

    rep_approvals = approvals[approvals["group"] == "republicans"][["subject", "approval", "disapproval"]].rename(
        columns={"subject": "candidate", "approval": "gop_approval", "disapproval": "gop_disapproval"}
    )
    all_approvals = approvals[approvals["group"] == "all_voters"][["subject", "approval", "disapproval"]]
    all_approvals = all_approvals.groupby("subject", as_index=False).tail(1).rename(
        columns={"subject": "candidate", "approval": "all_approval", "disapproval": "all_disapproval"}
    )

    df = df.merge(rep_approvals, on="candidate", how="left")
    df = df.merge(all_approvals, on="candidate", how="left")

    df["poll_avg"] = df["candidate"].map(poll_average.to_dict())
    df["self_funding_share"] = df["self_funding_usd"].fillna(0) / df["raised_usd"].replace({0: np.nan})
    df["self_funding_share"] = df["self_funding_share"].fillna(0)
    df["net_all_approval"] = df["all_approval"].fillna(0) - df["all_disapproval"].fillna(0)
    df["net_gop_approval"] = df["gop_approval"].fillna(df["all_approval"]).fillna(0) - df["gop_disapproval"].fillna(
        df["all_disapproval"]
    ).fillna(0)
    df["log_raised"] = np.log1p(df["raised_usd"].fillna(0))
    df["burn_ratio"] = df["spent_usd"].fillna(0) / df["raised_usd"].replace({0: np.nan})
    df["burn_ratio"] = df["burn_ratio"].fillna(0)
    return df


def score_candidates(candidate_table: pd.DataFrame) -> pd.DataFrame:
    df = candidate_table.copy()

    def zscore(series: pd.Series) -> pd.Series:
        std = series.std(ddof=0)
        if std == 0:
            return pd.Series(np.zeros(len(series)), index=series.index)
        return (series - series.mean()) / std

    df["poll_z"] = zscore(df["poll_avg"])
    df["money_z"] = zscore(df["log_raised"])
    df["approval_z"] = zscore(df["net_gop_approval"])
    df["self_funder_penalty"] = -df["self_funding_share"]

    df["structural_score"] = (
        0.90 * df["incumbent_governor"]
        + 0.45 * df["current_statewide_exec"]
        + 0.50 * df["current_federal_office"]
        + 0.35 * df["legislative_leader"]
        + 0.20 * df["outsider_business"]
        + 0.20 * df["social_conservative_lane"]
        + 0.15 * df["establishment_lane"]
        - 0.35 * df["noem_alignment"]
    )
    df["structural_z"] = zscore(df["structural_score"])

    # Polls dominate late in the race; money and structure are secondary.
    df["ensemble_score"] = (
        0.72 * df["poll_z"]
        + 0.14 * df["money_z"]
        + 0.08 * df["approval_z"]
        + 0.10 * df["structural_z"]
        + 0.04 * df["self_funder_penalty"]
    )

    # Convert score into a point adjustment that stays modest relative to polling.
    df["fundamental_adjustment"] = df["ensemble_score"] * 1.8
    df["adjusted_vote_mean"] = df["poll_avg"] + df["fundamental_adjustment"]
    return df.sort_values("adjusted_vote_mean", ascending=False).reset_index(drop=True)
