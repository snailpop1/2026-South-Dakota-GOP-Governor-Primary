from __future__ import annotations

import pandas as pd

from .config import CANDIDATES


def build_trend_summary(all_polls: pd.DataFrame) -> pd.DataFrame:
    df = all_polls.copy()
    df = df[df["include_in_model"] == 1].copy()
    df["end_date"] = pd.to_datetime(df["end_date"])
    df = df.sort_values("end_date")

    rows = []
    for candidate in CANDIDATES:
        col = candidate.lower().replace(" ", "_")
        first_row = df.iloc[0]
        last_row = df.iloc[-1]
        first_val = float(first_row[col])
        last_val = float(last_row[col])
        absolute_change = last_val - first_val
        pct_change = 0.0 if first_val == 0 else (absolute_change / first_val) * 100.0
        rows.append(
            {
                "candidate": candidate,
                "first_poll_date": first_row["end_date"].date(),
                "latest_poll_date": last_row["end_date"].date(),
                "first_poll_pct": first_val,
                "latest_poll_pct": last_val,
                "absolute_change_pts": absolute_change,
                "relative_change_pct": pct_change,
            }
        )

    return pd.DataFrame(rows).sort_values("absolute_change_pts", ascending=False).reset_index(drop=True)
