"""Data-quality audit for valid matches and location cleanup candidates."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from typing import Sequence

import pandas as pd

from weather_football_environment.environment import configured_data_dirs

AMBIGUOUS_LOCATION_VALUES = {"unknown", "tbd", "n/a", "na", "not available"}


@dataclass(frozen=True)
class MatchLocationAudit:
    """Container for match-validity and location-audit outputs."""

    summary: dict[str, Any]
    valid_matches: pd.DataFrame
    excluded_matches: pd.DataFrame
    excluded_by_reason: pd.DataFrame
    location_problems: pd.DataFrame
    manual_coordinate_override_candidates: pd.DataFrame


def audit_valid_matches(
    matches: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
    tournament_names: Sequence[str] | None = None,
) -> MatchLocationAudit:
    """Audit match rows for broad-analysis validity and location cleanup needs."""

    windowed = _apply_analysis_window(matches, start_date, end_date)
    scoped = _apply_tournament_scope(windowed, tournament_names).copy()
    audited = _append_exclusion_reasons(scoped)
    excluded = audited.loc[audited["exclusion_reasons"].map(bool)].copy()
    valid = audited.loc[~audited["exclusion_reasons"].map(bool)].copy()
    location_problems = _location_problems(excluded)

    summary = {
        "analysis_start_date": start_date,
        "analysis_end_date": end_date,
        "total_matches_in_window": int(len(audited)),
        "valid_match_count": int(len(valid)),
        "excluded_match_count": int(len(excluded)),
    }
    if tournament_names is not None:
        summary["analysis_tournaments"] = list(tournament_names)

    return MatchLocationAudit(
        summary=summary,
        valid_matches=valid.drop(columns=["exclusion_reasons"]),
        excluded_matches=excluded,
        excluded_by_reason=_excluded_by_reason(excluded),
        location_problems=location_problems,
        manual_coordinate_override_candidates=_manual_override_candidates(
            location_problems
        ),
    )


def save_valid_match_location_audit(
    raw_dir: str | Path | None = None,
    processed_dir: str | Path | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    tournament_names: Sequence[str] | None = None,
) -> Path:
    """Run the valid-match audit from raw results and persist processed outputs."""

    source_dir = Path(raw_dir) if raw_dir is not None else configured_data_dirs()["raw"]
    output_root = (
        Path(processed_dir)
        if processed_dir is not None
        else configured_data_dirs()["processed"]
    )
    output_dir = output_root / "valid_match_location_audit"
    output_dir.mkdir(parents=True, exist_ok=True)

    matches = pd.read_csv(source_dir / "results.csv")
    audit = audit_valid_matches(
        matches,
        start_date=start_date,
        end_date=end_date,
        tournament_names=tournament_names,
    )

    (output_dir / "summary.json").write_text(
        json.dumps(audit.summary, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    audit.valid_matches.to_csv(output_dir / "valid_matches.csv", index=False)
    audit.excluded_matches.to_csv(output_dir / "excluded_matches.csv", index=False)
    audit.excluded_by_reason.to_csv(output_dir / "excluded_by_reason.csv")
    audit.location_problems.to_csv(output_dir / "location_problems.csv", index=False)
    audit.manual_coordinate_override_candidates.to_csv(
        output_dir / "manual_coordinate_override_candidates.csv", index=False
    )

    return output_dir


def _apply_analysis_window(
    matches: pd.DataFrame, start_date: str | None, end_date: str | None
) -> pd.DataFrame:
    dated = matches.copy()
    dated["date"] = pd.to_datetime(dated.get("date"), errors="coerce")
    in_window = pd.Series(True, index=dated.index)
    if start_date is not None:
        in_window &= dated["date"] >= pd.Timestamp(start_date)
    if end_date is not None:
        in_window &= dated["date"] <= pd.Timestamp(end_date)
    return dated.loc[in_window]


def _apply_tournament_scope(
    matches: pd.DataFrame, tournament_names: Sequence[str] | None
) -> pd.DataFrame:
    if tournament_names is None:
        return matches
    tournament = matches.get("tournament", pd.Series(index=matches.index, dtype=object))
    return matches.loc[tournament.isin(tournament_names)]


def _append_exclusion_reasons(matches: pd.DataFrame) -> pd.DataFrame:
    audited = matches.copy()
    audited["exclusion_reasons"] = [
        _exclusion_reasons(row) for row in audited.to_dict(orient="records")
    ]
    return audited


def _exclusion_reasons(row: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    if pd.isna(row.get("date")):
        reasons.append("missing_date")
    if _blank(row.get("home_team")) or _blank(row.get("away_team")):
        reasons.append("missing_team")
    if not _valid_score(row.get("home_score")) or not _valid_score(row.get("away_score")):
        reasons.append("missing_score")
    if _blank(row.get("tournament")):
        reasons.append("missing_tournament")
    if _missing_location(row):
        reasons.append("missing_location")
    elif _ambiguous_location(row):
        reasons.append("ambiguous_location")
    return reasons


def _excluded_by_reason(excluded: pd.DataFrame) -> pd.DataFrame:
    reasons = [
        reason
        for row_reasons in excluded.get("exclusion_reasons", pd.Series(dtype=object))
        for reason in row_reasons
    ]
    if not reasons:
        return pd.DataFrame(columns=["match_count"]).rename_axis("exclusion_reason")
    return (
        pd.Series(reasons, name="exclusion_reason")
        .value_counts()
        .rename_axis("exclusion_reason")
        .to_frame("match_count")
        .sort_index()
    )


def _location_problems(excluded: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for row in excluded.to_dict(orient="records"):
        for problem_type in ("missing_location", "ambiguous_location"):
            if problem_type in row["exclusion_reasons"]:
                records.append(
                    {
                        "problem_type": problem_type,
                        "date": _date_value(row.get("date")),
                        "home_team": row.get("home_team"),
                        "away_team": row.get("away_team"),
                        "city": row.get("city"),
                        "country": row.get("country"),
                    }
                )
    return pd.DataFrame.from_records(
        records,
        columns=["problem_type", "date", "home_team", "away_team", "city", "country"],
    )


def _manual_override_candidates(location_problems: pd.DataFrame) -> pd.DataFrame:
    if location_problems.empty:
        return pd.DataFrame(columns=["problem_type", "city", "country", "example_count"])
    return (
        location_problems.groupby(["problem_type", "city", "country"], dropna=False)
        .size()
        .reset_index(name="example_count")
        .sort_values(["problem_type", "example_count"], ascending=[True, False])
    )


def _valid_score(value: Any) -> bool:
    return pd.notna(pd.to_numeric(value, errors="coerce"))


def _missing_location(row: dict[str, Any]) -> bool:
    return _blank(row.get("city")) or _blank(row.get("country"))


def _ambiguous_location(row: dict[str, Any]) -> bool:
    return _ambiguous_value(row.get("city")) or _ambiguous_value(row.get("country"))


def _blank(value: Any) -> bool:
    return pd.isna(value) or str(value).strip() == ""


def _ambiguous_value(value: Any) -> bool:
    if _blank(value):
        return False
    return str(value).strip().lower() in AMBIGUOUS_LOCATION_VALUES


def _date_value(value: Any) -> str | Any:
    if pd.isna(value):
        return value
    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()
    return value
