# Historical Match Replay Minute Builder

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Build Replay Minute records for selected Replay Case Matches so the Historical Match Replay can be streamed through Kafka.

## Work

- Build one Replay Minute record per match minute for each selected Replay Case Match.
- Attach Replay Weather State from hourly weather observations aligned to the Reliable Kickoff Window.
- Build Match State progression with home score, away score, leader, and goal event flag.
- Include Favorite, balanced, or Underdog context where available.
- Include Detail Match Metrics if they are available for the selected Replay Case Matches.
- Persist Replay Minute outputs as Parquet and CSV.
- Add `notebooks/012_historical_match_replay_minute_builder.ipynb` showing the full replay timeline for each selected match.

## Done when

- [ ] Each selected Replay Case Match has a complete Replay Minute timeline.
- [ ] Replay Weather State changes according to the aligned hourly weather data.
- [ ] Match State changes correctly after goals.
- [ ] Goal event flags are present only for scoring minutes.
- [ ] Replay Minute outputs include the fields needed for Kafka and Spark processing.
- [ ] `notebooks/012_historical_match_replay_minute_builder.ipynb` shows the full replay timeline for each selected Replay Case Match.
- [ ] Parquet and CSV outputs are written and can be loaded back successfully.
- [ ] Tests cover score progression, weather-hour alignment, goal flags, and missing optional Detail Match Metrics.

## Depends on

- [Replay Case Match Selection](011-replay-case-match-selection.md)
