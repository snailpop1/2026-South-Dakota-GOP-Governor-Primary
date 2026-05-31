# Methodology

## Objective

Estimate the probability that each candidate wins the 2026 South Dakota Republican gubernatorial nomination.

## Data Provenance

The project separates inputs into three tiers:

- **Verified**: direct-source or clearly traceable public data
- **Inferred**: normalized, reconstructed, or assumption-heavy data that the model may use cautiously
- **Experimental**: contextual signals exported for review but not allowed to drive the forecast directly

See `data/raw/source_manifest.csv` and `outputs/source_manifest.csv`.

## Forecast Structure

The forecast package has three layers:

1. **Baseline model**
   - This is the official call.
   - It uses weighted polls, structural candidate features, and runoff simulation.

2. **Market overlay**
   - This is a capped nominee-level blend.
   - It never replaces the baseline model.

3. **Scenario layer**
   - This is sensitivity analysis, not the official call.
   - It shows how the race moves under plausible turnout and coalition shifts.

The baseline forecast is a hybrid model with five stages:

1. **Poll aggregation**
   - Polls are weighted by recency, sample size, and sponsor quality.
   - Independent polls get full weight.
   - Media polls get slight discount.
   - Campaign-aligned/internal polls are materially discounted.

2. **Fundamental adjustment**
   - Features include incumbency, officeholding, finance scale, self-funding mix, and approval where available.
   - These features do not replace polling. They produce modest point adjustments around the polling baseline.

3. **First-round simulation**
   - The model simulates uncertainty around expected vote shares.
   - Remaining undecided voters are allocated probabilistically based on the observed support profile.

4. **Runoff simulation**
   - If no candidate clears 35%, the top two advance.
   - Eliminated candidates' vote transfers are modeled using ideological and coalition proximity assumptions documented in `src/sd_gop_forecast/config.py`.

5. **Market overlay**
   - Regulated and semi-liquid nominee markets are treated as a separate signal about the full nomination path.
   - They are blended lightly into the final nomination probabilities after simulation.
   - They are not allowed to override the poll-and-fundamentals core model on their own.

## Scenario Set

The exported scenarios are:

- baseline turnout
- older electorate overperformance
- male-heavy turnout
- West River overperformance
- anti-establishment consolidation
- establishment recovery

These scenarios are intended to answer "what would have to be true for the forecast to move," not to produce multiple official forecasts.

## Why This Is Not a Pure ML Model

A true supervised ML model would require a much larger, consistently coded historical training set of comparable multi-candidate Republican gubernatorial primaries with runoff structures. That dataset is not readily available in a clean, trustworthy form inside this project window.

So the correct professional move is:

- use real data
- use transparent statistical weighting
- use simulation for uncertainty
- document the judgment layer instead of hiding it
- expose where inferred assumptions matter most

## Main Risks

- The last-week electorate may be more anti-establishment than public polling shows.
- Absentee and election-day composition may diverge from prior primaries.
- Transfer assumptions in a runoff are the most judgment-sensitive part of the model.
- Thin or noisy prediction-market order books can overreact to a few trades.
- A late endorsement from a major Republican figure could move several points quickly in a small state race.
