# Weather Condition Flag Data Quality and Threshold Review

Status: needs-update

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Review real Weather Condition Flag sample sizes and finalize the thresholds used for hot, rainy, humid, mild, missing weather, and high-altitude context.

## Work

- Profile the distribution of daily maximum temperature, daily maximum apparent temperature, precipitation sum, humidity, wind speed, wind gusts, and altitude.
- Count Team Matches for each Weather Condition Flag.
- Check whether `very_hot` has enough data to keep separate or should remain supporting context.
- Keep windy and compound extreme out of MVP unless later profiling shows they add a useful story.
- Add `notebooks/007_weather_group_threshold_review.ipynb` explaining threshold choices and sample-size limitations.
- Update project documentation if thresholds change.

## Done when

- [x] Weather variable distributions are shown in `notebooks/007_weather_group_threshold_review.ipynb`.
- [x] Weather Condition Flag counts are reported for the broad historical analysis.
- [x] Thresholds for hot, rainy, humid, and high altitude are documented.
- [x] Small-sample Weather Condition Flags are clearly marked.
- [x] `notebooks/007_weather_group_threshold_review.ipynb` avoids overinterpreting Weather Condition Flags with weak sample sizes.
- [x] Final thresholds are reflected in the reusable enrichment logic.

## Scope Refresh Done When

- [ ] `notebooks/007_weather_group_threshold_review.ipynb` profiles the scoped Major Tournament Analysis Dataset.
- [ ] Weather Condition Flag counts are recalculated for the scoped Team Match outputs.
- [ ] Small-sample notes reflect the scoped dataset rather than prior all-match or sample outputs.

## Needs decision

- Decision: Use daily maximum temperature and daily maximum apparent temperature for broad heat context because the main CSV has no kickoff times. Keep hot at 32 C daily maximum temperature or 35 C daily maximum apparent temperature, rainy at 1.0 mm daily precipitation sum, humid at 85 percent relative humidity, and high altitude at 2000 m. Treat very hot as supporting context, not a separate main flag, unless later scoped-dataset profiling shows enough Team Matches.

## Depends on

- [Open-Meteo Environmental Conditions Enrichment](006-open-meteo-environmental-conditions-enrichment.md)

## Comments

- Scope changed after initial completion: threshold review counts should be rerun against the scoped Major Tournament Analysis Dataset.
