# Raw CSV Source Inspection

Status: done

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Load the `martj42/international_results` CSV files and document what the file source contains before building Weather Condition Flag, Team Match, and Performance Pattern metrics on top of it.

## Work

- Load `results.csv`, `goalscorers.csv`, and `shootouts.csv` from the configured raw-data location.
- Check row counts, columns, date ranges, missing values, and sample records.
- Confirm which fields are available for match dates, teams, scores, tournaments, locations, neutral-site status, goal minutes, own goals, penalties, and shootouts.
- Identify fields needed later for Team Match records and Historical Match Replay.
- Save a small inspection summary in the processed data area.
- Add `notebooks/002_raw_csv_source_inspection.ipynb` showing the loaded source data and the inspection summary.

## Done when

- [x] The three source CSV files can be loaded in the project environment.
- [x] `notebooks/002_raw_csv_source_inspection.ipynb` shows row counts, columns, date ranges, and sample rows for each file.
- [x] Missing or unclear fields are documented.
- [x] Fields needed for Team Match records and Replay Case Matches are identified.
- [x] The inspection summary is saved as a reproducible output.
- [x] The raw data itself is not committed to the repository.

## Depends on

- [Runnable Project Environment](001-runnable-project-environment.md)

## Comments

- Implemented fixture-backed raw CSV loading and inspection helpers for `results.csv`, `goalscorers.csv`, and `shootouts.csv`.
- Added `notebooks/002_raw_csv_source_inspection.ipynb`, which downloads missing raw CSV files to `data/raw/`, inspects them, and writes `raw_csv_inspection_summary.json`.
- No raw data files were added to the repository.
