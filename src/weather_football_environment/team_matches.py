"""Team Match construction and core performance metrics."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from weather_football_environment.environment import configured_data_dirs


def build_team_matches(
    matches: pd.DataFrame, favorite_threshold: int = 100
) -> pd.DataFrame:
    """Create one Team Match record for each team in every match."""

    records: list[dict[str, Any]] = []
    for source_row_number, row in matches.iterrows():
        match = row.to_dict()
        match["source_row_number"] = source_row_number
        match["source_match_id"] = match.get("source_match_id", source_row_number)
        records.append(
            _team_match_record(
                match, is_home_team=True, favorite_threshold=favorite_threshold
            )
        )
        records.append(
            _team_match_record(
                match, is_home_team=False, favorite_threshold=favorite_threshold
            )
        )
    return pd.DataFrame.from_records(records)


def save_team_match_outputs(
    valid_matches: pd.DataFrame,
    processed_dir: str | Path | None = None,
    favorite_threshold: int = 100,
) -> Path:
    """Build Team Match records and persist them as CSV and Parquet outputs."""

    output_root = (
        Path(processed_dir)
        if processed_dir is not None
        else configured_data_dirs()["processed"]
    )
    output_dir = output_root / "team_matches"
    output_dir.mkdir(parents=True, exist_ok=True)

    team_matches = build_team_matches(
        valid_matches, favorite_threshold=favorite_threshold
    )
    team_matches.to_csv(output_dir / "team_matches.csv", index=False)
    team_matches.to_parquet(output_dir / "team_matches.parquet", index=False)
    return output_dir


def _team_match_record(
    match: dict[str, Any], is_home_team: bool, favorite_threshold: int
) -> dict[str, Any]:
    team_side = "home" if is_home_team else "away"
    opponent_side = "away" if is_home_team else "home"
    team_goals = int(match[f"{team_side}_score"])
    opponent_goals = int(match[f"{opponent_side}_score"])
    goal_difference = team_goals - opponent_goals
    result_category = _result_category(goal_difference)
    team_elo = match.get(f"{team_side}_elo")
    opponent_elo = match.get(f"{opponent_side}_elo")
    elo_difference = _elo_difference(team_elo, opponent_elo)
    favorite_status = _favorite_status(elo_difference, favorite_threshold)

    return {
        "source_match_id": match["source_match_id"],
        "source_row_number": match["source_row_number"],
        "date": match["date"],
        "home_team": match["home_team"],
        "away_team": match["away_team"],
        "home_score": int(match["home_score"]),
        "away_score": int(match["away_score"]),
        "team": match[f"{team_side}_team"],
        "opponent": match[f"{opponent_side}_team"],
        "is_home_team": is_home_team,
        "team_goals": team_goals,
        "opponent_goals": opponent_goals,
        "regulation_points": _regulation_points(goal_difference),
        "goal_difference": goal_difference,
        "total_goals": team_goals + opponent_goals,
        "result_category": result_category,
        "draw_flag": result_category == "draw",
        "tournament": match.get("tournament"),
        "city": match.get("city"),
        "country": match.get("country"),
        "neutral": bool(match.get("neutral", False)),
        "team_elo": team_elo,
        "opponent_elo": opponent_elo,
        "elo_difference": elo_difference,
        "favorite_status": favorite_status,
        "upset_flag": _upset_flag(favorite_status, result_category),
    }


def _regulation_points(goal_difference: int) -> int:
    if goal_difference > 0:
        return 3
    if goal_difference == 0:
        return 1
    return 0


def _result_category(goal_difference: int) -> str:
    if goal_difference > 0:
        return "win"
    if goal_difference == 0:
        return "draw"
    return "loss"


def _elo_difference(team_elo: Any, opponent_elo: Any) -> int | None:
    if pd.isna(team_elo) or pd.isna(opponent_elo):
        return None
    return int(team_elo) - int(opponent_elo)


def _favorite_status(elo_difference: int | None, favorite_threshold: int) -> str | None:
    if elo_difference is None:
        return None
    if elo_difference >= favorite_threshold:
        return "favorite"
    if elo_difference <= -favorite_threshold:
        return "underdog"
    return "balanced"


def _upset_flag(favorite_status: str | None, result_category: str) -> bool:
    return favorite_status == "underdog" and result_category in {"win", "draw"}
