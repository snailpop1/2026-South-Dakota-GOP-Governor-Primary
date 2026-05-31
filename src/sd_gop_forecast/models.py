from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import CANDIDATES, RUNOFF_TRANSFER, SIMULATION_CONFIG


@dataclass
class ForecastArtifacts:
    candidate_table: pd.DataFrame
    summary: pd.DataFrame
    simulation_frame: pd.DataFrame
    runoff_summary: pd.DataFrame
    meta_summary: dict


def _allocate_runoff(top_two: list[str], first_round: dict[str, float]) -> dict[str, float]:
    a, b = top_two
    runoff = {a: first_round[a], b: first_round[b]}
    for eliminated in CANDIDATES:
        if eliminated in top_two:
            continue
        transfer_to_a = RUNOFF_TRANSFER[a][b][eliminated]
        transfer_to_b = 1.0 - transfer_to_a
        runoff[a] += first_round[eliminated] * transfer_to_a
        runoff[b] += first_round[eliminated] * transfer_to_b
    total = runoff[a] + runoff[b]
    runoff[a] /= total
    runoff[b] /= total
    return runoff


def run_forecast(
    candidate_table: pd.DataFrame,
    undecided_share: float,
    seed: int = 42,
    runoff_bias: dict[str, float] | None = None,
) -> ForecastArtifacts:
    rng = np.random.default_rng(seed)
    n_sims = SIMULATION_CONFIG["n_sims"]
    runoff_bias = runoff_bias or {candidate: 0.0 for candidate in CANDIDATES}

    base_support = candidate_table.set_index("candidate")["adjusted_vote_mean"].reindex(CANDIDATES).to_numpy()
    poll_support = candidate_table.set_index("candidate")["poll_avg"].reindex(CANDIDATES).to_numpy()
    score_support = candidate_table.set_index("candidate")["ensemble_score"].reindex(CANDIDATES).to_numpy()

    sims = []
    for _ in range(n_sims):
        shared_error = rng.normal(0, SIMULATION_CONFIG["shared_error_sd"] * 100.0)
        candidate_error = rng.normal(0, SIMULATION_CONFIG["candidate_error_sd"] * 100.0, size=len(CANDIDATES))
        undecided = float(np.clip(rng.normal(undecided_share, 2.0), 8.0, 22.0))

        raw_support = base_support + 0.75 * shared_error + candidate_error + 0.4 * score_support
        raw_support = np.clip(raw_support, 1.0, None)
        normalized = raw_support / raw_support.sum()
        committed_vote_pool = 100.0 - undecided
        first_round_votes = normalized * committed_vote_pool

        late_break = rng.dirichlet(np.maximum(poll_support * 0.8, 1.0))
        first_round_votes += late_break * undecided

        result = {candidate: vote for candidate, vote in zip(CANDIDATES, first_round_votes)}
        sorted_candidates = sorted(result.items(), key=lambda kv: kv[1], reverse=True)
        outright_winner = sorted_candidates[0][0] if sorted_candidates[0][1] >= 35.0 else None

        if outright_winner is not None:
            nominee = outright_winner
            runoff_shares = {}
            runoff_flag = False
        else:
            runoff_flag = True
            top_two = [sorted_candidates[0][0], sorted_candidates[1][0]]
            runoff_shares = _allocate_runoff(top_two, result)
            for candidate in top_two:
                runoff_shares[candidate] += runoff_bias.get(candidate, 0.0)
            runoff_noise = rng.normal(0, SIMULATION_CONFIG["runoff_error_sd"])
            runoff_shares[top_two[0]] += runoff_noise
            runoff_shares[top_two[1]] -= runoff_noise
            runoff_total = runoff_shares[top_two[0]] + runoff_shares[top_two[1]]
            runoff_shares[top_two[0]] /= runoff_total
            runoff_shares[top_two[1]] /= runoff_total
            nominee = max(runoff_shares, key=runoff_shares.get)

        sims.append(
            {
                **result,
                "runoff": runoff_flag,
                "first_place": sorted_candidates[0][0],
                "second_place": sorted_candidates[1][0],
                "outright_winner": outright_winner or "",
                "nominee": nominee,
                "runoff_top_a_share": runoff_shares.get(sorted_candidates[0][0], np.nan),
                "runoff_top_b_share": runoff_shares.get(sorted_candidates[1][0], np.nan),
            }
        )

    sim_frame = pd.DataFrame(sims)
    summary_rows = []
    for candidate in CANDIDATES:
        summary_rows.append(
            {
                "candidate": candidate,
                "avg_first_round_vote": sim_frame[candidate].mean(),
                "p_finish_first": (sim_frame["first_place"] == candidate).mean(),
                "p_make_runoff": (
                    (sim_frame["first_place"] == candidate) | (sim_frame["second_place"] == candidate)
                ).mean(),
                "p_win_outright": (sim_frame["outright_winner"] == candidate).mean(),
                "p_win_nomination": (sim_frame["nominee"] == candidate).mean(),
            }
        )

    summary = pd.DataFrame(summary_rows).sort_values("p_win_nomination", ascending=False).reset_index(drop=True)
    runoff_rows = []
    runoff_rate = float(sim_frame["runoff"].mean())
    runoff_only = sim_frame[sim_frame["runoff"]].copy()
    seen_pairs = set()
    for a in CANDIDATES:
        for b in CANDIDATES:
            if a == b:
                continue
            pair_key = tuple(sorted((a, b)))
            if pair_key in seen_pairs:
                continue
            seen_pairs.add(pair_key)
            mask = (
                ((runoff_only["first_place"] == a) & (runoff_only["second_place"] == b))
                | ((runoff_only["first_place"] == b) & (runoff_only["second_place"] == a))
            )
            pair_frame = runoff_only[mask]
            if pair_frame.empty:
                continue
            runoff_rows.append(
                {
                    "candidate_a": pair_key[0],
                    "candidate_b": pair_key[1],
                    "p_pair_of_all_sims": len(pair_frame) / len(sim_frame),
                    "p_pair_given_runoff": len(pair_frame) / len(runoff_only),
                    "candidate_a_win_given_pair": (pair_frame["nominee"] == pair_key[0]).mean(),
                    "candidate_b_win_given_pair": (pair_frame["nominee"] == pair_key[1]).mean(),
                }
            )

    runoff_summary = pd.DataFrame(runoff_rows).sort_values("p_pair_of_all_sims", ascending=False).reset_index(drop=True)
    meta_summary = {
        "p_runoff": runoff_rate,
        "p_no_runoff": 1.0 - runoff_rate,
        "p_johnson_clears_35": float((sim_frame["outright_winner"] == "Dusty Johnson").mean()),
        "p_doeden_clears_35": float((sim_frame["outright_winner"] == "Toby Doeden").mean()),
        "p_rhoden_clears_35": float((sim_frame["outright_winner"] == "Larry Rhoden").mean()),
        "p_hansen_clears_35": float((sim_frame["outright_winner"] == "Jon Hansen").mean()),
    }
    return ForecastArtifacts(
        candidate_table=candidate_table,
        summary=summary,
        simulation_frame=sim_frame,
        runoff_summary=runoff_summary,
        meta_summary=meta_summary,
    )
