# World Football Elo Team Strength Enrichment

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Scrape or load World Football Elo Ratings and enrich Team Match records with Team Strength and Elo Difference.

## Work

- Investigate the World Football Elo Ratings structure needed for historical Team Strength.
- Scrape annual World Football Elo Ratings TSV files from `eloratings.net`.
- Persist the scraped raw Elo source as `data/raw/world_football_elo_ratings.csv`.
- Extract year-level Team Strength values for national teams.
- Build or update a team-name mapping between the match source and Elo source.
- Add year-dependent historical Elo lookup names for teams whose CSV names differ from historical Elo names.
- Join team and opponent Team Strength to Team Match records.
- Calculate Elo Difference.
- Add Favorite, balanced, and Underdog context using transparent thresholds.
- Add Upset context based on Underdog wins or draws.
- Persist enriched outputs as Parquet and CSV.
- Add `notebooks/008_world_football_elo_enrichment.ipynb` showing mapping quality, sample enriched matches, and missing Elo coverage.

## Done when

- [x] Historical Team Strength values can be loaded reproducibly.
- [x] Historical Team Strength values are scraped from World Football Elo Ratings, not demo data.
- [x] Scraped raw Elo values are persisted as `data/raw/world_football_elo_ratings.csv`.
- [x] Current Elo values are not applied retroactively to older matches.
- [x] Team-name mapping gaps are reported.
- [x] Historical CSV-to-Elo name changes are handled without changing the original Team Match team labels.
- [x] Team Match outputs include team Elo, opponent Elo, Elo Difference, strength context, and Upset context.
- [x] Missing Elo joins are documented with examples.
- [x] `notebooks/008_world_football_elo_enrichment.ipynb` shows mapping quality, sample enriched matches, and missing Elo coverage.
- [x] Parquet and CSV outputs are written and can be loaded back successfully.
- [x] Tests cover successful joins, missing mapping, Elo Difference, strength grouping, and Upset context.

## Implementation notes

- The scraper loads `en.teams.tsv` plus annual `YYYY.tsv` rating files from World Football Elo Ratings.
- The current local scrape covers 1980 through 2026 and produced 10602 rating rows.
- The Team Match join keeps original CSV labels such as `Germany`, `Russia`, `DR Congo`, and `Serbia`, but uses year-dependent `elo_team` lookup labels such as `West Germany`, `Soviet Union`, `Zaire`, `Yugoslavia`, and `Serbia and Montenegro`.
- The current Team Match join writes `data/processed/team_strength` and has 100.0 percent complete Elo coverage for the scoped Team Match output.
- Remaining missing Elo joins are documented in `missing_elo_joins.csv`; the current scoped output has no missing Elo rows beyond the header.

## Depends on

- [Team Match Builder](005-team-match-builder.md)
