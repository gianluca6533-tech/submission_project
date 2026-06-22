"""Raw CSV loading and inspection helpers for the international results source."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.request import urlretrieve

import pandas as pd

from weather_football_environment.environment import configured_data_dirs

RAW_SOURCE_FILES = {
    "results": "results.csv",
    "goalscorers": "goalscorers.csv",
    "shootouts": "shootouts.csv",
}

RAW_SOURCE_BASE_URL = (
    "https://raw.githubusercontent.com/martj42/international_results/master"
)

TEAM_MATCH_FIELDS = {
    "results": [
        "date",
        "home_team",
        "away_team",
        "home_score",
        "away_score",
        "tournament",
        "city",
        "country",
        "neutral",
    ],
    "goalscorers": ["date", "home_team", "away_team", "team", "minute"],
    "shootouts": ["date", "home_team", "away_team", "winner"],
}

REPLAY_FIELDS = {
    "results": [
        "date",
        "home_team",
        "away_team",
        "home_score",
        "away_score",
        "city",
        "country",
    ],
    "goalscorers": [
        "date",
        "home_team",
        "away_team",
        "team",
        "scorer",
        "minute",
        "own_goal",
        "penalty",
    ],
    "shootouts": ["date", "home_team", "away_team", "winner", "first_shooter"],
}


def load_raw_csv_sources(raw_dir: str | Path | None = None) -> dict[str, pd.DataFrame]:
    """Load the required martj42 international_results CSV files."""

    source_dir = Path(raw_dir) if raw_dir is not None else configured_data_dirs()["raw"]
    missing_files = [
        filename
        for filename in RAW_SOURCE_FILES.values()
        if not (source_dir / filename).is_file()
    ]
    if missing_files:
        missing = ", ".join(missing_files)
        raise FileNotFoundError(f"Missing raw CSV source file(s) in {source_dir}: {missing}")

    return {
        source_name: pd.read_csv(source_dir / filename, parse_dates=["date"])
        for source_name, filename in RAW_SOURCE_FILES.items()
    }


def download_raw_csv_sources(
    raw_dir: str | Path | None = None,
    overwrite: bool = False,
) -> dict[str, Path]:
    """Download missing martj42 international_results CSV files into the raw data dir."""

    source_dir = Path(raw_dir) if raw_dir is not None else configured_data_dirs()["raw"]
    source_dir.mkdir(parents=True, exist_ok=True)

    downloaded_paths: dict[str, Path] = {}
    for source_name, filename in RAW_SOURCE_FILES.items():
        output_path = source_dir / filename
        if output_path.is_file() and not overwrite:
            downloaded_paths[source_name] = output_path
            continue

        urlretrieve(f"{RAW_SOURCE_BASE_URL}/{filename}", output_path)
        downloaded_paths[source_name] = output_path

    return downloaded_paths


def inspect_raw_csv_sources(
    sources: dict[str, pd.DataFrame], sample_size: int = 3
) -> dict[str, dict[str, Any]]:
    """Return a JSON-friendly inspection summary for the raw CSV source tables."""

    return {
        source_name: _inspect_source(source_name, frame, sample_size)
        for source_name, frame in sources.items()
    }


def save_raw_csv_inspection_summary(
    raw_dir: str | Path | None = None,
    processed_dir: str | Path | None = None,
    sample_size: int = 3,
) -> Path:
    """Load raw CSV files, inspect them, and persist the summary as JSON."""

    output_dir = (
        Path(processed_dir) if processed_dir is not None else configured_data_dirs()["processed"]
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    sources = load_raw_csv_sources(raw_dir)
    summary = inspect_raw_csv_sources(sources, sample_size=sample_size)
    output_path = output_dir / "raw_csv_inspection_summary.json"
    output_path.write_text(
        json.dumps(summary, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    return output_path


def _inspect_source(
    source_name: str, frame: pd.DataFrame, sample_size: int
) -> dict[str, Any]:
    columns = list(frame.columns)
    return {
        "row_count": int(len(frame)),
        "columns": columns,
        "date_range": _date_range(frame),
        "missing_values": {
            column: int(missing_count)
            for column, missing_count in frame.isna().sum().to_dict().items()
        },
        "sample_records": _json_records(frame.head(sample_size)),
        "identified_fields": {
            "team_match": _present_fields(columns, TEAM_MATCH_FIELDS.get(source_name, [])),
            "replay": _present_fields(columns, REPLAY_FIELDS.get(source_name, [])),
        },
        "missing_expected_fields": {
            "team_match": _missing_fields(columns, TEAM_MATCH_FIELDS.get(source_name, [])),
            "replay": _missing_fields(columns, REPLAY_FIELDS.get(source_name, [])),
        },
    }


def _date_range(frame: pd.DataFrame) -> dict[str, str | None]:
    if "date" not in frame.columns or frame.empty:
        return {"min": None, "max": None}

    dates = pd.to_datetime(frame["date"], errors="coerce").dropna()
    if dates.empty:
        return {"min": None, "max": None}

    return {
        "min": dates.min().date().isoformat(),
        "max": dates.max().date().isoformat(),
    }


def _json_records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    records = frame.copy()
    for column in records.columns:
        if pd.api.types.is_datetime64_any_dtype(records[column]):
            records[column] = records[column].dt.date.astype(str)
    return records.where(pd.notna(records), None).to_dict(orient="records")


def _present_fields(columns: list[str], expected_fields: list[str]) -> list[str]:
    return [field for field in expected_fields if field in columns]


def _missing_fields(columns: list[str], expected_fields: list[str]) -> list[str]:
    return [field for field in expected_fields if field not in columns]
