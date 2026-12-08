from __future__ import annotations

from pathlib import Path

from dw_ai.artifacts import build_artifact_zip
from dw_ai.ingestion import ingest_files
from dw_ai.modelling import deterministic_model_plan
from dw_ai.profiling import is_period_name, profile_duckdb


def test_demo_data_scenarios_are_small_and_modelable() -> None:
    base = Path("test_data")
    scenarios = ["easy_retail", "medium_university", "hard_healthcare"]

    for scenario in scenarios:
        paths = sorted((base / scenario).glob("*.csv"))
        assert paths, f"{scenario} should include CSV files"

        conn, registry = ingest_files(paths)
        profile = profile_duckdb(conn, registry, sample_rows=20)
        plan = deterministic_model_plan(profile)
        zip_bytes, artifact = build_artifact_zip(plan, profile, registry)

        assert all(table.row_count <= 20 for table in profile.tables)
        assert plan.facts, f"{scenario} should generate at least one fact"
        assert zip_bytes
        assert "diagram_compact.mmd" in artifact.files
        fact_names = {fact.name for fact in plan.facts}
        assert "fct_employee" not in fact_names
        assert "fct_provider" not in fact_names


def test_medium_university_is_english_and_has_clear_enrollment_pattern() -> None:
    base = Path("test_data/medium_university")
    conn, registry = ingest_files(sorted(base.glob("*.csv")))
    profile = profile_duckdb(conn, registry, sample_rows=20)
    plan = deterministic_model_plan(profile)

    assert {source.name for source in registry.tables} == {
        "course_components",
        "enrollments",
        "instructors",
        "program_courses",
        "students",
    }
    assert any(fact.name == "fct_enrollment" for fact in plan.facts)
    assert {"dim_student", "dim_instructor", "dim_course_component"}.issubset({dimension.name for dimension in plan.dimensions})
    # v0.2.0: year and term are period attributes (integers), not calendar dates,
    # so they are neither date roles nor measures of the enrollment fact.
    enrollment_columns = {column.name: column for column in profile.table("enrollments").columns}
    assert not enrollment_columns["year"].is_temporal and is_period_name("year")
    assert not enrollment_columns["term"].is_temporal and is_period_name("term")
    fact = next(fact for fact in plan.facts if fact.name == "fct_enrollment")
    assert {"year", "term"}.isdisjoint(fact.measures) and {"year", "term"}.isdisjoint(fact.date_columns)
