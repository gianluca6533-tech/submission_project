# Team Match Builder

Status: needs-update

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Transform scoped valid matches into Team Match records so each national team has its own perspective on the same match.

## Work

- Build two Team Match records for each scoped valid match, one for the home team and one for the away team.
- Include team, opponent, match date, tournament, city, country, neutral-site status, and source match identifiers.
- Include Regulation Points, goal difference, total goals, result category, and draw flag.
- Preserve fields needed for later Weather Condition Flag, Team Strength, and Historical Match Replay enrichment.
- Persist Team Match outputs as Parquet and CSV.
- Add `notebooks/005_team_match_builder.ipynb` that shows real example matches from both team perspectives.

## Done when

- [x] Each scoped valid match produces exactly two Team Match records.
- [x] Team Match outputs include the fields needed for weather, Team Strength, and replay enrichment.
- [x] Regulation Points, goal difference, total goals, result category, and draw flag are present.
- [x] The same real match can be inspected from both teams' perspectives in `notebooks/005_team_match_builder.ipynb`.
- [x] Parquet and CSV outputs are written and can be loaded back successfully.
- [x] Tests cover home and away perspectives for home win, away win, draw, and neutral-site examples.

## Scope Refresh Done When

- [ ] `notebooks/005_team_match_builder.ipynb` builds Team Match outputs from the scoped valid-match audit.
- [ ] Refreshed Team Match outputs contain 5256 rows with the current local `results.csv`, unless source data changes.
- [ ] The notebook labels the output as the Major Tournament Analysis Dataset, not all international matches.

## Depends on

- [Valid Match and Location Audit on Real Data](004-valid-match-and-location-audit-on-real-data.md)

## Comments

- Scope changed after initial completion: Team Match outputs should be rebuilt from the refreshed scoped valid-match audit.
- Extended Team Match construction with source match metadata, home/away source fields, score fields, and enrichment-ready team/opponent/date/location columns.
- Added `save_team_match_outputs`, which writes `team_matches.csv` and `team_matches.parquet` under the processed data directory and can be read back by pandas.
- Added `notebooks/005_team_match_builder.ipynb`; update it so persisted Team Match outputs are built from the scoped Major Tournament Analysis Dataset and display both team perspectives for one source match.
