from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "outputs"
CACHE_DIR = ROOT / "data" / "cache"

CANDIDATES = [
    "Dusty Johnson",
    "Toby Doeden",
    "Larry Rhoden",
    "Jon Hansen",
]

RUNOFF_TRANSFER = {
    "Dusty Johnson": {
        "Toby Doeden": {"Larry Rhoden": 0.52, "Jon Hansen": 0.18},
        "Larry Rhoden": {"Toby Doeden": 0.34, "Jon Hansen": 0.24},
        "Jon Hansen": {"Toby Doeden": 0.44, "Larry Rhoden": 0.60},
    },
    "Toby Doeden": {
        "Dusty Johnson": {"Larry Rhoden": 0.48, "Jon Hansen": 0.82},
        "Larry Rhoden": {"Dusty Johnson": 0.30, "Jon Hansen": 0.60},
        "Jon Hansen": {"Dusty Johnson": 0.56, "Larry Rhoden": 0.48},
    },
    "Larry Rhoden": {
        "Dusty Johnson": {"Toby Doeden": 0.30, "Jon Hansen": 0.76},
        "Toby Doeden": {"Dusty Johnson": 0.66, "Jon Hansen": 0.40},
        "Jon Hansen": {"Dusty Johnson": 0.40, "Toby Doeden": 0.52},
    },
    "Jon Hansen": {
        "Dusty Johnson": {"Toby Doeden": 0.56, "Larry Rhoden": 0.40},
        "Toby Doeden": {"Dusty Johnson": 0.44, "Larry Rhoden": 0.52},
        "Larry Rhoden": {"Dusty Johnson": 0.24, "Toby Doeden": 0.48},
    },
}

SIMULATION_CONFIG = {
    "n_sims": 50000,
    "poll_half_life_days": 35,
    "internal_poll_weight": 0.35,
    "media_poll_weight": 0.9,
    "independent_poll_weight": 1.0,
    "max_connection_penalty": 0.45,
    "market_blend_cap": 0.25,
    "late_breaking_undecided_sd": 0.10,
    "shared_error_sd": 0.020,
    "candidate_error_sd": 0.018,
    "runoff_error_sd": 0.035,
}

SCENARIO_DEFINITIONS = {
    "baseline_turnout": {
        "label": "Baseline turnout",
        "vote_adjustments": {},
        "runoff_bias": {"Dusty Johnson": 0.0, "Toby Doeden": 0.0, "Larry Rhoden": 0.0, "Jon Hansen": 0.0},
        "note": "No extra turnout skew beyond the baseline model.",
    },
    "older_electorate": {
        "label": "Older electorate overperformance",
        "vote_adjustments": {"Dusty Johnson": 0.6, "Larry Rhoden": 1.0, "Toby Doeden": -0.6, "Jon Hansen": -1.0},
        "runoff_bias": {"Dusty Johnson": 0.01, "Toby Doeden": -0.01, "Larry Rhoden": 0.0, "Jon Hansen": 0.0},
        "note": "Weights the 65+ bloc more heavily than the April 2026 electorate baseline.",
    },
    "male_heavy": {
        "label": "Male-heavy turnout",
        "vote_adjustments": {"Dusty Johnson": 0.8, "Toby Doeden": 0.2, "Larry Rhoden": -0.4, "Jon Hansen": -0.6},
        "runoff_bias": {"Dusty Johnson": 0.005, "Toby Doeden": -0.005, "Larry Rhoden": 0.0, "Jon Hansen": 0.0},
        "note": "Assumes the electorate is modestly more male than the April 2026 benchmark.",
    },
    "west_river": {
        "label": "West River overperformance",
        "vote_adjustments": {"Dusty Johnson": 0.3, "Larry Rhoden": 1.2, "Toby Doeden": -0.8, "Jon Hansen": -0.7},
        "runoff_bias": {"Dusty Johnson": 0.0, "Toby Doeden": -0.005, "Larry Rhoden": 0.005, "Jon Hansen": 0.0},
        "note": "Assumes higher-than-baseline turnout from the West River bloc.",
    },
    "anti_establishment": {
        "label": "Anti-establishment consolidation",
        "vote_adjustments": {"Dusty Johnson": -1.8, "Larry Rhoden": -0.8, "Toby Doeden": 1.5, "Jon Hansen": 1.1},
        "runoff_bias": {"Dusty Johnson": -0.03, "Toby Doeden": 0.03, "Larry Rhoden": 0.0, "Jon Hansen": 0.0},
        "note": "Favors outsider and movement-conservative energy over institutional support.",
    },
    "establishment_recovery": {
        "label": "Establishment recovery",
        "vote_adjustments": {"Dusty Johnson": 1.6, "Larry Rhoden": 0.8, "Toby Doeden": -1.4, "Jon Hansen": -1.0},
        "runoff_bias": {"Dusty Johnson": 0.025, "Toby Doeden": -0.025, "Larry Rhoden": 0.0, "Jon Hansen": 0.0},
        "note": "Assumes traditional party networks and pragmatic voters consolidate late.",
    },
}
