# Client Brief: Weather, Environment, and Performance in International Football

## Context

This repository is for a Big Data Engineering course project. The course requires a data science project with a strong data-engineering focus: at least three different data sources, Kafka, Spark, persisted transformed results, visualizations, a data-flow diagram, and Jupyter notebook documentation.

The project investigates where major men's international tournament matches take place under especially hot, rainy, or otherwise demanding match-day weather conditions, and how those conditions relate to match outcomes, goal patterns, and favorite or underdog stability. It combines historical match results, historical team-strength context, weather data, and a streaming case study for selected matches.

The project does not claim that weather causes match outcomes. It studies associations between match context and observed performance patterns.

## Project Title

When Conditions Change: Weather, Environment, and Performance in Men's International Football

## Main Research Question

Where and when are major men's international tournament matches especially weather-extreme, and how are those conditions associated with match outcomes, goal patterns, and favorite or underdog stability?

## Core Story

National teams play major tournaments under very different conditions across the world: heat, rain, humidity, altitude, home advantage, neutral venues, and unfamiliar tournament contexts. Because the main match CSV does not provide kickoff times, the broad analysis uses match-day weather context rather than claiming exact kickoff weather.

The main story is broader than favorites and underdogs. Team Strength remains important context, but the project is mainly about weather exposure, environment, and match performance.

Main narrative:

> Major international tournaments are played across very different environments. This project explores which tournament matches were especially hot, rainy, humid, or high-altitude, and whether these match-day conditions are associated with different outcomes, goal patterns, and upset rates.

## Secondary Questions

- Where and when do major tournament matches show the highest daily maximum temperatures, apparent temperatures, or precipitation sums?
- Do Regulation Points, goal difference, total goals, draw rates, or goal timing differ by Weather Condition Flag?
- Are hot, rainy, or humid match days associated with different Performance Patterns?
- Do teams from cooler or temperate regions perform differently in hot or humid conditions?
- Are Favorites less stable under difficult Environmental Conditions?
- Are Upsets more common under specific Weather Condition Flags?
- Does Altitude Context add useful explanatory context beyond Weather Condition Flags?
- Which Replay Case Matches can show weather, Match State, and Detail Match Metrics changing through a Kafka stream?

## Project Structure

The project has two levels.

## Level 1: Broad Historical Analysis

The main analysis uses a focused Major Tournament Analysis Dataset rather than every available international match. The raw CSV files stay complete, but broad analysis is limited to valid final-tournament matches from 1980 onward in:

- `FIFA World Cup`
- `UEFA Euro`
- `African Cup of Nations`
- `Copa América`
- `AFC Asian Cup`

Friendlies, qualification matches, and smaller regional tournaments are excluded from the broad analysis. This keeps the project manageable for a course project, improves match comparability, and still covers a global set of major tournaments.

With the current local `results.csv`, this scope contains these valid match counts after date, score, and location checks:

| Tournament | Matches | Team Matches |
| --- | ---: | ---: |
| FIFA World Cup | 728 | 1456 |
| UEFA Euro | 367 | 734 |
| African Cup of Nations | 722 | 1444 |
| Copa América | 441 | 882 |
| AFC Asian Cup | 370 | 740 |
| Total | 2628 | 5256 |

Main unit of analysis:

- `Team Match`: each football match viewed once from each team's perspective.

Main analytical focus:

- Match-Day Weather Context
- Weather Condition Flags
- Environmental Conditions
- Regulation Points
- goal difference
- total goals and goal timing where available
- result category
- Team Strength
- Elo Difference
- Favorite, Underdog, and Upset context where useful

This level answers the main research question with broad data coverage.

## Level 2: Streaming Case Study

The streaming part uses one or two manually selected Replay Case Matches.

The purpose is to demonstrate the Big Data Engineering pipeline with Kafka and Spark while telling a concrete match story.

Each Replay Case Match should have:

- reliable match date;
- reliable match location;
- Reliable Kickoff Window;
- hourly weather data;
- goal timing or other match-state data;
- optional Detail Match Metrics if available.

Kafka streams one Replay Minute at a time. Each Replay Minute contains weather context and Match State for that minute. Weather values should use hourly Open-Meteo observations when the kickoff window is reliable.

## Course Requirements

The project must satisfy the following course requirements:

1. Define an own data science topic.
2. Use at least three different data sources:
   - file source;
   - REST API source;
   - web-scraped source.
3. Use Kafka for at least one data source.
4. Use Spark to read data from Kafka and process it.
5. Persist analyzed or transformed results.
6. Present and visualize the results.
7. Tell a coherent data story.
8. Visualize the full data flow.
9. Document each step in Jupyter notebooks.
10. Publish the project in a public GitHub repository.

The course emphasizes data engineering more than complex machine-learning models.

## Data Sources

### 1. File Source: International Match Results

Source: `martj42/international_results`

Purpose:

- main historical match dataset;
- match date;
- home team and away team;
- final score;
- tournament;
- city and country;
- neutral venue flag;
- goal scorers and goal minutes where available;
- shootout context where available.

Expected files:

- `results.csv`
- `goalscorers.csv`
- `shootouts.csv`

Role in project:

- backbone of the scoped major-tournament broad analysis;
- source for Team Match records;
- source for basic Match State in replay when suitable.

### 2. REST API Source: Open-Meteo

Source:

- Open-Meteo Historical Weather API
- Open-Meteo Geocoding API

Purpose:

- match-location coordinates;
- time zone;
- elevation for Altitude Context;
- daily maximum temperature for broad analysis;
- daily maximum apparent temperature for broad analysis;
- daily precipitation sum for broad analysis;
- relative humidity as supporting context where useful;
- wind speed and wind gusts as optional supporting context;
- hourly weather only for Replay Case Matches if a Reliable Kickoff Window is available.

Role in project:

- classifies Weather Condition Flags;
- provides Environmental Conditions;
- supports hourly Replay Weather State for selected matches.

### 3. Web-Scraped Source: World Football Elo Ratings

Source: World Football Elo Ratings

Purpose:

- historical Team Strength;
- Elo Difference between a team and its opponent;
- Favorite, Underdog, and balanced-match context.

Role in project:

- required strength context;
- used to avoid interpreting all results without opponent strength;
- not the only story of the project.

Important rule:

- current Elo values must not be applied retroactively to historical matches.

### 4. Optional Detail Source: StatsBomb or Match Statistics Pages

Potential sources:

- StatsBomb Open Data;
- selected match-statistics pages when legally and technically suitable.

Potential Detail Match Metrics:

- possession;
- passes;
- pass accuracy;
- shots;
- shots on target;
- corners;
- fouls;
- cards.

Role in project:

- optional enrichment;
- may support Replay Case Matches;
- may support a broader sub-analysis only if coverage is reliable.

Decision rule:

- If at least about 100 matches can be cleanly mapped to the main dataset, Detail Match Metrics can become a separate sub-analysis.
- If fewer matches can be mapped, they are used only for Replay Case Matches or a small case study.
- Physical tracking metrics such as distance covered, sprint distance, and high-intensity running are out of MVP unless a clean source exists for selected matches.

## Planned Metrics

### Match Performance

- `regulation_points`: 3 for a win, 1 for a draw, 0 for a loss.
- `goal_difference`: team goals minus opponent goals.
- `result_category`: win, draw, or loss.
- `total_goals`: goals scored by both teams.
- `draw_flag`: whether the regulation result is a draw.
- `upset_flag`: whether an Underdog wins or draws against a stronger opponent, using a transparent rule.

### Team-Strength Context

- `team_elo_year`
- `opponent_elo_year`
- `elo_difference`
- `favorite_status`

Recommended MVP strength groups:

- `favorite`
- `balanced`
- `underdog`

The project avoids making modeled expected points the main metric. `expected_points_from_elo` and `elo_adjusted_points` are not part of the MVP because they add a modeled value that is harder to explain.

### Weather and Environmental Context

- `temperature_2m_max_c`
- `apparent_temperature_max_c`
- `relative_humidity_percent`
- `precipitation_sum_mm`
- `wind_speed_kmh`
- `wind_gusts_kmh`
- `weather_conditions`
- `hot_match_flag`
- `rainy_match_flag`
- `humid_match_flag`
- `mild_weather_flag`
- `missing_weather_flag`
- `altitude_m`
- `high_altitude_flag`

MVP Weather Condition Flags:

- `mild`
- `hot`
- `rainy`
- `humid`

Initial threshold candidates:

- `hot`: daily maximum temperature at or above 32 C, or daily maximum apparent temperature at or above 35 C.
- `very_hot`: daily maximum temperature at or above 38 C, or daily maximum apparent temperature at or above 40 C, used as supporting context.
- `rainy`: daily precipitation sum at or above 1.0 mm.
- `humid`: relative humidity at or above 85%.
- `high_altitude`: elevation at or above 2000 m, used as Altitude Context rather than a Weather Condition Flag.

Thresholds should be validated after profiling the real data. If individual Weather Condition Flags have too few matches, they can still be visualized carefully, while broader flags are used for more robust comparisons.

### Optional Detail Match Metrics

- `possession_percent`
- `passes`
- `pass_accuracy_percent`
- `shots`
- `shots_on_target`
- `corners`
- `fouls`
- `yellow_cards`
- `red_cards`

These metrics are optional and depend on source coverage.

## Historical Match Replay

The Kafka/Spark part of the project is a Historical Match Replay.

Purpose:

- demonstrate Kafka streaming;
- show weather and Match State changing over time;
- make the data pipeline visible and presentation-friendly.

Replay Case Match selection:

- manually selected;
- not treated as representative;
- chosen because weather context or match development is interesting;
- must have a Reliable Kickoff Window.

Kafka topic candidate:

- `football.match_replay`

One Replay Minute event should contain fields such as:

- `replay_id`
- `match_id`
- `minute`
- `timestamp_local`
- `home_team`
- `away_team`
- `temperature_c`
- `relative_humidity_percent`
- `precipitation_mm`
- `wind_speed_kmh`
- `wind_gusts_kmh`
- `altitude_m`
- `home_score`
- `away_score`
- `leader`
- `favorite_status`
- `goal_event_flag`
- optional Detail Match Metrics where available

Spark reads the Kafka stream and writes transformed replay outputs, for example:

- current Match State;
- score timeline;
- weather timeline;
- goal events;
- favorite or underdog result position over time;
- optional possession, pass, or shot timeline.

## Cluster Connection Information

The course cluster is only accessible through VPN.

| Service | Connection |
| --- | --- |
| JupyterHub | `http://172.29.16.104:8000/hub/` |
| Spark Master | `spark://172.29.16.102:7077` |
| Kafka Broker | `172.29.16.101:9092` |

BDENG cluster users use the course group number to build the username and password.

| Field | Pattern |
| --- | --- |
| Username | `bdeng-g<group number>` |
| Password | `bdengp<group number>` |

Real group numbers and passwords must stay outside Git. Local development should use environment variables.

```sh
BDENG_GROUP_NUMBER=
BDENG_USERNAME=bdeng-g${BDENG_GROUP_NUMBER}
BDENG_PASSWORD=bdengp${BDENG_GROUP_NUMBER}
SPARK_MASTER_URL=spark://172.29.16.102:7077
KAFKA_BOOTSTRAP_SERVERS=172.29.16.101:9092
JUPYTERHUB_URL=http://172.29.16.104:8000/hub/
```

Kafka producers should use `KAFKA_BOOTSTRAP_SERVERS`. Spark jobs should use `SPARK_MASTER_URL`. Notebooks can document cluster execution through JupyterHub.

## Planned Data Pipeline

1. Load complete raw match CSV files into `data/raw`.
2. Clean match dates, team names, tournament names, city/country values, and neutral-venue flags.
3. Filter the broad-analysis match dataset to valid final-tournament matches from 1980 onward for FIFA World Cup, UEFA Euro, African Cup of Nations, Copa América, and AFC Asian Cup.
4. Build Team Match records for both teams in each scoped match.
5. Geocode match city and country values, with a cached location table.
6. Fetch historical weather data from Open-Meteo.
7. Add Weather Condition Flags and Altitude Context.
8. Scrape historical Team Strength from World Football Elo Ratings.
9. Map team names between match data and Elo data.
10. Join Team Strength and Elo Difference to Team Match records.
11. Compute Regulation Points, goal difference, result category, and Upset context.
12. Profile Weather Condition Flag sample sizes.
13. Decide whether Detail Match Metrics have enough coverage for broad sub-analysis.
14. Select one or two Replay Case Matches.
15. Build Replay Minute records with hourly Replay Weather State and Match State.
16. Produce Replay Minute records to Kafka.
17. Read Kafka stream with Spark.
18. Persist broad analysis outputs and streaming outputs as Parquet, with CSV exports for notebooks and presentation visuals.
19. Create Jupyter notebooks for ingestion, enrichment, analysis, streaming demonstration, and visualization.
20. Create a data-flow diagram covering sources, transformations, Kafka, Spark, storage, and notebooks.

## Expected Visualizations

Broad historical analysis:

- Hottest and rainiest major tournament matches, venues, countries, and tournaments.
- Weather Condition Flag distribution across analyzed Team Matches.
- Average Regulation Points by Weather Condition Flag.
- Goal difference by Weather Condition Flag.
- Total goals, late-goal share, or draw rate by Weather Condition Flag.
- Upset rate by Weather Condition Flag.
- Regulation Points by Favorite/Balanced/Underdog and Weather Condition Flag.
- Heatmap of Weather Condition Flag versus strength context.
- Hot/humid matches by team climate or region proxy.
- Altitude Context comparison where enough data exists.
- Scatter plot of Elo Difference versus goal difference, colored by Weather Condition Flag.

Streaming case study:

- minute-by-minute score timeline.
- weather timeline during Replay Case Match.
- Match State cards that update through the Kafka stream.
- goals overlaid on weather timeline.
- optional possession, pass, or shot timeline if Detail Match Metrics are available.

Course-method alignment:

- Correlation and regression are useful for numeric weather variables and performance metrics.
- Performance evaluation is useful for checking robustness of models or classifications.
- Clustering can be optional for finding groups of similar weather conditions or match profiles.
- KNN and Naive Bayes are not core methods unless a later classification task is added.

## Course Requirement Mapping

| Requirement | Planned Fulfillment |
| --- | --- |
| Own data science topic | Match-day weather extremes and performance patterns in men's international football |
| File/database source | `martj42/international_results` CSV files |
| REST API source | Open-Meteo Historical Weather and Geocoding APIs |
| Web scraping source | World Football Elo Ratings |
| Kafka | Historical Match Replay writes Replay Minute events to Kafka |
| Spark | Spark reads Kafka replay events and processes streaming outputs |
| Persist results | Store transformed broad-analysis and replay outputs in Parquet, plus CSV exports |
| Visualizations | Weather, performance, strength context, altitude context, and replay timelines |
| Data-flow diagram | Diagram in docs or notebook |
| Jupyter documentation | Notebooks for ingestion, weather enrichment, Elo enrichment, analysis, replay, and visualization |
| Public GitHub repo | Repo with notebooks, code, docs, and no secrets |

## Risks

- Team names can differ across match data, Elo data, weather locations, and optional detail sources.
- Historical city and country values may require manual coordinate overrides.
- Weather at city level may not perfectly represent stadium-level conditions.
- The broad CSV source has match dates but no kickoff times; broad analysis therefore uses daily match-day weather context, not exact kickoff weather.
- Some Weather Condition Flags may have small sample sizes.
- Hourly replay weather requires a Reliable Kickoff Window.
- Detail Match Metrics may not map to enough matches for broad analysis.
- Distance-covered and other physical tracking metrics are unlikely to be consistently available from open sources.
- Climate or regional familiarity is only a proxy and must not be overinterpreted.
- Home advantage, travel, tournament importance, and opponent strength can confound comparisons.
- World Football Elo page structure may change and break scraping.

## Decisions Already Made

- The main unit of analysis is Team Match.
- The broad analysis uses a Major Tournament Analysis Dataset: valid matches from 1980 onward in FIFA World Cup, UEFA Euro, African Cup of Nations, Copa América, and AFC Asian Cup.
- Friendlies, qualification matches, and smaller regional tournaments are excluded from the broad-analysis scope.
- The main story is where matches are weather-extreme and how these conditions relate to outcomes, goal patterns, and favorite or underdog stability.
- Team Strength and Elo Difference remain required context.
- `expected_points_from_elo` and `elo_adjusted_points` are not MVP metrics.
- Broad weather analysis uses daily maximum temperature, daily maximum apparent temperature, and daily precipitation sum instead of daily mean temperature.
- Weather Condition Flags stay separate for hot, rainy, and humid conditions.
- Altitude Context is included as an environmental context variable.
- Kafka is used for Historical Match Replay, not as a fake live match feed.
- Replay Case Matches are manually selected and not treated as representative samples.
- Replay uses one event per Replay Minute.
- Replay Weather State should use hourly weather data when a Reliable Kickoff Window exists.
- Detail Match Metrics remain optional until source coverage and mapping quality are known.
- Spark, Kafka, and JupyterHub cluster connection details are documented in this Client Brief without real credentials.

## Decisions Still Needed

- Exact Weather Condition Flag thresholds after data profiling.
- Final high-altitude threshold.
- Exact Favorite/Balanced/Underdog Elo Difference thresholds.
- Which matches qualify as Replay Case Matches.
- Whether StatsBomb or scraped match-stat pages provide enough Detail Match Metrics.
- Which notebooks and scripts form the final project structure.
- Group number and local `.env` values, kept outside Git.
