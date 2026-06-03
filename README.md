# 2026 South Dakota GOP Governor Primary Forecast

This project builds a reproducible forecast package for the 2026 South Dakota Republican gubernatorial nomination using:

- verified public polling
- campaign finance summaries
- voter registration and turnout context
- hand-coded candidate fundamentals
- a transparent Monte Carlo runoff model
- capped nominee-level prediction market overlay
- electorate composition and subgroup analysis
- scenario sensitivities for turnout and coalition shifts

It is intentionally multi-file and reproducible. The goal is not a one-off opinion but a documented forecast pipeline.

## Project Layout

```text
data/
  raw/
  cache/
outputs/
scripts/
src/sd_gop_forecast/
```

## Method

The package separates inputs into provenance tiers:

- `verified`: direct-source or clearly traceable public data
- `inferred`: normalized or reconstructed signals used with caution
- `experimental`: weaker contextual signals exported for reference but not allowed to drive the model

The model is a hybrid forecast:

1. Poll aggregation with recency, sample-size, and sponsor-quality weights.
2. Fundamental adjustments from finance, incumbency, officeholding, ideological lane, outsider status, and available approval/favorability data.
3. Monte Carlo simulation of the primary.
4. If no one clears 35%, Monte Carlo simulation of the runoff using documented transfer assumptions.
5. Light nominee-level market overlay for a blended view of the final probabilities.
6. Scenario analysis for turnout and coalition sensitivity.

This is a professional-grade workflow, but it is not magic. The baseline model is the official call; scenarios and market blending are sensitivity tools around it.

The model is strongest on:

- current statewide polling
- resource asymmetry
- field structure
- runoff math

It is weaker on:

- hidden turnout shifts
- late-breaking endorsements
- unobserved absentee/early vote composition
- county-level preference splits that are not yet publicly measured
- inferred runoff-transfer behavior

## Run

```powershell
py -m pip install -r requirements.txt
py scripts\run_forecast.py
```

The script prints a concise terminal forecast. Detailed diagnostics and exports are written to `outputs/`.

If you prefer `python` instead of `py`, this also works:

```powershell
python -m pip install -r requirements.txt
python scripts\run_forecast.py
```

## Current Snapshot

As of `2026-06-02`, the model is calibrated to the publicly verifiable pre-results environment available on primary day. Start with:

- `outputs/forecast_summary.csv`
- `outputs/baseline_model_summary.csv`
- `outputs/scenario_summary.csv`
- `outputs/forecast_report.md`
- `outputs/source_manifest.csv`
- `outputs/assumption_registry.csv`
