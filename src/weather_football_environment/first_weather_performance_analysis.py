"""First broad weather and performance pattern analysis outputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from weather_football_environment.environment import configured_data_dirs


MAJOR_TOURNAMENTS = {
    "FIFA World Cup",
    "UEFA Euro",
    "African Cup of Nations",
    "Copa América",
    "AFC Asian Cup",
}

ANALYSIS_START_DATE = "1980-01-01"

JOIN_KEYS = ["source_match_id", "date", "team", "opponent"]

STRENGTH_CONTEXT_COLUMNS = [
    "match_year",
    "elo_team",
    "opponent_elo_team",
    "team_elo",
    "team_elo_rating_date",
    "opponent_elo",
    "opponent_elo_rating_date",
    "team_elo_lookup_status",
    "opponent_elo_lookup_status",
    "elo_difference",
    "strength_context",
    "favorite_status",
    "upset_flag",
]

WEATHER_CONDITION_FLAGS = [
    ("hot", "hot_match_flag"),
    ("humid", "humid_match_flag"),
    ("rainy", "rainy_match_flag"),
    ("mild", "mild_weather_flag"),
    ("missing_weather", "missing_weather_flag"),
]


def build_first_weather_performance_analysis_dataset(
    environmental_team_matches: pd.DataFrame,
    strength_team_matches: pd.DataFrame,
    start_date: str = ANALYSIS_START_DATE,
    tournaments: set[str] | None = None,
) -> pd.DataFrame:
    """Combine Environmental Conditions and Team Strength for broad analysis."""

    environment = _normalise_join_dates(environmental_team_matches)
    strength = _normalise_join_dates(strength_team_matches)
    scoped_tournaments = tournaments or MAJOR_TOURNAMENTS

    environment = environment.drop(
        columns=[
            column
            for column in STRENGTH_CONTEXT_COLUMNS
            if column in environment.columns
        ],
        errors="ignore",
    )
    strength_columns = [
        column
        for column in [*JOIN_KEYS, *STRENGTH_CONTEXT_COLUMNS]
        if column in strength.columns
    ]
    combined = environment.merge(
        strength.loc[:, strength_columns].drop_duplicates(JOIN_KEYS),
        on=JOIN_KEYS,
        how="left",
        validate="one_to_one",
    )
    combined = _scope_major_tournament_dataset(
        combined, start_date=start_date, tournaments=scoped_tournaments
    )
    return combined.reset_index(drop=True)


def build_weather_condition_performance_summary(
    analysis_dataset: pd.DataFrame,
    goalscorers: pd.DataFrame | None = None,
    small_sample_min_team_matches: int = 30,
    late_goal_minute: int = 75,
) -> pd.DataFrame:
    """Summarize performance metrics by non-exclusive Weather Condition Flag."""

    dataset = _with_goal_timing_metrics(
        analysis_dataset, goalscorers=goalscorers, late_goal_minute=late_goal_minute
    )
    rows = []
    for weather_condition, flag_column in WEATHER_CONDITION_FLAGS:
        if flag_column not in dataset.columns:
            continue
        group = dataset.loc[_as_bool(dataset[flag_column])]
        rows.append(
            _performance_summary_row(
                group,
                group_name_column="weather_condition",
                group_name=weather_condition,
                small_sample_min_team_matches=small_sample_min_team_matches,
            )
        )
    return pd.DataFrame.from_records(rows)


def build_strength_context_weather_summary(
    analysis_dataset: pd.DataFrame,
    small_sample_min_team_matches: int = 30,
) -> pd.DataFrame:
    """Summarize weather groups inside Favorite, balanced, and Underdog context."""

    rows = []
    clean = analysis_dataset.loc[analysis_dataset["strength_context"].notna()].copy()
    for weather_condition, flag_column in WEATHER_CONDITION_FLAGS:
        if flag_column not in clean.columns:
            continue
        weather_group = clean.loc[_as_bool(clean[flag_column])]
        for strength_context, group in weather_group.groupby("strength_context"):
            row = _performance_summary_row(
                group,
                group_name_column="weather_condition",
                group_name=weather_condition,
                small_sample_min_team_matches=small_sample_min_team_matches,
            )
            row["strength_context"] = strength_context
            rows.append(row)
    columns = [
        "weather_condition",
        "strength_context",
        "team_matches",
        "sample_note",
        "mean_regulation_points",
        "mean_goal_difference",
        "mean_total_goals",
        "draw_rate",
        "upset_rate",
    ]
    return pd.DataFrame.from_records(rows).reindex(columns=columns)


def build_altitude_context_performance_summary(
    analysis_dataset: pd.DataFrame,
    small_sample_min_team_matches: int = 30,
) -> pd.DataFrame:
    """Summarize performance metrics for high-altitude and lower-altitude context."""

    rows = []
    if "high_altitude_flag" not in analysis_dataset.columns:
        return pd.DataFrame()
    for altitude_context, group in [
        (
            "high_altitude",
            analysis_dataset.loc[_as_bool(analysis_dataset["high_altitude_flag"])],
        ),
        (
            "lower_or_unknown_altitude",
            analysis_dataset.loc[~_as_bool(analysis_dataset["high_altitude_flag"])],
        ),
    ]:
        rows.append(
            _performance_summary_row(
                group,
                group_name_column="altitude_context",
                group_name=altitude_context,
                small_sample_min_team_matches=small_sample_min_team_matches,
            )
        )
    return pd.DataFrame.from_records(rows)


def save_first_weather_performance_analysis_outputs(
    environmental_team_matches: str | Path | pd.DataFrame,
    strength_team_matches: str | Path | pd.DataFrame,
    processed_dir: str | Path | None = None,
    goalscorers: str | Path | pd.DataFrame | None = None,
    small_sample_min_team_matches: int = 30,
) -> Path:
    """Persist the analysis-ready dataset and chart-ready CSV summaries."""

    output_root = (
        Path(processed_dir)
        if processed_dir is not None
        else configured_data_dirs()["processed"]
    )
    output_dir = output_root / "first_weather_performance_analysis"
    output_dir.mkdir(parents=True, exist_ok=True)

    environment = _read_source(environmental_team_matches)
    strength = _read_source(strength_team_matches)
    goal_events = _read_source(goalscorers) if goalscorers is not None else None

    dataset = build_first_weather_performance_analysis_dataset(environment, strength)
    dataset.to_parquet(output_dir / "first_weather_performance_analysis.parquet", index=False)
    dataset.to_csv(output_dir / "first_weather_performance_analysis.csv", index=False)

    build_weather_condition_performance_summary(
        dataset,
        goalscorers=goal_events,
        small_sample_min_team_matches=small_sample_min_team_matches,
    ).to_csv(output_dir / "weather_condition_performance_summary.csv", index=False)
    build_strength_context_weather_summary(
        dataset,
        small_sample_min_team_matches=small_sample_min_team_matches,
    ).to_csv(output_dir / "strength_context_weather_summary.csv", index=False)
    build_altitude_context_performance_summary(
        dataset,
        small_sample_min_team_matches=small_sample_min_team_matches,
    ).to_csv(output_dir / "altitude_context_performance_summary.csv", index=False)
    return output_dir


def _scope_major_tournament_dataset(
    dataset: pd.DataFrame,
    start_date: str,
    tournaments: set[str],
) -> pd.DataFrame:
    scoped = dataset.copy()
    parsed_dates = pd.to_datetime(scoped["date"], errors="coerce")
    in_scope = (parsed_dates >= pd.Timestamp(start_date)) & scoped[
        "tournament"
    ].isin(tournaments)
    scoped = scoped.loc[in_scope].copy()
    scoped["date"] = parsed_dates.loc[in_scope].dt.date.astype(str)
    return scoped


def _with_goal_timing_metrics(
    analysis_dataset: pd.DataFrame,
    goalscorers: pd.DataFrame | None,
    late_goal_minute: int,
) -> pd.DataFrame:
    dataset = analysis_dataset.copy()
    dataset["known_goal_timing_goals"] = 0
    dataset["late_goals"] = 0
    if goalscorers is None or goalscorers.empty:
        return dataset

    goals = _normalise_goal_dates(goalscorers)
    goals = goals.dropna(subset=["minute"])
    goals["is_late_goal"] = pd.to_numeric(goals["minute"], errors="coerce") >= int(
        late_goal_minute
    )
    goal_counts = (
        goals.groupby(["date", "home_team", "away_team", "team"], dropna=False)
        .agg(
            known_goal_timing_goals=("minute", "count"),
            late_goals=("is_late_goal", "sum"),
        )
        .reset_index()
    )
    enriched = dataset.merge(
        goal_counts,
        on=["date", "home_team", "away_team", "team"],
        how="left",
        suffixes=("", "_from_goals"),
    )
    for column in ["known_goal_timing_goals", "late_goals"]:
        enriched[column] = (
            enriched[f"{column}_from_goals"].fillna(enriched[column]).astype(int)
        )
        enriched = enriched.drop(columns=[f"{column}_from_goals"])
    return enriched


def _performance_summary_row(
    group: pd.DataFrame,
    group_name_column: str,
    group_name: str,
    small_sample_min_team_matches: int,
) -> dict[str, Any]:
    team_matches = int(len(group))
    row = {
        group_name_column: group_name,
        "team_matches": team_matches,
        "sample_note": _sample_note(team_matches, small_sample_min_team_matches),
        "mean_regulation_points": _rounded_mean(group, "regulation_points"),
        "mean_goal_difference": _rounded_mean(group, "goal_difference"),
        "mean_total_goals": _rounded_mean(group, "total_goals"),
        "draw_rate": _rounded_bool_rate(group, "draw_flag"),
        "upset_rate": _rounded_bool_rate(group, "upset_flag"),
    }
    if "known_goal_timing_goals" in group.columns and "late_goals" in group.columns:
        known_goal_timing_goals = int(group["known_goal_timing_goals"].sum())
        row["known_goal_timing_goals"] = known_goal_timing_goals
        row["late_goals"] = int(group["late_goals"].sum())
        row["late_goal_share"] = _rounded_share(
            row["late_goals"], known_goal_timing_goals
        )
    return row


def _read_source(source: str | Path | pd.DataFrame) -> pd.DataFrame:
    if isinstance(source, pd.DataFrame):
        return source.copy()
    source_path = Path(source)
    if source_path.suffix.lower() == ".parquet":
        return pd.read_parquet(source_path)
    return pd.read_csv(source_path)


def _normalise_join_dates(frame: pd.DataFrame) -> pd.DataFrame:
    normalised = frame.copy()
    normalised["date"] = pd.to_datetime(normalised["date"], errors="coerce").dt.date.astype(str)
    return normalised


def _normalise_goal_dates(frame: pd.DataFrame) -> pd.DataFrame:
    normalised = frame.copy()
    normalised["date"] = pd.to_datetime(normalised["date"], errors="coerce").dt.date.astype(str)
    return normalised


def _as_bool(series: pd.Series) -> pd.Series:
    return series.fillna(False).astype(bool)


def _rounded_mean(group: pd.DataFrame, column: str) -> float | None:
    if column not in group.columns:
        return None
    values = pd.to_numeric(group[column], errors="coerce").dropna()
    if values.empty:
        return None
    return round(float(values.mean()), 3)


def _rounded_bool_rate(group: pd.DataFrame, column: str) -> float | None:
    if column not in group.columns:
        return None
    values = group[column].dropna()
    if values.empty:
        return None
    return round(float(values.astype(bool).mean()), 3)


def _rounded_share(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return round(float(numerator) / denominator, 3)


def _sample_note(count: int, small_sample_min_team_matches: int) -> str:
    if count < small_sample_min_team_matches:
        return "small_sample"
    return "usable_sample"
