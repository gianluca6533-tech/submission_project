"""World Football Elo Team Strength enrichment for Team Match records."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import requests

from weather_football_environment.environment import configured_data_dirs


WORLD_FOOTBALL_ELO_BASE_URL = "https://www.eloratings.net"
WORLD_FOOTBALL_ELO_RAW_FILENAME = "world_football_elo_ratings.csv"
TEAM_COLUMN_CANDIDATES = ["elo_team", "team", "country", "national_team"]
ELO_COLUMN_CANDIDATES = ["team_elo", "elo", "rating", "points"]
DATE_COLUMN_CANDIDATES = ["rating_date", "date"]
YEAR_COLUMN_CANDIDATES = ["rating_year", "year"]
STATIC_TEAM_NAME_MAPPING = {
    "Czech Republic": "Czechia",
    "Republic of Ireland": "Ireland",
    "Türkiye": "Turkey",
    "Turkiye": "Turkey",
}
TEAM_STRENGTH_OUTPUT_COLUMNS = [
    "match_year",
    "elo_team",
    "opponent_elo_team",
    "team_elo",
    "opponent_elo",
    "team_elo_rating_date",
    "opponent_elo_rating_date",
    "team_elo_lookup_status",
    "opponent_elo_lookup_status",
    "elo_difference",
    "strength_context",
    "favorite_status",
    "upset_flag",
]


def download_world_football_elo_ratings(
    raw_dir: str | Path | None = None,
    start_year: int = 1980,
    end_year: int | None = None,
    session: Any | None = None,
    base_url: str = WORLD_FOOTBALL_ELO_BASE_URL,
    timeout_seconds: int = 30,
) -> Path:
    """Download historical annual World Football Elo ratings into raw CSV."""

    output_root = (
        Path(raw_dir) if raw_dir is not None else configured_data_dirs()["raw"]
    )
    output_root.mkdir(parents=True, exist_ok=True)
    output_path = output_root / WORLD_FOOTBALL_ELO_RAW_FILENAME
    active_session = session if session is not None else requests.Session()
    active_end_year = end_year if end_year is not None else pd.Timestamp.today().year
    base = base_url.rstrip("/")

    team_names_response = active_session.get(
        f"{base}/en.teams.tsv", timeout=timeout_seconds
    )
    team_names_response.raise_for_status()
    team_names_tsv = _response_text(team_names_response)

    yearly_frames = []
    for year in range(int(start_year), int(active_end_year) + 1):
        source_url = f"{base}/{year}.tsv"
        response = active_session.get(source_url, timeout=timeout_seconds)
        response.raise_for_status()
        yearly_frames.append(
            parse_world_football_elo_ratings_tsv(
                _response_text(response),
                team_names_tsv,
                rating_year=year,
                rating_date=f"{year}-12-31",
                source_url=source_url,
            )
        )

    ratings = pd.concat(yearly_frames, ignore_index=True)
    ratings.to_csv(output_path, index=False)
    return output_path


def parse_world_football_elo_ratings_tsv(
    ratings_tsv: str,
    team_names_tsv: str,
    rating_year: int,
    rating_date: str,
    source_url: str,
) -> pd.DataFrame:
    """Parse a World Football Elo annual ratings TSV response."""

    team_names = _parse_world_football_elo_team_names(team_names_tsv)
    rows = []
    for line in ratings_tsv.splitlines():
        fields = line.split("\t")
        if len(fields) < 4:
            continue
        team_code = fields[2]
        team_name = team_names.get(team_code)
        if team_name is None:
            continue
        rows.append(
            {
                "elo_team": team_name,
                "team_code": team_code,
                "rating_year": int(rating_year),
                "rating_date": rating_date,
                "team_elo": _parse_signed_int(fields[3]),
                "rank": _parse_signed_int(fields[1]),
                "source_url": source_url,
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "elo_team",
            "team_code",
            "rating_year",
            "rating_date",
            "team_elo",
            "rank",
            "source_url",
        ],
    )


def load_world_football_elo_ratings(source: str | Path | pd.DataFrame) -> pd.DataFrame:
    """Load historical World Football Elo values as one value per team-year.

    If the source contains dated observations, the last observation within each
    calendar year is used. Older matches are only joined to their own match year
    later in the pipeline, so current ratings are not backfilled retroactively.
    """

    raw = _read_source(source)
    normalized = _normalize_columns(raw)
    team_column = _first_present(normalized, TEAM_COLUMN_CANDIDATES)
    elo_column = _first_present(normalized, ELO_COLUMN_CANDIDATES)
    date_column = _first_present(normalized, DATE_COLUMN_CANDIDATES)
    year_column = _first_present(normalized, YEAR_COLUMN_CANDIDATES)

    if team_column is None:
        raise ValueError("Elo source needs a team column.")
    if elo_column is None:
        raise ValueError("Elo source needs an Elo/rating column.")
    if date_column is None and year_column is None:
        raise ValueError("Elo source needs a date or year column.")

    ratings = pd.DataFrame(
        {
            "elo_team": normalized[team_column].astype("string").str.strip(),
            "team_elo": pd.to_numeric(normalized[elo_column], errors="coerce"),
        }
    )
    parsed_dates = (
        pd.to_datetime(normalized[date_column], errors="coerce")
        if date_column is not None
        else None
    )
    if parsed_dates is not None and parsed_dates.notna().any():
        ratings["rating_date"] = parsed_dates
        ratings["rating_year"] = ratings["rating_date"].dt.year
        ratings = ratings.sort_values(["elo_team", "rating_year", "rating_date"])
    else:
        ratings["rating_date"] = pd.NaT
        ratings["rating_year"] = pd.to_numeric(
            normalized[year_column], errors="coerce"
        )

    ratings = ratings.dropna(subset=["elo_team", "team_elo", "rating_year"])
    ratings["rating_year"] = ratings["rating_year"].astype(int)
    return (
        ratings.drop_duplicates(["elo_team", "rating_year"], keep="last")
        .reset_index(drop=True)
        .loc[:, ["elo_team", "rating_year", "team_elo", "rating_date"]]
    )


def enrich_team_matches_with_team_strength(
    team_matches: pd.DataFrame,
    elo_ratings: pd.DataFrame,
    team_name_mapping: dict[str, str] | pd.DataFrame | None = None,
    favorite_threshold: int = 100,
) -> pd.DataFrame:
    """Join year-level Team Strength values and derive strength context."""

    enriched = team_matches.drop(
        columns=[
            column
            for column in TEAM_STRENGTH_OUTPUT_COLUMNS
            if column in team_matches.columns
        ]
    ).copy()
    mapping = _mapping_dict(team_name_mapping)
    enriched["match_year"] = pd.to_datetime(enriched["date"], errors="coerce").dt.year
    enriched["elo_team"] = enriched.apply(
        lambda row: _elo_lookup_team_name(row["team"], row["match_year"], mapping),
        axis=1,
    )
    enriched["opponent_elo_team"] = enriched.apply(
        lambda row: _elo_lookup_team_name(
            row["opponent"], row["match_year"], mapping
        ),
        axis=1,
    )

    ratings = load_world_football_elo_ratings(elo_ratings)
    team_ratings = ratings.rename(
        columns={
            "elo_team": "elo_team",
            "rating_year": "match_year",
            "team_elo": "team_elo",
            "rating_date": "team_elo_rating_date",
        }
    )
    opponent_ratings = ratings.rename(
        columns={
            "elo_team": "opponent_elo_team",
            "rating_year": "match_year",
            "team_elo": "opponent_elo",
            "rating_date": "opponent_elo_rating_date",
        }
    )

    enriched = enriched.merge(
        team_ratings,
        on=["elo_team", "match_year"],
        how="left",
    )
    enriched = enriched.merge(
        opponent_ratings,
        on=["opponent_elo_team", "match_year"],
        how="left",
    )
    enriched["team_elo_lookup_status"] = enriched["team_elo"].apply(
        lambda value: "missing_elo" if pd.isna(value) else "ok"
    )
    enriched["opponent_elo_lookup_status"] = enriched["opponent_elo"].apply(
        lambda value: "missing_elo" if pd.isna(value) else "ok"
    )
    enriched["elo_difference"] = enriched["team_elo"] - enriched["opponent_elo"]
    enriched["strength_context"] = enriched["elo_difference"].apply(
        lambda value: _strength_context(value, favorite_threshold)
    )
    enriched["favorite_status"] = enriched["strength_context"]
    enriched["upset_flag"] = enriched.apply(_upset_flag, axis=1)
    return enriched


def save_team_strength_outputs(
    team_matches: pd.DataFrame,
    elo_ratings: str | Path | pd.DataFrame,
    processed_dir: str | Path | None = None,
    team_name_mapping: dict[str, str] | pd.DataFrame | None = None,
    favorite_threshold: int = 100,
) -> Path:
    """Persist Team Strength enriched Team Match outputs and quality reports."""

    output_root = (
        Path(processed_dir)
        if processed_dir is not None
        else configured_data_dirs()["processed"]
    )
    output_dir = output_root / "team_strength"
    output_dir.mkdir(parents=True, exist_ok=True)

    ratings = load_world_football_elo_ratings(elo_ratings)
    enriched = enrich_team_matches_with_team_strength(
        team_matches,
        ratings,
        team_name_mapping=team_name_mapping,
        favorite_threshold=favorite_threshold,
    )
    enriched.to_csv(output_dir / "team_matches_team_strength.csv", index=False)
    enriched.to_parquet(output_dir / "team_matches_team_strength.parquet", index=False)
    build_missing_elo_join_report(enriched).to_csv(
        output_dir / "missing_elo_joins.csv", index=False
    )
    build_team_strength_coverage_summary(enriched).to_csv(
        output_dir / "elo_coverage_summary.csv", index=False
    )
    build_team_name_mapping_gaps(team_matches, ratings, team_name_mapping).to_csv(
        output_dir / "team_name_mapping_gaps.csv", index=False
    )
    return output_dir


def build_missing_elo_join_report(enriched_team_matches: pd.DataFrame) -> pd.DataFrame:
    """Return example Team Match records whose team or opponent Elo is missing."""

    missing = enriched_team_matches[
        (enriched_team_matches["team_elo_lookup_status"] != "ok")
        | (enriched_team_matches["opponent_elo_lookup_status"] != "ok")
    ].copy()
    columns = [
        "source_match_id",
        "date",
        "team",
        "opponent",
        "match_year",
        "elo_team",
        "opponent_elo_team",
        "team_elo_lookup_status",
        "opponent_elo_lookup_status",
    ]
    return missing.loc[:, [column for column in columns if column in missing.columns]]


def build_team_strength_coverage_summary(
    enriched_team_matches: pd.DataFrame,
) -> pd.DataFrame:
    """Summarize Elo coverage for team, opponent, and complete joins."""

    total_rows = len(enriched_team_matches)
    complete_rows = (
        enriched_team_matches["team_elo"].notna()
        & enriched_team_matches["opponent_elo"].notna()
    ).sum()
    return pd.DataFrame(
        [
            {
                "team_match_rows": total_rows,
                "rows_with_team_elo": int(enriched_team_matches["team_elo"].notna().sum()),
                "rows_with_opponent_elo": int(
                    enriched_team_matches["opponent_elo"].notna().sum()
                ),
                "rows_with_complete_elo": int(complete_rows),
                "complete_elo_coverage_pct": (
                    round((complete_rows / total_rows) * 100, 2)
                    if total_rows
                    else 0.0
                ),
            }
        ]
    )


def build_team_name_mapping_gaps(
    team_matches: pd.DataFrame,
    elo_ratings: pd.DataFrame,
    team_name_mapping: dict[str, str] | pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Report Team Match team names that do not map to an Elo team name."""

    mapping = _mapping_dict(team_name_mapping)
    ratings = load_world_football_elo_ratings(elo_ratings)
    elo_teams = set(ratings["elo_team"])
    teams = pd.concat([team_matches["team"], team_matches["opponent"]]).dropna()
    rows = []
    for team in sorted(teams.astype(str).unique()):
        candidate_years = _team_years(team_matches, team)
        mapped_names = (
            {_elo_lookup_team_name(team, year, mapping) for year in candidate_years}
            if candidate_years
            else {mapping.get(team, team)}
        )
        missing_names = sorted(
            mapped_name for mapped_name in mapped_names if mapped_name not in elo_teams
        )
        if missing_names:
            rows.append(
                {
                    "team_match_name": team,
                    "mapped_elo_name": ", ".join(missing_names),
                    "mapping_status": "missing_elo_team",
                }
            )
    return pd.DataFrame(
        rows,
        columns=["team_match_name", "mapped_elo_name", "mapping_status"],
    )


def _read_source(source: str | Path | pd.DataFrame) -> pd.DataFrame:
    if isinstance(source, pd.DataFrame):
        return source.copy()

    source_path = Path(source)
    if source_path.suffix.lower() == ".parquet":
        return pd.read_parquet(source_path)
    return pd.read_csv(source_path)


def _response_text(response: Any) -> str:
    content = getattr(response, "content", None)
    if content is not None:
        return content.decode("utf-8-sig")
    return str(response.text)


def _parse_world_football_elo_team_names(team_names_tsv: str) -> dict[str, str]:
    team_names = {}
    for line in team_names_tsv.splitlines():
        fields = line.split("\t")
        if len(fields) >= 2 and not fields[0].endswith("_loc"):
            team_names[fields[0]] = fields[1]
    return team_names


def _parse_signed_int(value: Any) -> int | None:
    if pd.isna(value):
        return None
    cleaned = str(value).strip().replace("−", "-")
    if cleaned == "-" or cleaned == "":
        return None
    return int(cleaned)


def _normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    normalized = frame.copy()
    normalized.columns = [
        str(column).strip().lower().replace(" ", "_").replace("-", "_")
        for column in normalized.columns
    ]
    return normalized


def _first_present(frame: pd.DataFrame, candidates: list[str]) -> str | None:
    for candidate in candidates:
        if candidate in frame.columns:
            return candidate
    return None


def _mapping_dict(mapping: dict[str, str] | pd.DataFrame | None) -> dict[str, str]:
    result = dict(STATIC_TEAM_NAME_MAPPING)
    if mapping is None:
        return result
    if isinstance(mapping, dict):
        result.update(mapping)
        return result

    normalized = _normalize_columns(mapping)
    source_column = _first_present(normalized, ["match_team", "team", "team_match_name"])
    target_column = _first_present(normalized, ["elo_team", "mapped_elo_name"])
    if source_column is None or target_column is None:
        raise ValueError("Team-name mapping needs match_team/team and elo_team columns.")
    result.update(
        dict(
            zip(
                normalized[source_column].astype(str),
                normalized[target_column].astype(str),
                strict=False,
            )
        )
    )
    return result


def _team_years(team_matches: pd.DataFrame, team: str) -> list[int]:
    team_rows = team_matches[
        (team_matches["team"] == team) | (team_matches["opponent"] == team)
    ]
    if "date" not in team_rows.columns:
        return []
    years = pd.to_datetime(team_rows["date"], errors="coerce").dt.year.dropna()
    return sorted(years.astype(int).unique())


def _elo_lookup_team_name(team: Any, match_year: Any, mapping: dict[str, str]) -> str:
    team_name = str(team)
    year = int(match_year) if not pd.isna(match_year) else None

    if year is not None:
        historical_name = _historical_elo_team_name(team_name, year)
        if historical_name is not None:
            return historical_name

    return mapping.get(team_name, team_name)


def _historical_elo_team_name(team: str, year: int) -> str | None:
    if team == "Germany" and year < 1990:
        return "West Germany"
    if team == "Russia" and year < 1992:
        return "Soviet Union"
    if team == "DR Congo" and year <= 1996:
        return "Zaire"
    if team == "Serbia" and year < 2003:
        return "Yugoslavia"
    if team == "Serbia" and year < 2006:
        return "Serbia and Montenegro"
    return None


def _strength_context(elo_difference: Any, favorite_threshold: int) -> str | None:
    if pd.isna(elo_difference):
        return None
    if elo_difference >= favorite_threshold:
        return "favorite"
    if elo_difference <= -favorite_threshold:
        return "underdog"
    return "balanced"


def _upset_flag(row: pd.Series) -> bool:
    return bool(
        row.get("strength_context") == "underdog"
        and row.get("result_category") in {"win", "draw"}
    )
