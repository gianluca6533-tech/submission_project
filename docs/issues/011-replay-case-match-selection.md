# Replay Case Match Selection

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Select one or two Replay Case Matches that can support a clear Historical Match Replay with meaningful weather context and Match State changes.

## Work

- Generate candidate matches from the scoped Major Tournament Analysis Dataset with interesting Weather Condition Flags, Match-Day Weather Context, or Environmental Conditions.
- Check whether each candidate has reliable date, location, and kickoff information.
- Check whether hourly Open-Meteo weather can be aligned to the Reliable Kickoff Window.
- Check whether goals or other Match State data are available.
- Include Detail Match Metrics if the coverage review finds useful data for the candidate matches.
- Add `notebooks/011_replay_case_match_selection.ipynb` comparing candidate matches and explaining the final recommendation.

## Done when

- [ ] Candidate Replay Case Matches are listed with date, tournament, location, Weather Condition Flags, and available Match State data.
- [ ] Reliable Kickoff Window status is shown for each candidate.
- [ ] Hourly weather availability is checked for each candidate.
- [ ] Detail Match Metrics availability is shown where relevant.
- [ ] One or two final Replay Case Matches are selected.
- [ ] `notebooks/011_replay_case_match_selection.ipynb` states that Replay Case Matches are manually selected and not representative samples.

## Needs decision

- Confirm the final Replay Case Match selection.

## Depends on

- [Weather Condition Flag Data Quality and Threshold Review](007-weather-group-data-quality-and-threshold-review.md)
- [World Football Elo Team Strength Enrichment](008-world-football-elo-team-strength-enrichment.md)
- [Detail Match Metrics Coverage Review](010-detail-match-metrics-coverage-review.md)
