# Open-Meteo Environmental Conditions Enrichment

Status: needs-update

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Enrich scoped Team Match records with Open-Meteo weather data and Altitude Context so Environmental Conditions can be analyzed.

## Work

- Use geocoding to map match city and country values to coordinates, time zone, and elevation.
- Cache geocoding results so repeated runs do not repeat the same lookups.
- Fetch match-day historical weather observations for scoped match locations and dates.
- Add daily maximum temperature, daily maximum apparent temperature, mean relative humidity, precipitation sum, wind speed, wind gusts, and altitude.
- Add non-exclusive Weather Condition Flags for hot, humid, rainy, mild, missing weather, and high-altitude context.
- Version the weather-cache method so old daily-mean weather cache rows are refetched instead of reused as daily-maximum weather.
- Persist enriched Team Match outputs as Parquet and CSV.
- Add `notebooks/006_open_meteo_environmental_conditions.ipynb` showing example enriched matches and summary counts.

## Done when

- [x] Geocoding results are cached and can be reused.
- [x] Weather data can be fetched for the scoped Major Tournament Analysis Dataset, with a deterministic development sample allowed when avoiding repeated API calls.
- [x] Enriched Team Match outputs include weather variables and Altitude Context.
- [x] Weather Condition Flag fields are present.
- [x] Failed or missing weather lookups are documented with reasons.
- [x] `notebooks/006_open_meteo_environmental_conditions.ipynb` shows example enriched matches and Environmental Conditions summary counts.
- [x] Parquet and CSV outputs are written and can be loaded back successfully.
- [x] Tests cover Weather Condition Flag assignment from controlled weather observations.

## Scope Refresh Done When

- [ ] `notebooks/006_open_meteo_environmental_conditions.ipynb` loads scoped Team Match outputs.
- [ ] Broad-analysis weather fields use daily maximum temperature, daily maximum apparent temperature, and daily precipitation sum.
- [ ] Refreshed enriched outputs are clearly labeled as scoped major-tournament outputs.

## Depends on

- [Team Match Builder](005-team-match-builder.md)

## Comments

- Scope changed after initial completion: enriched weather outputs should be refreshed from scoped Team Match records, using daily maximum temperature and daily maximum apparent temperature for broad heat context.
