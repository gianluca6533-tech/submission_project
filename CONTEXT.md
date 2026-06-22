# Weather, Strength, and Performance in International Football

This context defines the core analytical language for a data science project about men's international football, team strength, match weather, and performance outcomes.

## Analysis Scope

The broad analysis uses a focused Major Tournament Analysis Dataset rather than
all available international matches. The raw CSV files remain complete, but
Team Match construction and broad weather/performance analysis should focus on
matches from 1980 onward in these final tournaments:

- `FIFA World Cup`
- `UEFA Euro`
- `African Cup of Nations`
- `Copa América`
- `AFC Asian Cup`

Friendlies, qualification matches, and smaller regional tournaments are out of
the broad-analysis scope. This keeps the project manageable for the course,
improves comparability between matches, and still covers major tournaments
across Europe, Africa, South America, Asia, and the global World Cup.

With the current local `results.csv`, this scope contains 2628 valid football
matches after date, score, and location checks, creating 5256 Team Match
records.

## Language

**Major Tournament Analysis Dataset**:
The scoped broad-analysis dataset containing valid final-tournament matches
from 1980 onward for FIFA World Cup, UEFA Euro, African Cup of Nations, Copa
América, and AFC Asian Cup.
_Avoid_: All matches, full international football history

**Team Match**:
A match viewed from the perspective of one national team, so each football match creates one Team Match for each participating team.
_Avoid_: Match row, team perspective row

**Regulation Points**:
The points a team earns from the regulation result of a match: three for a win, one for a draw, and zero for a loss.
_Avoid_: Final points, match points

**Performance Pattern**:
A recurring relationship between match context and observed results, such as points, goal difference, goals, draw rate, or upset rate.
_Avoid_: Performance effect, causal impact

**Team Strength**:
The estimated competitive strength of a national team at the relevant time, represented by historical Elo values in this project.
_Avoid_: Quality, power level, ranking

**Elo Difference**:
The difference between a team's Team Strength and its opponent's Team Strength before a match.
_Avoid_: Strength gap, power difference

**Favorite**:
A team whose Team Strength is meaningfully higher than its opponent's Team Strength before a match.
_Avoid_: Better team, expected winner

**Underdog**:
A team whose Team Strength is meaningfully lower than its opponent's Team Strength before a match.
_Avoid_: Weaker team, outsider

**Upset**:
A result where an Underdog wins or draws against a stronger opponent.
_Avoid_: Surprise, unexpected result

**Weather Condition Flag**:
A non-exclusive indicator describing whether a Team Match was played in a relevant weather condition, such as hot, humid, rainy, mild, or missing weather.
_Avoid_: Weather class, climate label, exclusive weather group

**Match-Day Weather Context**:
The daily weather context attached to a Team Match when no reliable kickoff time is available. For broad analysis, heat is represented by daily maximum temperature and daily maximum apparent temperature, and rain is represented by daily precipitation sum.
_Avoid_: Kickoff weather, exact match temperature

**Mild Weather**:
A Team Match where no hot, humid, or rainy condition is active and weather data is available.
_Avoid_: Normal weather, good weather

**Rainy Match**:
A Team Match where precipitation is large enough to represent a meaningful playing condition rather than a trace measurement.
_Avoid_: Wet match, rain flag

**Altitude Context**:
The elevation of a match location above sea level, used as an environmental context variable rather than a Weather Condition Flag.
_Avoid_: Height effect, altitude weather

**Environmental Conditions**:
The match context formed by Weather Condition Flags and Altitude Context.
_Avoid_: Weather effects, external factors

**Significant Weather Match**:
A match selected for closer analysis because one or more Weather Condition Flags represent a clear weather condition such as heat, rain, or humidity.
_Avoid_: Interesting match, special match

**Replay Case Match**:
A manually selected match used in the Historical Match Replay because its weather context or match development is useful for demonstration and storytelling.
_Avoid_: Representative match, sampled match

**Reliable Kickoff Window**:
A match time window that is specific enough to align Replay Minutes with hourly weather observations for a Replay Case Match.
_Avoid_: Approximate time, match time

**Historical Match Replay**:
A replay of a historical match as an ordered stream of observations, used to show how weather context and match state develop during the match.
_Avoid_: Live match, real-time match

**Replay Minute**:
One ordered observation in a Historical Match Replay, representing the weather context and Match State for a single minute of a Replay Case Match.
_Avoid_: Tick, frame, live minute

**Replay Weather State**:
The weather observation attached to a Replay Minute, using time-varying weather values when a reliable match time window is available.
_Avoid_: Static weather, weather label

**Match State**:
The current competitive situation of a match at a given minute, including score, leading team, and result position for the stronger or weaker team.
_Avoid_: Game situation, live status

**Detail Match Metrics**:
Team-level match statistics such as possession, passes, shots, corners, fouls, and cards that may enrich Replay Case Matches or the broader analysis when source coverage is reliable.
_Avoid_: Advanced stats, performance data
