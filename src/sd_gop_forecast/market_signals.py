from __future__ import annotations

import numpy as np
import pandas as pd

from .config import CANDIDATES


def prepare_markets(markets: pd.DataFrame, as_of_date: str) -> pd.DataFrame:
    df = markets.copy()
    df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])
    as_of = pd.Timestamp(as_of_date)
    df["days_old"] = (as_of - df["snapshot_date"]).dt.days.clip(lower=0)
    df["recency_weight"] = np.exp(-np.log(2) * df["days_old"] / 10.0)
    df["depth_weight"] = np.log1p(df["volume_usd"] + df["liquidity_usd"].fillna(0)) / np.log1p(
        (df["volume_usd"] + df["liquidity_usd"].fillna(0)).max()
    )

    normalized_groups = []
    for _, group in df.groupby(["platform", "source", "snapshot_date"], sort=False):
        g = group.copy()
        total = g["probability_pct"].sum()
        g["normalized_probability_pct"] = g["probability_pct"] * (100.0 / total) if total > 0 else g["probability_pct"]
        normalized_groups.append(g)

    df = pd.concat(normalized_groups, ignore_index=True)
    df["weight"] = df["recency_weight"] * df["depth_weight"] * df["market_quality"]
    return df


def aggregate_market_probabilities(prepared_markets: pd.DataFrame) -> pd.Series:
    weighted = {}
    total_weight = prepared_markets.groupby("candidate")["weight"].sum()
    for candidate in CANDIDATES:
        candidate_rows = prepared_markets[prepared_markets["candidate"] == candidate]
        if candidate_rows.empty:
            weighted[candidate] = np.nan
            continue
        w = candidate_rows["weight"]
        weighted[candidate] = (candidate_rows["normalized_probability_pct"] * w).sum() / w.sum()

    series = pd.Series(weighted, name="market_probability_pct")
    series = series / series.sum()
    return series


def blend_market_into_summary(summary: pd.DataFrame, market_probabilities: pd.Series, blend_weight: float = 0.25) -> pd.DataFrame:
    df = summary.copy()
    df["model_p_win_nomination"] = df["p_win_nomination"]
    df["market_p_win_nomination"] = df["candidate"].map(market_probabilities.to_dict()).fillna(df["p_win_nomination"])
    df["p_win_nomination"] = (
        (1.0 - blend_weight) * df["model_p_win_nomination"] + blend_weight * df["market_p_win_nomination"]
    )
    df = df.sort_values("p_win_nomination", ascending=False).reset_index(drop=True)
    return df
