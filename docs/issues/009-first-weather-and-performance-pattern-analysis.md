# First Weather and Performance Pattern Analysis

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Produce the first real broad historical analysis of the scoped Major Tournament Analysis Dataset, Match-Day Weather Context, Weather Condition Flags, Environmental Conditions, Team Strength, and Performance Patterns.

## Work

- Combine Team Match records enriched with Environmental Conditions and Team Strength.
- Restrict the analysis to matches from 1980 onward in FIFA World Cup, UEFA Euro, African Cup of Nations, Copa América, and AFC Asian Cup.
- Structure the broad analysis notebook around three chapters:
  1. where major tournament football is weather-extreme;
  2. whether weather-extreme match days look different in goals, points, draws, and goal timing;
  3. whether Favorites are less stable under difficult conditions.
- Calculate summary tables for Regulation Points, goal difference, total goals, draw rate, late-goal share, and Upset rate by Weather Condition Flag.
- Add comparisons by Favorite, balanced, and Underdog context where sample size allows.
- Add Altitude Context summaries where sample size allows.
- Export analysis-ready Parquet and chart-ready CSV files.
- Add `notebooks/009_first_weather_performance_analysis.ipynb` with careful interpretation of the first results.

## Done when

- [x] The analysis dataset is restricted to the agreed Major Tournament Analysis Dataset and includes both Environmental Conditions and Team Strength context.
- [x] The notebook follows the three agreed analysis chapters.
- [x] Summary tables are available for Weather Condition Flags versus Performance Pattern metrics.
- [x] Sample sizes are shown next to all grouped summaries.
- [x] Small-sample results are clearly labeled.
- [x] `notebooks/009_first_weather_performance_analysis.ipynb` states that the analysis shows associations, not causal proof.
- [x] Chart-ready CSV exports are available.
- [x] Tests cover grouped metric calculations and sample-size handling.

## Depends on

- [Weather Condition Flag Data Quality and Threshold Review](007-weather-group-data-quality-and-threshold-review.md)
- [World Football Elo Team Strength Enrichment](008-world-football-elo-team-strength-enrichment.md)
