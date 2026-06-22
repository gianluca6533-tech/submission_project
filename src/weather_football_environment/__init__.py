"""Reusable project code for the football weather analysis."""

from weather_football_environment.environment import configured_data_dirs, smoke_status
from weather_football_environment.environmental_conditions import (
    OpenMeteoClient,
    WeatherConditionThresholdReview,
    WeatherThresholds,
    assign_environmental_condition_fields,
    build_weather_lookup_plan,
    enrich_team_matches_with_environmental_conditions,
    review_weather_condition_thresholds,
    save_environmental_condition_outputs,
)
from weather_football_environment.first_weather_performance_analysis import (
    build_altitude_context_performance_summary,
    build_first_weather_performance_analysis_dataset,
    build_strength_context_weather_summary,
    build_weather_condition_performance_summary,
    save_first_weather_performance_analysis_outputs,
)
from weather_football_environment.match_audit import (
    MatchLocationAudit,
    audit_valid_matches,
    save_valid_match_location_audit,
)
from weather_football_environment.raw_sources import (
    download_raw_csv_sources,
    inspect_raw_csv_sources,
    load_raw_csv_sources,
    save_raw_csv_inspection_summary,
)
from weather_football_environment.team_matches import (
    build_team_matches,
    save_team_match_outputs,
)
from weather_football_environment.team_strength import (
    build_missing_elo_join_report,
    build_team_name_mapping_gaps,
    build_team_strength_coverage_summary,
    download_world_football_elo_ratings,
    enrich_team_matches_with_team_strength,
    load_world_football_elo_ratings,
    parse_world_football_elo_ratings_tsv,
    save_team_strength_outputs,
)

__all__ = [
    "MatchLocationAudit",
    "OpenMeteoClient",
    "WeatherConditionThresholdReview",
    "WeatherThresholds",
    "assign_environmental_condition_fields",
    "audit_valid_matches",
    "build_altitude_context_performance_summary",
    "build_first_weather_performance_analysis_dataset",
    "build_strength_context_weather_summary",
    "build_weather_lookup_plan",
    "build_weather_condition_performance_summary",
    "build_team_matches",
    "build_missing_elo_join_report",
    "build_team_name_mapping_gaps",
    "build_team_strength_coverage_summary",
    "configured_data_dirs",
    "download_world_football_elo_ratings",
    "download_raw_csv_sources",
    "enrich_team_matches_with_environmental_conditions",
    "enrich_team_matches_with_team_strength",
    "inspect_raw_csv_sources",
    "load_world_football_elo_ratings",
    "load_raw_csv_sources",
    "parse_world_football_elo_ratings_tsv",
    "review_weather_condition_thresholds",
    "save_environmental_condition_outputs",
    "save_first_weather_performance_analysis_outputs",
    "save_team_match_outputs",
    "save_team_strength_outputs",
    "save_valid_match_location_audit",
    "save_raw_csv_inspection_summary",
    "smoke_status",
]
