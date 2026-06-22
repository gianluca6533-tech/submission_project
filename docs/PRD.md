# PRD: Weather, Environment, and Performance in International Football

Status: ready-for-agent
Label: ready-for-agent

## Problem Statement

The project needs a clear, implementable product definition for a Big Data Engineering course project about men's international football. The user has a promising Client Brief and a domain glossary, but needs the work shaped into an agent-ready PRD that can later be broken into implementation issues.

The project must satisfy course requirements while staying realistic: at least three data sources, Kafka, Spark, persisted transformed results, visualizations, data-flow documentation, and Jupyter notebook documentation. The biggest risk is over-scoping the analysis with hard-to-get Detail Match Metrics or treating the Kafka stream as fake live data instead of a well-defined Historical Match Replay.

## Solution

Build a data engineering and analysis project that studies where major men's international tournament matches are especially weather-extreme and how Weather Condition Flags and Environmental Conditions relate to Performance Patterns.

The solution has two levels:

Level 1 is a scoped broad historical analysis. It uses major final-tournament matches from 1980 onward as the backbone, enriches Team Match records with Open-Meteo weather and Altitude Context, joins Team Strength from World Football Elo Ratings, and computes transparent match-performance metrics such as Regulation Points, goal difference, result category, draw flag, and Upset context.

Level 2 is a streaming case study. It uses one or two manually selected Replay Case Matches and produces one Replay Minute event at a time to Kafka. Spark reads the Kafka stream and transforms it into streaming outputs for a presentation-friendly Historical Match Replay where Match State and Replay Weather State change over time.

The project should avoid causal claims, avoid making modeled expected points the core metric, and treat Detail Match Metrics as optional until source coverage is proven.

## Analysis Story Chapters

The broad analysis should be told through three chapters:

1. Where is major tournament football weather-extreme?
   - Identify the hottest, most humid, rainiest, and highest-altitude matches, venues, countries, tournaments, and time periods in the scoped major-tournament dataset.
   - Use Match-Day Weather Context: daily maximum temperature, daily maximum apparent temperature, daily precipitation sum, humidity, and altitude.
2. Do weather-extreme match days look different on the pitch?
   - Compare Weather Condition Flags with Regulation Points, goal difference, total goals, draw rate, and goal timing where available.
   - Treat results as associations, not causal effects.
3. Are Favorites less stable under difficult conditions?
   - Use Team Strength, Elo Difference, Favorite/Balanced/Underdog grouping, and Upset context.
   - Compare whether hot, rainy, humid, or high-altitude contexts show different upset rates or smaller score margins.

## User Stories

1. As a course student, I want a clear research question, so that I can explain the project purpose quickly.
2. As a course student, I want the project to satisfy the required file, REST API, and web-scraped data sources, so that it meets the assignment constraints.
3. As a course student, I want Kafka to have a meaningful role, so that the streaming requirement feels connected to the football story.
4. As a course student, I want Spark to read and process Kafka events, so that the project demonstrates distributed stream processing.
5. As a course student, I want transformed outputs persisted, so that notebooks and visualizations do not depend on re-running every upstream step.
6. As a course student, I want Jupyter notebooks to document the pipeline, so that evaluators can follow the project end to end.
7. As a project reviewer, I want a data-flow diagram, so that I can understand sources, transformations, Kafka, Spark, storage, and outputs at a glance.
8. As a project reviewer, I want the project to avoid causal claims, so that the analysis remains statistically honest.
9. As a data analyst, I want each football match represented as Team Match records, so that both teams can be analyzed symmetrically.
10. As a data analyst, I want Regulation Points computed for each Team Match, so that performance can be compared consistently.
11. As a data analyst, I want goal difference computed for each Team Match, so that score margin can complement points.
12. As a data analyst, I want total goals and draw flags, so that Weather Condition Flags can be compared against match style and outcome distribution.
13. As a data analyst, I want Team Strength joined to Team Match records, so that Weather Condition Flag comparisons are not interpreted without opponent context.
14. As a data analyst, I want Elo Difference computed, so that Favorite, balanced, and Underdog context can be represented transparently.
15. As a data analyst, I want Upset context computed with a simple rule, so that surprising outcomes can be compared across Weather Condition Flags.
16. As a data analyst, I want non-exclusive Weather Condition Flags such as hot, rainy, humid, mild, and missing weather, so that environmental patterns can be compared clearly.
17. As a data analyst, I want Weather Condition Flag thresholds validated after profiling, so that categories are not empty or misleading.
18. As a data analyst, I want Altitude Context included separately from Weather Condition Flags, so that elevation can be studied without pretending it is weather.
19. As a data analyst, I want broad weather sample sizes profiled, so that weak categories can be marked or combined carefully.
20. As a data engineer, I want match locations geocoded and cached, so that Open-Meteo calls are reproducible and not repeated unnecessarily.
21. As a data engineer, I want team-name mappings between sources, so that match data, Elo data, and optional detail sources can be joined reliably.
22. As a data engineer, I want source-specific raw data kept separate from transformed outputs, so that the pipeline is debuggable.
23. As a data engineer, I want enrichment outputs persisted in a columnar format, so that later analysis is faster.
24. As a data engineer, I want CSV exports for presentation visuals, so that notebooks and slides can use simple artifacts.
25. As a streaming-demo viewer, I want a Historical Match Replay, so that I can see Kafka events arrive in a meaningful football scenario.
26. As a streaming-demo viewer, I want one Replay Minute per event, so that the stream is easy to understand.
27. As a streaming-demo viewer, I want Replay Weather State included in each Replay Minute, so that weather changes are visible during the match.
28. As a streaming-demo viewer, I want Match State included in each Replay Minute, so that score and leader changes are visible during the match.
29. As a streaming-demo viewer, I want goal events flagged in the replay stream, so that scoring moments can be highlighted on charts.
30. As a data engineer, I want Replay Case Matches to require a Reliable Kickoff Window, so that hourly weather values can be aligned honestly.
31. As a data engineer, I want Replay Case Matches to be manually selected, so that the demo can prioritize storytelling and available data.
32. As a project reviewer, I want Replay Case Matches labeled as non-representative, so that I do not confuse them with the broad analysis.
33. As a course student, I want cluster connection information documented without real credentials, so that Spark and Kafka setup is repeatable and safe.
34. As a course student, I want environment variables for Spark and Kafka, so that code can run locally or on the course cluster without hard-coded credentials.
35. As a data analyst, I want Detail Match Metrics evaluated separately, so that possession, passes, and shots can be added only if source coverage is good.
36. As a data analyst, I want a clear threshold for using Detail Match Metrics in broader analysis, so that a tiny sample is not over-sold.
37. As a data analyst, I want distance-covered and tracking metrics treated as out of MVP, so that the project does not depend on hard-to-get commercial data.
38. As a presentation author, I want broad-analysis visuals and replay visuals, so that the final story combines statistical overview with an engaging stream demo.
39. As a future implementation agent, I want decisions and out-of-scope items explicit, so that implementation can proceed without reopening settled questions.
40. As a future implementation agent, I want test seams identified, so that the project can be built incrementally with reliable checks.

## Implementation Decisions

- The project uses a two-level structure: broad historical analysis plus streaming case study.
- The main unit of analysis is Team Match.
- The broad historical analysis uses a Major Tournament Analysis Dataset rather than all available international matches.
- The Major Tournament Analysis Dataset includes valid matches from 1980 onward in `FIFA World Cup`, `UEFA Euro`, `African Cup of Nations`, `Copa América`, and `AFC Asian Cup`.
- With the current local `results.csv`, this scope contains 2628 valid matches and creates 5256 Team Match records.
- Friendlies, qualification matches, and smaller regional tournaments are excluded from the broad-analysis scope.
- Open-Meteo provides weather variables, geocoding support, time zone information, and elevation for Altitude Context.
- World Football Elo Ratings provides Team Strength and supports Elo Difference.
- Team Strength is required context, but the project story is Match-Day Weather Context, Weather Condition Flags, and Environmental Conditions rather than only Favorites and Underdogs.
- The MVP does not use modeled expected points or Elo-adjusted points as core metrics.
- Match performance metrics include Regulation Points, goal difference, result category, total goals, draw flag, and Upset context.
- MVP strength context uses a small number of transparent groups such as Favorite, balanced, and Underdog.
- Broad weather analysis uses daily maximum temperature, daily maximum apparent temperature, and daily precipitation sum because the main match CSV has dates but no kickoff times.
- Weather Condition Flags remain separate for hot, rainy, and humid conditions; windy and compound extreme are out of MVP unless later profiling makes them useful.
- Initial weather thresholds are candidates and must be validated after data profiling.
- Rainy Match classification should use meaningful precipitation rather than trace measurement.
- Altitude Context is included separately from Weather Condition Flags.
- Historical Match Replay is the Kafka/Spark streaming feature.
- Kafka should stream Replay Minute events rather than pretending to stream live matches.
- Replay Case Matches are manually selected for storytelling and data availability, not statistical representation.
- A Replay Case Match requires reliable match date, location, Reliable Kickoff Window, hourly weather, and enough Match State data to build a timeline.
- Replay Weather State should use hourly weather observations when available and aligned to the Reliable Kickoff Window.
- Spark reads the Replay Minute stream and writes transformed replay outputs for visualization.
- Kafka and Spark cluster connection values are documented in the Client Brief without real credentials.
- Detail Match Metrics are optional and should be promoted into broader analysis only if at least about 100 matches can be cleanly mapped.
- Detail Match Metrics below that coverage threshold can still enrich Replay Case Matches or a small case study.
- Physical tracking metrics such as distance covered, sprint distance, and high-intensity running are out of MVP unless a clean source exists for selected Replay Case Matches.
- Notebooks should document ingestion, weather enrichment, Team Strength enrichment, broad analysis, streaming replay, and visualization.
- Persisted outputs should support both reproducible notebooks and presentation visuals.
- The final project should include a data-flow diagram showing source data, enrichment, Kafka, Spark, persistence, and notebooks.

## Testing Decisions

- Good tests should check externally visible behavior: input records, output records, schemas, row counts, category assignment, joins, stream transformations, and persisted artifacts.
- Tests should avoid asserting internal helper structure when the same behavior can be validated through a higher-level pipeline seam.
- The highest broad-analysis seam is: raw or fixture match records plus fixture weather and Elo records produce enriched Team Match outputs with correct metrics.
- The highest streaming seam is: fixture Replay Minute records are produced to the Kafka-compatible interface, read by Spark-compatible processing, and transformed into expected replay outputs.
- The ingestion seam should validate that raw match files produce normalized match records with stable dates, teams, scores, tournaments, locations, and neutral flags.
- The Team Match seam should validate that each match creates two Team Match records with mirrored team/opponent fields and correct Regulation Points.
- The geocoding/weather seam should validate cached location handling, weather-cache method changes, and Weather Condition Flag assignment from representative weather observations.
- The Team Strength seam should validate name mapping, year-level lookup, and Elo Difference calculation.
- The performance-metrics seam should validate goal difference, total goals, draw flag, Favorite/Underdog grouping, and Upset context.
- The replay-builder seam should validate that a Replay Case Match produces one Replay Minute per minute with correct Match State progression.
- The replay-weather seam should validate mapping from Replay Minute to hourly Replay Weather State.
- The Spark processing seam should validate that replay stream input produces current Match State, score timeline, weather timeline, and goal-event outputs.
- The persistence seam should validate that transformed broad-analysis and replay outputs can be written and read back without schema loss.
- The visualization-data seam should validate that exported tables contain the columns needed for planned charts.
- Since the repo currently contains documentation only, there is no prior test suite. The first implementation slice should establish lightweight fixture-based tests around transformation behavior before adding network or cluster-dependent checks.
- Network/API calls, web scraping, Kafka cluster access, and Spark cluster access should be tested through small integration checks separately from deterministic transformation tests.
- Cluster-dependent tests should be documented as smoke tests because they require VPN and course infrastructure.

## Out of Scope

- Causal claims that weather directly causes match outcomes.
- Exact stadium-level weather when only city-level or nearby weather observations are available.
- Treating Replay Case Matches as representative samples.
- Treating the broad analysis as a study of every available international match.
- Using current Elo values retroactively for historical matches.
- Making expected-points or Elo-adjusted-points metrics the MVP analytical anchor.
- Full prediction modeling as the main project objective.
- Commercial data sources.
- Full tracking-data analysis across historical international matches.
- Distance-covered, sprint-distance, or high-intensity-running metrics unless a clean source exists for selected Replay Case Matches.
- Overbuilding Detail Match Metrics before source coverage and mapping quality are known.
- Hard-coding real course credentials or group passwords into the repo.

## Further Notes

- The PRD follows the domain vocabulary defined in the project glossary.
- The current Client Brief is the best source for narrative, data sources, planned metrics, and course requirement mapping.
- The Client Brief's cluster connection section should be used when implementing Kafka, Spark, and JupyterHub integration.
- This PRD is stored locally because the workspace is not currently a Git repository and has no GitHub remote.
- Future work should probably split this PRD into implementation issues for ingestion, weather enrichment, Elo scraping, broad analysis, replay stream construction, Spark processing, visualization, notebooks, and documentation.
