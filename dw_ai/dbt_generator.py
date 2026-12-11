"""dbt project renderer.

This module converts a model plan and source profile into plain-text dbt files:
sources, staging views, marts, tests, docs, project config, and diagrams.
"""

from __future__ import annotations

import yaml

from dw_ai.diagram import build_compact_mermaid_diagram, build_mermaid_diagram
from dw_ai.models import ArtifactBundle, DatasetProfile, DimensionModel, FactModel, ModelPlan, SourceRegistry, TableProfile
from dw_ai.utils import quote_ident


def generate_dbt_project(plan: ModelPlan, profile: DatasetProfile, registry: SourceRegistry) -> ArtifactBundle:
    """Render a complete dbt DuckDB project from a validated dimensional model plan."""
    files: dict[str, str] = {
        "dbt_project.yml": _dbt_project_yml(),
        "profiles.yml.example": _profiles_yml(),
        "README.md": _readme(plan),
        "models/sources.yml": _sources_yml(profile, registry),
        "models/marts/schema.yml": _schema_yml(plan, profile),
    }

    for table in profile.tables:
        files[f"models/staging/stg_{table.name}.sql"] = _staging_model_sql(table)

    if plan.date_dimension:
        files["models/marts/dim_date.sql"] = _date_dimension_sql(plan, profile)

    for dimension in plan.dimensions:
        if dimension.name == "dim_date":
            continue
        files[f"models/marts/{dimension.name}.sql"] = _dimension_sql(dimension, profile)

    for fact in plan.facts:
        files[f"models/marts/{fact.name}.sql"] = _fact_sql(fact, plan, profile)

    diagram = build_mermaid_diagram(plan, profile)
    compact_diagram = build_compact_mermaid_diagram(plan)
    files["diagram.mmd"] = diagram
    files["diagram_compact.mmd"] = compact_diagram
    return ArtifactBundle(files=files, diagram=diagram)


def _dbt_project_yml() -> str:
    return yaml.safe_dump(
        {
            "name": "dw_ai_generated",
            "version": "1.0.0",
            "config-version": 2,
            "profile": "dw_ai_duckdb",
            "model-paths": ["models"],
            "models": {
                "dw_ai_generated": {
                    "staging": {"+materialized": "view"},
                    "marts": {"+materialized": "table"},
                }
            },
        },
        sort_keys=False,
    )


def _profiles_yml() -> str:
    return yaml.safe_dump(
        {
            "dw_ai_duckdb": {
                "target": "dev",
                "outputs": {
                    "dev": {
                        "type": "duckdb",
                        "path": "dw_ai.duckdb",
                        "threads": 4,
                    }
                },
            }
        },
        sort_keys=False,
    )


def _sources_yml(profile: DatasetProfile, registry: SourceRegistry) -> str:
    table_lookup = {source.name: source for source in registry.tables}
    return yaml.safe_dump(
        {
            "version": 2,
            "sources": [
                {
                    "name": registry.name,
                    "schema": "main",
                    "description": "Raw source tables ingested by DW-AI.",
                    "tables": [
                        {
                            "name": table.name,
                            "identifier": table_lookup.get(table.name).relation if table.name in table_lookup else table.name,
                            "description": f"Raw table generated from {table_lookup[table.name].original_name if table.name in table_lookup else table.name}.",
                            "columns": [
                                {
                                    "name": column.name,
                                    "description": f"Detected type: {column.data_type}.",
                                    **({"data_tests": ["not_null", "unique"]} if column.is_candidate_key else {}),
                                }
                                for column in table.columns
                            ],
                        }
                        for table in profile.tables
                    ],
                }
            ],
        },
        sort_keys=False,
    )


def _schema_yml(plan: ModelPlan, profile: DatasetProfile) -> str:
    models = []
    for dimension in plan.dimensions:
        columns = [{"name": dimension.surrogate_key, "data_tests": ["not_null", "unique"]}]
        columns.extend({"name": column} for column in dimension.columns if column != dimension.surrogate_key)
        models.append({"name": dimension.name, "description": dimension.description, "columns": columns})
    for fact in plan.facts:
        columns = [{"name": "fact_row_key", "data_tests": ["not_null", "unique"]}]
        columns.extend({"name": measure, **_additivity_meta(fact, measure)} for measure in fact.measures)
        for join in _fact_dimension_joins(fact, plan):
            columns.append(
                {
                    "name": join.output_key,
                    "data_tests": [
                        "not_null",
                        {"relationships": {"to": f"ref('{join.dimension.name}')", "field": join.dimension.surrogate_key}},
                    ],
                }
            )
        if plan.date_dimension:
            for date_column in _castable_date_columns(fact, profile):
                columns.append(
                    {
                        "name": f"{date_column}_key",
                        "data_tests": [{"relationships": {"to": "ref('dim_date')", "field": "date_key"}}],
                    }
                )
        models.append({"name": fact.name, "description": fact.description or fact.grain, "columns": columns})
    return yaml.safe_dump({"version": 2, "models": models}, sort_keys=False)


def _additivity_meta(fact: FactModel, measure: str) -> dict:
    additivity = fact.measure_additivity.get(measure)
    return {"meta": {"additivity": additivity}} if additivity else {}


def _staging_model_sql(table: TableProfile) -> str:
    columns = ",\n    ".join(quote_ident(column.name) for column in table.columns)
    return (
        "with source as (\n"
        f"    select * from {{{{ source('raw', '{table.name}') }}}}\n"
        ")\n\n"
        "select\n"
        f"    {columns}\n"
        "from source\n"
    )


class _DimensionJoin:
    """One join from a fact to a dimension, with a unique alias (role-playing safe)."""

    def __init__(self, dimension: DimensionModel, source_column: str, alias: str, output_key: str) -> None:
        self.dimension = dimension
        self.source_column = source_column
        self.alias = alias
        self.output_key = output_key


def _fact_dimension_joins(fact: FactModel, plan: ModelPlan) -> list[_DimensionJoin]:
    """Deduplicate the fact's dimension references and give each role its own alias.

    v0.1.0 used the dimension name as the alias, so the same dimension referenced
    twice (or dim_date referenced by the AI and again by the generator) produced a
    duplicated alias and invalid SQL. Date dimensions are handled by date roles.
    """
    lookup = {dimension.name: dimension for dimension in plan.dimensions}
    refs = []
    for ref in fact.dimensions:
        dimension = lookup.get(ref.dimension)
        if dimension is None or _is_date_dimension(dimension):
            continue
        if (ref.dimension, ref.source_column) not in [(r.dimension, r.source_column) for r in refs]:
            refs.append(ref)
    uses = {name: sum(1 for r in refs if r.dimension == name) for name in {r.dimension for r in refs}}
    joins = []
    for ref in refs:
        dimension = lookup[ref.dimension]
        if uses[ref.dimension] == 1:
            alias, output_key = ref.dimension, dimension.surrogate_key
        else:
            role = ref.source_column.removesuffix("_id").removesuffix("_code")
            alias, output_key = f"{ref.dimension}__{role}", f"{role}_{dimension.surrogate_key}"
        joins.append(_DimensionJoin(dimension, ref.source_column, alias, output_key))
    return joins


def _is_date_dimension(dimension: DimensionModel) -> bool:
    return dimension.name == "dim_date" or (dimension.source_table is None and "date" in dimension.name)


def _castable_date_columns(fact: FactModel, profile: DatasetProfile) -> list[str]:
    """Date roles that really hold dates (an AI plan may list `year` or a time of day)."""
    try:
        table = profile.table(fact.source_table)
    except KeyError:
        return []
    temporal = {column.name for column in table.columns if column.is_temporal}
    return [column for column in dict.fromkeys(fact.date_columns) if column in temporal]


def _dimension_key_columns(dimension: DimensionModel, profile: DatasetProfile) -> list[str]:
    """Columns that identify one dimension row.

    A dimension from its own table uses the natural key. A dimension derived from
    columns of another table (promotion from a coupon code, academic term from
    year + term, a junk dimension of flags) has no unique key column, so the key is
    the combination of its columns (v0.2.0).
    """
    try:
        table = profile.table(dimension.source_table or "")
        candidate_keys = {column.name for column in table.columns if column.is_candidate_key}
    except KeyError:
        candidate_keys = set()
    if dimension.natural_key and dimension.natural_key in candidate_keys:
        return [dimension.natural_key]
    keys = [dimension.natural_key] if dimension.natural_key else []
    keys += [column for column in dimension.columns if column not in keys]
    return keys


def _hash_expression(columns: list[str], prefix: str = "") -> str:
    parts = [f"coalesce(cast({prefix}{quote_ident(column)} as varchar), '(none)')" for column in columns]
    if len(parts) == 1:
        return f"md5({parts[0]})"
    return f"md5(concat_ws('|', {', '.join(parts)}))"


def _dimension_sql(dimension: DimensionModel, profile: DatasetProfile) -> str:
    if not dimension.source_table:
        return ""
    key_columns = _dimension_key_columns(dimension, profile)
    select_columns = [f"    {_hash_expression(key_columns or dimension.columns[:1])} as {dimension.surrogate_key}"]
    if dimension.natural_key:
        select_columns.append(f"    {quote_ident(dimension.natural_key)} as natural_key")
    select_columns.extend(f"    {quote_ident(column)}" for column in dimension.columns if column != dimension.natural_key)
    return (
        f"with source as (\n    select * from {{{{ ref('stg_{dimension.source_table}') }}}}\n),\n"
        "deduplicated as (\n"
        "    select distinct\n"
        + ",\n".join(select_columns)
        + "\n    from source\n"
        ")\n\n"
        "select * from deduplicated\n"
    )


def _fact_sql(fact: FactModel, plan: ModelPlan, profile: DatasetProfile) -> str:
    joins_spec = _fact_dimension_joins(fact, plan)
    date_columns = _castable_date_columns(fact, profile)
    select_columns = ["    md5(cast(row_number() over () as varchar)) as fact_row_key"]
    joins = []
    for join in joins_spec:
        dimension = join.dimension
        select_columns.append(f"    {join.alias}.{dimension.surrogate_key} as {join.output_key}")
        if dimension.source_table == fact.source_table:
            # Derived dimension: match every key column, treating NULL as a value
            # (an order without coupon joins the "(none)" promotion row).
            conditions = [
                f"source.{quote_ident(column)} is not distinct from "
                f"{join.alias}.{'natural_key' if column == dimension.natural_key else quote_ident(column)}"
                for column in _dimension_key_columns(dimension, profile)
            ]
        else:
            conditions = [f"source.{quote_ident(join.source_column)} = {join.alias}.natural_key"]
        joins.append(
            f"left join {{{{ ref('{dimension.name}') }}}} as {join.alias}\n  on " + "\n  and ".join(conditions)
        )
    if plan.date_dimension:
        # v0.2.0: every date role joins the date dimension (role-playing), not only the first one.
        for date_column in date_columns:
            alias = f"dim_date__{date_column}"
            select_columns.append(f"    {alias}.date_key as {date_column}_key")
            joins.append(
                f"left join {{{{ ref('dim_date') }}}} as {alias}\n"
                f"  on cast(source.{quote_ident(date_column)} as date) = {alias}.date_day"
            )
    select_columns.extend(f"    cast(source.{quote_ident(date_col)} as date) as {date_col}" for date_col in date_columns)
    select_columns.extend(f"    source.{quote_ident(measure)}" for measure in fact.measures)
    select_columns.extend(f"    source.{quote_ident(degenerate)}" for degenerate in fact.degenerate_dimensions)
    if len(select_columns) == 1:
        select_columns.append("    source.*")
    return (
        f"with source as (\n    select * from {{{{ ref('stg_{fact.source_table}') }}}}\n)\n\n"
        "select\n"
        + ",\n".join(select_columns)
        + "\nfrom source\n"
        + ("\n".join(joins) + "\n" if joins else "")
    )


def _date_dimension_sql(plan: ModelPlan, profile: DatasetProfile) -> str:
    date_selects = []
    for fact in plan.facts:
        for date_column in _castable_date_columns(fact, profile):
            date_selects.append(
                f"select cast({quote_ident(date_column)} as date) as date_day from {{{{ ref('stg_{fact.source_table}') }}}}"
            )
    unioned = "\nunion\n".join(date_selects) or "select current_date as date_day"
    return (
        "with dates as (\n"
        f"    {unioned}\n"
        "), distinct_dates as (\n"
        "    select distinct date_day from dates where date_day is not null\n"
        ")\n\n"
        "select\n"
        "    cast(strftime(date_day, '%Y%m%d') as integer) as date_key,\n"
        "    date_day,\n"
        "    year(date_day) as year,\n"
        "    quarter(date_day) as quarter,\n"
        "    month(date_day) as month,\n"
        "    strftime(date_day, '%B') as month_name,\n"
        "    day(date_day) as day_of_month,\n"
        "    dayofweek(date_day) as day_of_week\n"
        "from distinct_dates\n"
    )


def _readme(plan: ModelPlan) -> str:
    facts = "\n".join(f"- `{fact.name}`: {fact.grain}" for fact in plan.facts) or "- No facts generated."
    dimensions = "\n".join(f"- `{dim.name}`" for dim in plan.dimensions) or "- No dimensions generated."
    assumptions = "\n".join(f"- {item}" for item in plan.assumptions) or "- None."
    questions = "\n".join(f"- {item}" for item in plan.unresolved_questions) or "- None."
    return f"""# DW-AI Generated dbt Project

## Facts
{facts}

## Dimensions
{dimensions}

## Assumptions
{assumptions}

## Unresolved Questions
{questions}

## Run
Install `dbt-duckdb`, copy `profiles.yml.example` into your dbt profiles directory or pass it with `--profiles-dir`, load the raw tables into `dw_ai.duckdb`, then run:

```bash
dbt run
dbt test
```
"""
