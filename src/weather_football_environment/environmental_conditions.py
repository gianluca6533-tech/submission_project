"""Open-Meteo enrichment and Environmental Conditions classification."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from typing import Any
import time

import pandas as pd
import requests

from weather_football_environment.environment import configured_data_dirs


@dataclass(frozen=True)
class WeatherThresholds:
    """Candidate thresholds for weather condition assignment."""

    hot_temperature_c: float = 32.0
    hot_apparent_temperature_c: float = 35.0
    very_hot_temperature_c: float = 38.0
    very_hot_apparent_temperature_c: float = 40.0
    humid_relative_humidity_pct: float = 85.0
    rainy_precipitation_mm: float = 1.0
    high_altitude_m: float = 2000.0


@dataclass(frozen=True)
class WeatherConditionThresholdReview:
    """Profile tables used to review final weather condition thresholds."""

    thresholds: WeatherThresholds
    variable_distribution: pd.DataFrame
    weather_condition_counts: pd.DataFrame
    threshold_decisions: pd.DataFrame


class OpenMeteoLikeClient(Protocol):
    """Small client boundary used by tests, notebooks, and the real API client."""

    def geocode_location(self, city: str, country: str) -> dict[str, Any] | None:
        ...

    def fetch_daily_weather(
        self, latitude: float, longitude: float, date: str, timezone: str
    ) -> dict[str, Any] | None:
        ...

    def fetch_daily_weather_batch(
        self, locations: list[dict[str, Any]], date: str
    ) -> list[dict[str, Any] | None]:
        ...


GEOCODING_CACHE_COLUMNS = [
    "city",
    "country",
    "latitude",
    "longitude",
    "timezone",
    "altitude_m",
    "geocoding_status",
    "geocoding_reason",
]

WEATHER_COLUMNS = [
    "temperature_2m_max_c",
    "apparent_temperature_max_c",
    "relative_humidity_2m_mean_pct",
    "precipitation_sum_mm",
    "wind_speed_10m_kmh",
    "wind_gusts_10m_kmh",
    "weather_lookup_status",
    "weather_lookup_reason",
]

WEATHER_CACHE_COLUMNS = ["city", "country", "date", *WEATHER_COLUMNS]
CURRENT_WEATHER_CACHE_VALUE_COLUMNS = [
    "temperature_2m_max_c",
    "apparent_temperature_max_c",
    "relative_humidity_2m_mean_pct",
    "precipitation_sum_mm",
]

WEATHER_LOOKUP_PLAN_COLUMNS = [
    "city",
    "country",
    "date",
    "latitude",
    "longitude",
    "timezone",
    "geocoding_status",
    "weather_lookup_plan_status",
    "weather_lookup_plan_reason",
    "weather_lookup_status",
    "weather_lookup_reason",
]

OPEN_METEO_WEATHER_BATCH_SIZE = 50

WEATHER_VARIABLE_COLUMNS = [
    "temperature_2m_max_c",
    "apparent_temperature_max_c",
    "relative_humidity_2m_mean_pct",
    "precipitation_sum_mm",
    "wind_speed_10m_kmh",
    "wind_gusts_10m_kmh",
    "altitude_m",
]

CONDITION_FIELD_COLUMNS = [
    "weather_conditions",
    "hot_match_flag",
    "humid_match_flag",
    "rainy_match_flag",
    "mild_weather_flag",
    "missing_weather_flag",
    "high_altitude_flag",
]


class OpenMeteoClient:
    """Minimal Open-Meteo API client for geocoding and historical weather."""

    geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
    archive_url = "https://archive-api.open-meteo.com/v1/archive"

    def __init__(
        self,
        timeout_seconds: int = 60,
        retry_attempts: int = 3,
        retry_backoff_seconds: float = 1.0,
    ):
        self.timeout_seconds = timeout_seconds
        self.retry_attempts = max(1, int(retry_attempts))
        self.retry_backoff_seconds = retry_backoff_seconds

    def geocode_location(self, city: str, country: str) -> dict[str, Any] | None:
        payload = self._get_json(
            self.geocoding_url,
            params={
                "name": city,
                "count": 10,
                "language": "en",
                "format": "json",
            },
        )
        results = payload.get("results", [])
        if not results:
            return None

        selected = _select_geocoding_result(results, country)
        return {
            "city": city,
            "country": country,
            "latitude": selected.get("latitude"),
            "longitude": selected.get("longitude"),
            "timezone": selected.get("timezone"),
            "altitude_m": selected.get("elevation"),
            "geocoding_status": "ok",
            "geocoding_reason": "",
        }

    def fetch_daily_weather(
        self, latitude: float, longitude: float, date: str, timezone: str
    ) -> dict[str, Any] | None:
        return self.fetch_daily_weather_batch(
            [
                {
                    "latitude": latitude,
                    "longitude": longitude,
                    "timezone": timezone,
                }
            ],
            date,
        )[0]

    def fetch_daily_weather_batch(
        self, locations: list[dict[str, Any]], date: str
    ) -> list[dict[str, Any] | None]:
        payload = self._get_json(
            self.archive_url,
            params={
                "latitude": ",".join(
                    str(location["latitude"]) for location in locations
                ),
                "longitude": ",".join(
                    str(location["longitude"]) for location in locations
                ),
                "start_date": date,
                "end_date": date,
                "daily": ",".join(
                    [
                        "temperature_2m_max",
                        "apparent_temperature_max",
                        "relative_humidity_2m_mean",
                        "precipitation_sum",
                        "wind_speed_10m_max",
                        "wind_gusts_10m_max",
                    ]
                ),
                "timezone": ",".join(
                    str(location.get("timezone") or "UTC") for location in locations
                ),
                "wind_speed_unit": "kmh",
            },
        )
        responses = payload if isinstance(payload, list) else [payload]
        return [_daily_weather_from_open_meteo_response(item) for item in responses]

    def _get_json(self, url: str, params: dict[str, Any]) -> Any:
        last_exception: Exception | None = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=self.timeout_seconds,
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as exc:
                last_exception = exc
                if attempt == self.retry_attempts:
                    break
                time.sleep(self.retry_backoff_seconds * attempt)
        if last_exception is not None:
            raise last_exception
        raise RuntimeError("Open-Meteo request failed without an exception")


def save_environmental_condition_outputs(
    team_matches: pd.DataFrame,
    processed_dir: str | Path | None = None,
    client: OpenMeteoLikeClient | None = None,
    cache_dir: str | Path | None = None,
    thresholds: WeatherThresholds | None = None,
    max_workers: int = 2,
) -> Path:
    """Enrich Team Match records and persist CSV, Parquet, and failure outputs."""

    if client is None:
        client = OpenMeteoClient()

    output_root = (
        Path(processed_dir)
        if processed_dir is not None
        else configured_data_dirs()["processed"]
    )
    output_dir = output_root / "environmental_conditions"
    output_dir.mkdir(parents=True, exist_ok=True)
    active_cache_dir = Path(cache_dir) if cache_dir is not None else output_dir / "cache"

    enriched = enrich_team_matches_with_environmental_conditions(
        team_matches,
        client=client,
        cache_dir=active_cache_dir,
        thresholds=thresholds,
        max_workers=max_workers,
    )

    enriched.to_csv(output_dir / "team_matches_environmental_conditions.csv", index=False)
    enriched.to_parquet(
        output_dir / "team_matches_environmental_conditions.parquet", index=False
    )
    _lookup_failures(enriched).to_csv(
        output_dir / "weather_lookup_failures.csv", index=False
    )
    weather_cache_path = active_cache_dir / "open_meteo_weather_cache.csv"
    build_weather_lookup_plan(enriched, _load_weather_cache(weather_cache_path)).to_csv(
        output_dir / "weather_lookup_plan.csv", index=False
    )
    return output_dir


def enrich_team_matches_with_environmental_conditions(
    team_matches: pd.DataFrame,
    client: OpenMeteoLikeClient,
    cache_dir: str | Path,
    thresholds: WeatherThresholds | None = None,
    max_workers: int = 2,
) -> pd.DataFrame:
    """Enrich Team Match records with cached geocoding and daily weather."""

    cache_root = Path(cache_dir)
    cache_root.mkdir(parents=True, exist_ok=True)
    geocoding_cache_path = cache_root / "open_meteo_geocoding_cache.csv"
    weather_cache_path = cache_root / "open_meteo_weather_cache.csv"
    geocoding_cache = _load_geocoding_cache(geocoding_cache_path)
    weather_cache = _load_weather_cache(weather_cache_path)

    enriched = team_matches.copy()
    enriched["date"] = pd.to_datetime(enriched["date"], errors="coerce").dt.date.astype(str)
    location_lookup = _geocode_locations(
        enriched,
        client,
        geocoding_cache,
        cache_path=geocoding_cache_path,
        max_workers=max_workers,
    )
    _save_geocoding_cache(location_lookup, geocoding_cache_path)

    enriched = enriched.merge(
        location_lookup,
        on=["city", "country"],
        how="left",
        validate="many_to_one",
    )
    weather_lookup = _fetch_weather_for_team_matches(
        enriched,
        client,
        weather_cache,
        cache_path=weather_cache_path,
        max_workers=max_workers,
    )
    _save_weather_cache(weather_lookup, weather_cache_path)
    enriched = enriched.merge(
        weather_lookup,
        on=["city", "country", "date"],
        how="left",
        validate="many_to_one",
    )
    enriched["weather_lookup_status"] = enriched["weather_lookup_status"].fillna(
        "missing"
    )
    enriched["weather_lookup_reason"] = enriched["weather_lookup_reason"].fillna(
        "weather_not_available"
    )
    return assign_environmental_condition_fields(enriched, thresholds)


def assign_environmental_condition_fields(
    observations: pd.DataFrame, thresholds: WeatherThresholds | None = None
) -> pd.DataFrame:
    """Add non-exclusive weather condition flags and altitude context."""

    active_thresholds = thresholds or WeatherThresholds()
    enriched = observations.copy()
    condition_records = [
        _condition_record(row, active_thresholds)
        for row in enriched.to_dict(orient="records")
    ]
    condition_frame = pd.DataFrame.from_records(condition_records, index=enriched.index)
    return pd.concat([enriched, condition_frame], axis=1)


def review_weather_condition_thresholds(
    observations: pd.DataFrame,
    thresholds: WeatherThresholds | None = None,
    small_sample_min_team_matches: int = 30,
) -> WeatherConditionThresholdReview:
    """Profile weather variables and weather condition sample sizes."""

    active_thresholds = thresholds or WeatherThresholds()
    classified = _classified_for_threshold_review(observations, active_thresholds)
    return WeatherConditionThresholdReview(
        thresholds=active_thresholds,
        variable_distribution=_weather_variable_distribution(classified),
        weather_condition_counts=_weather_condition_counts(
            classified, small_sample_min_team_matches
        ),
        threshold_decisions=_threshold_decisions(
            classified, active_thresholds, small_sample_min_team_matches
        ),
    )


def _condition_record(
    row: dict[str, Any], thresholds: WeatherThresholds
) -> dict[str, bool | str]:
    if _has_missing_weather(row):
        return {
            "weather_conditions": "missing_weather",
            "hot_match_flag": False,
            "humid_match_flag": False,
            "rainy_match_flag": False,
            "mild_weather_flag": False,
            "missing_weather_flag": True,
            "high_altitude_flag": _is_high_altitude(row, thresholds),
        }

    hot = _is_hot(row, thresholds)
    humid = _is_humid(row, thresholds)
    rainy = _is_rainy(row, thresholds)
    mild = not (hot or humid or rainy)
    active_conditions = [
        condition
        for condition, is_active in {
            "hot": hot,
            "humid": humid,
            "rainy": rainy,
        }.items()
        if is_active
    ]

    return {
        "weather_conditions": ",".join(active_conditions) if active_conditions else "mild",
        "hot_match_flag": hot,
        "humid_match_flag": humid,
        "rainy_match_flag": rainy,
        "mild_weather_flag": mild,
        "missing_weather_flag": False,
        "high_altitude_flag": _is_high_altitude(row, thresholds),
    }


def _classified_for_threshold_review(
    observations: pd.DataFrame, thresholds: WeatherThresholds
) -> pd.DataFrame:
    base = observations.drop(
        columns=[
            column for column in CONDITION_FIELD_COLUMNS if column in observations.columns
        ],
        errors="ignore",
    )
    return assign_environmental_condition_fields(base, thresholds)


def _weather_variable_distribution(observations: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for column in WEATHER_VARIABLE_COLUMNS:
        values = pd.to_numeric(observations.get(column), errors="coerce")
        records.append(
            {
                "variable": column,
                "non_null_team_matches": int(values.notna().sum()),
                "min": _rounded_quantile(values, 0.0),
                "p25": _rounded_quantile(values, 0.25),
                "median": _rounded_quantile(values, 0.5),
                "p75": _rounded_quantile(values, 0.75),
                "max": _rounded_quantile(values, 1.0),
                "mean": _rounded_mean(values),
            }
        )
    return pd.DataFrame.from_records(records)


def _weather_condition_counts(
    observations: pd.DataFrame, small_sample_min_team_matches: int
) -> pd.DataFrame:
    total_rows = len(observations)
    counts = pd.DataFrame.from_records(
        [
            {
                "weather_condition": "hot",
                "team_matches": int(observations["hot_match_flag"].sum()),
            },
            {
                "weather_condition": "humid",
                "team_matches": int(observations["humid_match_flag"].sum()),
            },
            {
                "weather_condition": "rainy",
                "team_matches": int(observations["rainy_match_flag"].sum()),
            },
            {
                "weather_condition": "mild",
                "team_matches": int(observations["mild_weather_flag"].sum()),
            },
            {
                "weather_condition": "missing_weather",
                "team_matches": int(observations["missing_weather_flag"].sum()),
            },
        ]
    ).sort_values(["team_matches", "weather_condition"], ascending=[False, True])
    counts["share_of_team_matches"] = counts["team_matches"].apply(
        lambda count: _share(count, total_rows)
    )
    counts["sample_note"] = counts["team_matches"].apply(
        lambda count: _sample_note(count, small_sample_min_team_matches)
    )
    return counts


def _threshold_decisions(
    observations: pd.DataFrame,
    thresholds: WeatherThresholds,
    small_sample_min_team_matches: int,
) -> pd.DataFrame:
    rows = [
        _threshold_decision_row(
            condition="hot",
            threshold=(
                f"daily max temperature >= {thresholds.hot_temperature_c:.1f} C or "
                f"daily max apparent >= {thresholds.hot_apparent_temperature_c:.1f} C"
            ),
            team_matches=int(observations["hot_match_flag"].sum()),
            total_rows=len(observations),
            classification_role="condition_flag",
            small_sample_min_team_matches=small_sample_min_team_matches,
        ),
        _threshold_decision_row(
            condition="very_hot",
            threshold=(
                f"daily max temperature >= {thresholds.very_hot_temperature_c:.1f} C or "
                f"daily max apparent >= {thresholds.very_hot_apparent_temperature_c:.1f} C"
            ),
            team_matches=sum(
                _is_very_hot(row, thresholds) for row in _records(observations)
            ),
            total_rows=len(observations),
            classification_role="supporting_context",
            small_sample_min_team_matches=small_sample_min_team_matches,
        ),
        _threshold_decision_row(
            condition="rainy",
            threshold=f"daily precipitation sum >= {thresholds.rainy_precipitation_mm:.1f} mm",
            team_matches=int(observations["rainy_match_flag"].sum()),
            total_rows=len(observations),
            classification_role="condition_flag",
            small_sample_min_team_matches=small_sample_min_team_matches,
        ),
        _threshold_decision_row(
            condition="humid",
            threshold=f"relative humidity >= {thresholds.humid_relative_humidity_pct:.1f} %",
            team_matches=int(observations["humid_match_flag"].sum()),
            total_rows=len(observations),
            classification_role="condition_flag",
            small_sample_min_team_matches=small_sample_min_team_matches,
        ),
        _threshold_decision_row(
            condition="mild",
            threshold="no hot, humid, or rainy condition",
            team_matches=int(observations["mild_weather_flag"].sum()),
            total_rows=len(observations),
            classification_role="condition_flag",
            small_sample_min_team_matches=small_sample_min_team_matches,
        ),
        _threshold_decision_row(
            condition="high_altitude",
            threshold=f"altitude >= {thresholds.high_altitude_m:.1f} m",
            team_matches=int(observations["high_altitude_flag"].sum()),
            total_rows=len(observations),
            classification_role="altitude_context",
            small_sample_min_team_matches=small_sample_min_team_matches,
        ),
    ]
    return pd.DataFrame.from_records(rows)


def _threshold_decision_row(
    condition: str,
    threshold: str,
    team_matches: int,
    total_rows: int,
    classification_role: str,
    small_sample_min_team_matches: int,
) -> dict[str, Any]:
    return {
        "condition": condition,
        "threshold": threshold,
        "team_matches": int(team_matches),
        "share_of_team_matches": _share(team_matches, total_rows),
        "sample_note": _sample_note(team_matches, small_sample_min_team_matches),
        "classification_role": classification_role,
    }


def _is_very_hot(row: dict[str, Any], thresholds: WeatherThresholds) -> bool:
    return _at_least(
        row.get("temperature_2m_max_c"), thresholds.very_hot_temperature_c
    ) or _at_least(
        row.get("apparent_temperature_max_c"),
        thresholds.very_hot_apparent_temperature_c,
    )


def _records(observations: pd.DataFrame) -> list[dict[str, Any]]:
    return observations.to_dict(orient="records")


def _rounded_quantile(values: pd.Series, quantile: float) -> float | None:
    clean_values = values.dropna()
    if clean_values.empty:
        return None
    return round(float(clean_values.quantile(quantile)), 3)


def _rounded_mean(values: pd.Series) -> float | None:
    clean_values = values.dropna()
    if clean_values.empty:
        return None
    return round(float(clean_values.mean()), 3)


def _share(count: int, total_rows: int) -> float:
    if total_rows == 0:
        return 0.0
    return round(float(count) / total_rows, 4)


def _sample_note(count: int, small_sample_min_team_matches: int) -> str:
    if count < small_sample_min_team_matches:
        return "small_sample"
    return "usable_sample"


def _is_hot(row: dict[str, Any], thresholds: WeatherThresholds) -> bool:
    return _at_least(
        row.get("temperature_2m_max_c"), thresholds.hot_temperature_c
    ) or _at_least(
        row.get("apparent_temperature_max_c"), thresholds.hot_apparent_temperature_c
    )


def _is_humid(row: dict[str, Any], thresholds: WeatherThresholds) -> bool:
    return _at_least(
        row.get("relative_humidity_2m_mean_pct"),
        thresholds.humid_relative_humidity_pct,
    )


def _is_rainy(row: dict[str, Any], thresholds: WeatherThresholds) -> bool:
    return _at_least(row.get("precipitation_sum_mm"), thresholds.rainy_precipitation_mm)


def _is_high_altitude(row: dict[str, Any], thresholds: WeatherThresholds) -> bool:
    return _at_least(row.get("altitude_m"), thresholds.high_altitude_m)


def _at_least(value: Any, threshold: float) -> bool:
    if pd.isna(value):
        return False
    return float(value) >= threshold


def _has_missing_weather(row: dict[str, Any]) -> bool:
    lookup_status = row.get("weather_lookup_status")
    if pd.notna(lookup_status) and str(lookup_status) not in {"", "ok"}:
        return True
    weather_values = [
        row.get(column)
        for column in WEATHER_VARIABLE_COLUMNS
        if column != "altitude_m"
    ]
    return all(pd.isna(value) for value in weather_values)


def _load_geocoding_cache(path: Path) -> pd.DataFrame:
    if not path.is_file():
        return pd.DataFrame(columns=GEOCODING_CACHE_COLUMNS)
    cache = pd.read_csv(path)
    return _cacheable_geocoding_records(cache)


def _save_geocoding_cache(cache: pd.DataFrame, path: Path) -> None:
    _cacheable_geocoding_records(cache).loc[:, GEOCODING_CACHE_COLUMNS].to_csv(
        path, index=False
    )


def _cacheable_geocoding_records(cache: pd.DataFrame) -> pd.DataFrame:
    if cache.empty:
        return pd.DataFrame(columns=GEOCODING_CACHE_COLUMNS)
    cacheable = cache.loc[cache["geocoding_status"] != "failed"]
    return cacheable.loc[:, GEOCODING_CACHE_COLUMNS].drop_duplicates(
        ["city", "country"], keep="last"
    )


def _load_weather_cache(path: Path) -> pd.DataFrame:
    if not path.is_file():
        return pd.DataFrame(columns=WEATHER_CACHE_COLUMNS)
    cache = pd.read_csv(path)
    cache["date"] = pd.to_datetime(cache["date"], errors="coerce").dt.date.astype(str)
    cache = _cacheable_weather_records(cache)
    return cache.reindex(columns=WEATHER_CACHE_COLUMNS).drop_duplicates(
        ["city", "country", "date"], keep="last"
    )


def _save_weather_cache(cache: pd.DataFrame, path: Path) -> None:
    _cacheable_weather_records(cache).loc[:, WEATHER_CACHE_COLUMNS].drop_duplicates(
        ["city", "country", "date"], keep="last"
    ).to_csv(path, index=False)


def _cacheable_weather_records(cache: pd.DataFrame) -> pd.DataFrame:
    if cache.empty:
        return pd.DataFrame(columns=WEATHER_CACHE_COLUMNS)
    normalised = cache.reindex(columns=WEATHER_CACHE_COLUMNS)
    status = normalised["weather_lookup_status"]
    has_current_weather_values = (
        normalised[CURRENT_WEATHER_CACHE_VALUE_COLUMNS].notna().any(axis=1)
    )
    cacheable = normalised.loc[
        (status == "failed") | ((status == "ok") & has_current_weather_values)
    ]
    return cacheable.loc[:, WEATHER_CACHE_COLUMNS]


def build_weather_lookup_plan(
    enriched_team_matches: pd.DataFrame, weather_cache: pd.DataFrame
) -> pd.DataFrame:
    """Plan the unique match-day weather lookups before calling the API."""

    cached_by_key = {
        _weather_key(row["city"], row["country"], row["date"]): row
        for row in weather_cache.to_dict(orient="records")
        if row.get("weather_lookup_status") in {"ok", "failed"}
    }
    unique_match_dates = (
        enriched_team_matches[
            [
                "city",
                "country",
                "date",
                "latitude",
                "longitude",
                "timezone",
                "geocoding_status",
            ]
        ]
        .drop_duplicates()
        .sort_values(["date", "country", "city"])
        .to_dict(orient="records")
    )
    records: list[dict[str, Any]] = []
    for row in unique_match_dates:
        key = _weather_key(row["city"], row["country"], row["date"])
        cached = cached_by_key.get(key)
        if cached is not None:
            cache_status = str(cached.get("weather_lookup_status"))
            plan_status = "cached" if cache_status == "ok" else "cached_failed"
            records.append(
                {
                    **_lookup_plan_base(row),
                    "weather_lookup_plan_status": plan_status,
                    "weather_lookup_plan_reason": "",
                    "weather_lookup_status": cache_status,
                    "weather_lookup_reason": cached.get("weather_lookup_reason", ""),
                }
            )
            continue
        if row.get("geocoding_status") != "ok" or pd.isna(row.get("latitude")):
            records.append(
                {
                    **_lookup_plan_base(row),
                    "weather_lookup_plan_status": "missing_geocode",
                    "weather_lookup_plan_reason": "geocoding_not_available",
                    "weather_lookup_status": "missing",
                    "weather_lookup_reason": "geocoding_not_available",
                }
            )
            continue
        records.append(
            {
                **_lookup_plan_base(row),
                "weather_lookup_plan_status": "pending",
                "weather_lookup_plan_reason": "",
                "weather_lookup_status": "",
                "weather_lookup_reason": "",
            }
        )
    return pd.DataFrame.from_records(records, columns=WEATHER_LOOKUP_PLAN_COLUMNS)


def _lookup_plan_base(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "city": row["city"],
        "country": row["country"],
        "date": row["date"],
        "latitude": row.get("latitude"),
        "longitude": row.get("longitude"),
        "timezone": row.get("timezone"),
        "geocoding_status": row.get("geocoding_status"),
    }


def _geocode_locations(
    team_matches: pd.DataFrame,
    client: OpenMeteoLikeClient,
    cache: pd.DataFrame,
    cache_path: Path | None = None,
    progress_every: int = 25,
    max_workers: int = 2,
) -> pd.DataFrame:
    active_workers = _normalise_worker_count(max_workers)
    cached_by_key = {
        _location_key(row["city"], row["country"]): row
        for row in cache.to_dict(orient="records")
    }
    records: list[dict[str, Any]] = [
        _normalise_geocoding_record(row, row["city"], row["country"])
        for row in cache.to_dict(orient="records")
    ]
    unique_locations = (
        team_matches[["city", "country"]]
        .drop_duplicates()
        .sort_values(["country", "city"])
        .to_dict(orient="records")
    )
    print(
        f"Geocoding: {len(unique_locations)} locations "
        f"({len(cached_by_key)} cached, {active_workers} workers)",
        flush=True,
    )

    uncached_locations = [
        (index, location)
        for index, location in enumerate(unique_locations, start=1)
        if _location_key(location["city"], location["country"]) not in cached_by_key
    ]
    if not uncached_locations:
        return pd.DataFrame.from_records(records, columns=GEOCODING_CACHE_COLUMNS)

    completed = 0
    for index, record in _parallel_map(
        uncached_locations,
        lambda item: _fetch_geocoding_record(item, client, len(unique_locations)),
        active_workers,
    ):
        completed += 1
        records.append(record)
        if cache_path is not None:
            _save_geocoding_cache(
                pd.DataFrame.from_records(records, columns=GEOCODING_CACHE_COLUMNS),
                cache_path,
            )
        if completed % progress_every == 0 or completed == len(uncached_locations):
            print(
                "Geocoding progress: "
                f"{completed}/{len(uncached_locations)} new locations "
                f"({index}/{len(unique_locations)} scanned)",
                flush=True,
            )

    return pd.DataFrame.from_records(records, columns=GEOCODING_CACHE_COLUMNS)


def _fetch_geocoding_record(
    item: tuple[int, dict[str, Any]],
    client: OpenMeteoLikeClient,
    total_locations: int,
) -> tuple[int, dict[str, Any]]:
    index, location = item
    city = str(location["city"])
    country = str(location["country"])
    print(
        f"Geocoding request: {index}/{total_locations} {city}, {country}",
        flush=True,
    )
    try:
        geocoded = client.geocode_location(city, country)
    except Exception as exc:
        geocoded = {
            "geocoding_status": "failed",
            "geocoding_reason": f"{type(exc).__name__}: {exc}",
        }
    return index, _normalise_geocoding_record(geocoded, city, country)


def _normalise_geocoding_record(
    record: dict[str, Any] | None, city: str, country: str
) -> dict[str, Any]:
    if not record:
        record = {
            "geocoding_status": "missing",
            "geocoding_reason": "location_not_found",
        }
    return {
        "city": city,
        "country": country,
        "latitude": record.get("latitude"),
        "longitude": record.get("longitude"),
        "timezone": record.get("timezone"),
        "altitude_m": record.get("altitude_m"),
        "geocoding_status": record.get("geocoding_status", "ok"),
        "geocoding_reason": record.get("geocoding_reason", ""),
    }


def _fetch_weather_for_team_matches(
    enriched_team_matches: pd.DataFrame,
    client: OpenMeteoLikeClient,
    cache: pd.DataFrame,
    cache_path: Path | None = None,
    progress_every: int = 25,
    max_workers: int = 2,
) -> pd.DataFrame:
    active_workers = _normalise_worker_count(max_workers)
    lookup_plan = build_weather_lookup_plan(enriched_team_matches, cache)
    cached_by_key = {
        _weather_key(row["city"], row["country"], row["date"]): row
        for row in cache.to_dict(orient="records")
        if row.get("weather_lookup_status") in {"ok", "failed"}
    }
    records: list[dict[str, Any]] = []
    planned_records = lookup_plan.to_dict(orient="records")
    cached_count = int(
        lookup_plan["weather_lookup_plan_status"].isin(["cached", "cached_failed"]).sum()
    )
    print(
        f"Weather lookup: {len(planned_records)} match-days "
        f"({cached_count} cached, {active_workers} workers)",
        flush=True,
    )
    uncached_match_dates: list[tuple[int, dict[str, Any]]] = []
    for index, row in enumerate(planned_records, start=1):
        base = {
            "city": row["city"],
            "country": row["country"],
            "date": row["date"],
        }
        plan_status = row["weather_lookup_plan_status"]
        if plan_status in {"cached", "cached_failed"}:
            cached = cached_by_key[_weather_key(row["city"], row["country"], row["date"])]
            records.append({**base, **_normalise_weather_record(cached)})
            if index % progress_every == 0:
                print(
                    f"Weather lookup progress: {index}/{len(planned_records)} match-days",
                    flush=True,
                )
            continue
        if plan_status == "missing_geocode":
            records.append(
                {
                    **base,
                    **_empty_weather_record("geocoding_not_available"),
                }
            )
            continue
        uncached_match_dates.append((index, row))

    if not uncached_match_dates:
        return pd.DataFrame.from_records(
            records, columns=["city", "country", "date", *WEATHER_COLUMNS]
        )

    completed = 0
    for batch_records in _fetch_uncached_weather_records(
        uncached_match_dates,
        client,
        len(planned_records),
        active_workers,
    ):
        completed += len(batch_records)
        records.extend(batch_records)
        if cache_path is not None and (
            completed % progress_every == 0 or completed == len(uncached_match_dates)
        ):
            current_records = pd.DataFrame.from_records(
                records, columns=WEATHER_CACHE_COLUMNS
            )
            progress_cache = (
                current_records
                if cache.empty
                else pd.concat([cache, current_records], ignore_index=True)
            )
            _save_weather_cache(progress_cache, cache_path)
        if completed % progress_every == 0 or completed == len(uncached_match_dates):
            index = max(record["_lookup_index"] for record in batch_records)
            print(
                "Weather lookup progress: "
                f"{completed}/{len(uncached_match_dates)} new match-days "
                f"({index}/{len(planned_records)} scanned)",
                flush=True,
            )
        for record in batch_records:
            record.pop("_lookup_index", None)
    return pd.DataFrame.from_records(
        records, columns=["city", "country", "date", *WEATHER_COLUMNS]
    )


def _fetch_uncached_weather_records(
    uncached_match_dates: list[tuple[int, dict[str, Any]]],
    client: OpenMeteoLikeClient,
    total_match_dates: int,
    active_workers: int,
):
    batch_fetch = getattr(client, "fetch_daily_weather_batch", None)
    if not callable(batch_fetch):
        for index, record in _parallel_map(
            uncached_match_dates,
            lambda item: _fetch_weather_record(item, client, total_match_dates),
            active_workers,
        ):
            record["_lookup_index"] = index
            yield [record]
        return

    batches = _weather_batches_by_date(uncached_match_dates)
    for batch_records in _parallel_map(
        batches,
        lambda batch: _fetch_weather_batch_records(batch, client, total_match_dates),
        active_workers,
    ):
        yield batch_records


def _weather_batches_by_date(
    uncached_match_dates: list[tuple[int, dict[str, Any]]],
    batch_size: int = OPEN_METEO_WEATHER_BATCH_SIZE,
) -> list[list[tuple[int, dict[str, Any]]]]:
    batches: list[list[tuple[int, dict[str, Any]]]] = []
    by_date: dict[str, list[tuple[int, dict[str, Any]]]] = {}
    for item in uncached_match_dates:
        _, row = item
        by_date.setdefault(str(row["date"]), []).append(item)

    for date in sorted(by_date):
        rows = by_date[date]
        for start in range(0, len(rows), batch_size):
            batches.append(rows[start : start + batch_size])
    return batches


def _fetch_weather_batch_records(
    batch: list[tuple[int, dict[str, Any]]],
    client: OpenMeteoLikeClient,
    total_match_dates: int,
) -> list[dict[str, Any]]:
    first_index = batch[0][0]
    last_index = batch[-1][0]
    date = str(batch[0][1]["date"])
    print(
        "Weather batch request: "
        f"{first_index}-{last_index}/{total_match_dates} on {date} "
        f"({len(batch)} locations)",
        flush=True,
    )
    try:
        weather_records = client.fetch_daily_weather_batch(
            [_weather_batch_location(row) for _, row in batch], date
        )
    except Exception as exc:
        weather_records = [
            {
                "weather_lookup_status": "failed",
                "weather_lookup_reason": f"{type(exc).__name__}: {exc}",
            }
            for _ in batch
        ]

    records: list[dict[str, Any]] = []
    for (index, row), weather in zip(batch, weather_records, strict=False):
        records.append(
            {
                "_lookup_index": index,
                "city": row["city"],
                "country": row["country"],
                "date": row["date"],
                **_normalise_weather_record(weather),
            }
        )
    if len(records) < len(batch):
        for index, row in batch[len(records) :]:
            records.append(
                {
                    "_lookup_index": index,
                    "city": row["city"],
                    "country": row["country"],
                    "date": row["date"],
                    **_empty_weather_record("weather_not_found"),
                }
            )
    return records


def _weather_batch_location(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
        "timezone": str(row["timezone"]),
    }


def _fetch_weather_record(
    item: tuple[int, dict[str, Any]],
    client: OpenMeteoLikeClient,
    total_match_dates: int,
) -> tuple[int, dict[str, Any]]:
    index, row = item
    base = {
        "city": row["city"],
        "country": row["country"],
        "date": row["date"],
    }
    print(
        f"Weather request: {index}/{total_match_dates} "
        f"{row['city']}, {row['country']} on {row['date']}",
        flush=True,
    )
    try:
        weather = client.fetch_daily_weather(
            float(row["latitude"]),
            float(row["longitude"]),
            str(row["date"]),
            str(row["timezone"]),
        )
    except Exception as exc:
        weather = {
            "weather_lookup_status": "failed",
            "weather_lookup_reason": f"{type(exc).__name__}: {exc}",
        }
    return index, {**base, **_normalise_weather_record(weather)}


def _normalise_worker_count(max_workers: int) -> int:
    return max(1, int(max_workers))


def _parallel_map(items: list[Any], fn: Any, max_workers: int):
    if max_workers <= 1:
        for item in items:
            yield fn(item)
        return

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(fn, item) for item in items]
        for future in as_completed(futures):
            yield future.result()


def _normalise_weather_record(record: dict[str, Any] | None) -> dict[str, Any]:
    if not record:
        return _empty_weather_record("weather_not_found")
    normalized = {column: record.get(column) for column in WEATHER_COLUMNS}
    normalized["weather_lookup_status"] = record.get("weather_lookup_status", "ok")
    normalized["weather_lookup_reason"] = record.get("weather_lookup_reason", "")
    return normalized


def _daily_weather_from_open_meteo_response(
    response: dict[str, Any],
) -> dict[str, Any] | None:
    daily = response.get("daily")
    if not daily:
        return None

    return {
        "temperature_2m_max_c": _first(daily.get("temperature_2m_max")),
        "apparent_temperature_max_c": _first(daily.get("apparent_temperature_max")),
        "relative_humidity_2m_mean_pct": _first(daily.get("relative_humidity_2m_mean")),
        "precipitation_sum_mm": _first(daily.get("precipitation_sum")),
        "wind_speed_10m_kmh": _first(daily.get("wind_speed_10m_max")),
        "wind_gusts_10m_kmh": _first(daily.get("wind_gusts_10m_max")),
        "weather_lookup_status": "ok",
        "weather_lookup_reason": "",
    }


def _empty_weather_record(reason: str) -> dict[str, Any]:
    return {
        "temperature_2m_max_c": None,
        "apparent_temperature_max_c": None,
        "relative_humidity_2m_mean_pct": None,
        "precipitation_sum_mm": None,
        "wind_speed_10m_kmh": None,
        "wind_gusts_10m_kmh": None,
        "weather_lookup_status": "missing",
        "weather_lookup_reason": reason,
    }


def _location_key(city: Any, country: Any) -> tuple[str, str]:
    return (str(city).strip().casefold(), str(country).strip().casefold())


def _weather_key(city: Any, country: Any, date: Any) -> tuple[str, str, str]:
    return (*_location_key(city, country), str(date))


def _lookup_failures(enriched: pd.DataFrame) -> pd.DataFrame:
    failure_mask = (enriched["geocoding_status"] != "ok") | (
        enriched["weather_lookup_status"] != "ok"
    )
    columns = [
        "source_match_id",
        "date",
        "city",
        "country",
        "geocoding_status",
        "geocoding_reason",
        "weather_lookup_status",
        "weather_lookup_reason",
    ]
    return enriched.loc[failure_mask, columns].drop_duplicates()


def _select_geocoding_result(
    results: list[dict[str, Any]], country: str
) -> dict[str, Any]:
    country_key = str(country).strip().casefold()
    for result in results:
        if str(result.get("country", "")).strip().casefold() == country_key:
            return result
    return results[0]


def _mean(values: list[Any] | None) -> float | None:
    clean_values = _clean_numeric_values(values)
    if not clean_values:
        return None
    return round(sum(clean_values) / len(clean_values), 3)


def _sum(values: list[Any] | None) -> float | None:
    clean_values = _clean_numeric_values(values)
    if not clean_values:
        return None
    return round(sum(clean_values), 3)


def _max(values: list[Any] | None) -> float | None:
    clean_values = _clean_numeric_values(values)
    if not clean_values:
        return None
    return round(max(clean_values), 3)


def _first(values: list[Any] | None) -> float | None:
    clean_values = _clean_numeric_values(values)
    if not clean_values:
        return None
    return round(clean_values[0], 3)


def _clean_numeric_values(values: list[Any] | None) -> list[float]:
    if not values:
        return []
    return [float(value) for value in values if pd.notna(value)]
