# Valid Match and Location Audit on Real Data

Status: needs-update

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Use the real source files to identify which matches are valid for the scoped Major Tournament Analysis Dataset and which matches need location cleanup before Open-Meteo enrichment.

## Work

- Apply the main analysis window selected for the project: matches from `1980-01-01` onward.
- Apply the broad-analysis tournament scope: `FIFA World Cup`, `UEFA Euro`, `African Cup of Nations`, `Copa América`, and `AFC Asian Cup`.
- Check which match records have usable dates, teams, scores, tournaments, city, country, and neutral-site values.
- Identify matches with missing or ambiguous location values.
- Identify city and country values that likely need manual coordinate overrides.
- Count excluded matches and categorize them by reason.
- Save the valid-match and location-audit output for later pipeline steps.
- Add `notebooks/004_valid_match_audit.ipynb` explaining the data-quality choices.

## Done when

- [x] The audit reports total matches in the main analysis window and scoped tournament set.
- [x] The audit reports valid match count and excluded match count.
- [x] Excluded matches are grouped by clear exclusion reason.
- [x] Location problems are listed with examples.
- [x] Manual coordinate override candidates are saved for later review.
- [x] `notebooks/004_valid_match_audit.ipynb` shows examples of valid and excluded records.
- [x] The audit output is saved as a reproducible processed result.
- [x] Tests cover records with complete data, missing score, missing location, ambiguous location, and neutral-site values.

## Scope Refresh Done When

- [ ] `notebooks/004_valid_match_audit.ipynb` uses `1980-01-01` as the analysis start date.
- [ ] The valid-match audit applies the five-tournament Major Tournament Analysis Dataset filter.
- [ ] Refreshed outputs report 2628 scoped valid matches with the current local `results.csv`, unless source data changes.

## Depends on

- [Raw CSV Source Inspection](002-raw-csv-source-inspection.md)
- [Team Match and Performance Rules as Tested Core Logic](003-team-match-and-performance-rules-tested-core-logic.md)

## Comments

- Scope changed after initial completion: the audit notebook and persisted outputs should be refreshed for the `1980-01-01` five-tournament Major Tournament Analysis Dataset.
- Added `audit_valid_matches` and `save_valid_match_location_audit` for results CSV quality checks.
- The audit writes `summary.json`, valid/excluded match CSVs, exclusion-reason counts, location problems, and manual coordinate override candidates under `data/processed/valid_match_location_audit` when raw data is present.
- Added `notebooks/004_valid_match_audit.ipynb`; update it to document the current `1980-01-01` analysis-window choice, the five-tournament broad-analysis scope, and valid, excluded, and override-candidate examples.
