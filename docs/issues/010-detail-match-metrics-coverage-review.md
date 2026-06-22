# Detail Match Metrics Coverage Review

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Check whether StatsBomb Open Data or selected match-statistics pages provide enough Detail Match Metrics to support a broader sub-analysis or only Replay Case Matches.

## Work

- Inspect available StatsBomb competitions and matches relevant to the scoped Major Tournament Analysis Dataset.
- Check whether possession, passes, pass accuracy, shots, shots on target, corners, fouls, and cards are available.
- Test whether available match-statistics sources can be mapped cleanly to the Major Tournament Analysis Dataset.
- Count how many matches can be mapped with usable Detail Match Metrics.
- Compare the result against the rough threshold of 100 cleanly mapped matches for a broader sub-analysis.
- Add `notebooks/010_detail_match_metrics_coverage_review.ipynb` documenting coverage, mapping examples, and limitations.

## Done when

- [ ] Candidate Detail Match Metrics sources are documented.
- [ ] Available metrics are listed.
- [ ] Mapping success and failure examples are shown.
- [ ] The number of cleanly mapped matches is reported.
- [ ] `notebooks/010_detail_match_metrics_coverage_review.ipynb` recommends broad sub-analysis, Replay Case Match enrichment only, or excluding Detail Match Metrics.
- [ ] Physical tracking metrics such as distance covered are explicitly marked out of MVP unless a clean source is found.

## Needs decision

- Decide whether Detail Match Metrics will be used for a broader sub-analysis, only for Replay Case Matches, or not at all.

## Depends on

- [Team Match Builder](005-team-match-builder.md)
