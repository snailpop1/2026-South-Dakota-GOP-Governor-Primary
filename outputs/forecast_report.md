# Forecast Report

As of **2026-05-28**, the model's top forecast is **Toby Doeden**.

## Headline

- Official output uses a transparent baseline model with capped market overlay as a context layer.
- Top blended forecast: **Toby Doeden** at **49.1%**.

## Nomination Win Probabilities

- **Toby Doeden**: 49.1% (first-round avg 26.5%, runoff make-rate 96.3%, model 49.7%, market 47.3%)
- **Dusty Johnson**: 45.3% (first-round avg 34.0%, runoff make-rate 100.0%, model 48.0%, market 37.3%)
- **Larry Rhoden**: 4.3% (first-round avg 21.3%, runoff make-rate 3.6%, model 2.3%, market 10.3%)
- **Jon Hansen**: 1.3% (first-round avg 18.2%, runoff make-rate 0.1%, model 0.0%, market 5.1%)

## Electorate Takeaways

- The electorate skews older: voters age 50+ make up 61.4% of the April 2026 likely GOP electorate.
- West River is the largest regional bloc at 32.0% of likely GOP primary voters.
- The electorate is modestly male: Male voters account for 55.8%.

## Uncertainty Drivers

- Runoff risk is the biggest uncertainty: the model sends the race to a runoff 70.0% of the time.
- Markets do not dramatically disagree with the model leader.
- Scenario sensitivity remains meaningful: 2 different winners appear across the scenario set.

## Scenario Summary

- Baseline turnout: Toby Doeden (49.1%), runoff 70.0%
- Older electorate overperformance: Dusty Johnson (57.2%), runoff 58.7%
- Male-heavy turnout: Dusty Johnson (56.4%), runoff 54.5%
- West River overperformance: Dusty Johnson (50.7%), runoff 64.2%
- Anti-establishment consolidation: Toby Doeden (78.5%), runoff 92.6%
- Establishment recovery: Dusty Johnson (71.6%), runoff 37.9%

## Poll Input

- Mason-Dixon Polling and Strategy (2025-10-20 00:00:00): Johnson 28 / Doeden 15 / Rhoden 27 / Hansen 10 / Undecided 21 | weight 0.013
- Public Opinion Strategies (2026-03-05 00:00:00): Johnson 33 / Doeden 16 / Rhoden 28 / Hansen 10 / Undecided 13 | weight 0.030
- Emerson College Polling (2026-03-09 00:00:00): Johnson 28 / Doeden 18 / Rhoden 17 / Hansen 14 / Undecided 23 | weight 0.167
- Mason-Dixon Polling and Strategy (2026-04-11 00:00:00): Johnson 34 / Doeden 17 / Rhoden 17 / Hansen 18 / Undecided 14 | weight 0.390
- Emerson College Polling (2026-05-19 00:00:00): Johnson 23 / Doeden 26 / Rhoden 19 / Hansen 17 / Undecided 15 | weight 0.698
- Meeting Street Insights (2026-05-20 00:00:00): Johnson 19 / Doeden 22 / Rhoden 23 / Hansen 21 / Undecided 15 | weight 0.136

## Candidate Feature Table

candidate,poll_avg,adjusted_vote_mean,raised_usd,self_funding_share,net_gop_approval,ensemble_score
Dusty Johnson,26.443,28.578,3700000,0.0,-10.0,1.186
Toby Doeden,21.937,22.31,2000000,1.0,0.0,0.207
Larry Rhoden,18.859,17.993,571000,0.0,-13.0,-0.481
Jon Hansen,17.096,15.383,355000,0.0,0.0,-0.952

## Provenance Tiers

- Verified datasets: 11
- Inferred datasets: 3
- Experimental datasets: 1

## Validation

- baseline_probabilities_sum_to_one: pass
- runoff_pair_probabilities_match_runoff_rate: pass
- market_overlay_within_cap: pass
- source_manifest_includes_modeled_inputs: pass
- scenario_baseline_turnout_probabilities_sum_to_one: pass
- scenario_older_electorate_probabilities_sum_to_one: pass
- scenario_male_heavy_probabilities_sum_to_one: pass
- scenario_west_river_probabilities_sum_to_one: pass
- scenario_anti_establishment_probabilities_sum_to_one: pass
- scenario_establishment_recovery_probabilities_sum_to_one: pass

## Caveats

- This is a transparent hybrid model, not a black-box trained on a massive historical gubernatorial-primary dataset.
- Internal polling is downweighted.
- Prediction markets are used only as a light overlay on final nomination odds, not as the main forecast engine.
- County-level turnout baselines are included for reference, but current county-level candidate preference polling remains limited.
- If a major endorsement or scandal lands after May 28, 2026, the forecast should be rerun.