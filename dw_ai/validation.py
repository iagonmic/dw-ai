"""Structural validation of a model plan (v0.2.0).

Catches plans that would generate broken dbt models: references to tables,
columns or dimensions that do not exist, and measures that are not numeric.
Used by the AI layer as a guard (an AI plan with errors falls back to the
deterministic plan) and by the evaluation in `evaluation/`.
"""

from __future__ import annotations

from collections import Counter

from dw_ai.models import DatasetProfile, ModelPlan


def is_date_dimension(dimension_name: str, source_table: str | None) -> bool:
    return dimension_name in {"dim_date", "dim_data", "dim_calendar", "dim_calendario"} or (
        source_table is None and "date" in dimension_name
    )


def plan_checks(plan: ModelPlan, profile: DatasetProfile) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    columns = {table.name: {col.name: col for col in table.columns} for table in profile.tables}
    dims = {dim.name: dim for dim in plan.dimensions}

    for dim in plan.dimensions:
        if is_date_dimension(dim.name, dim.source_table):
            continue
        if not dim.source_table:
            issues.append(_issue("dimensao_sem_origem", dim.name, "dimensão sem tabela de origem"))
            continue
        if dim.source_table not in columns:
            issues.append(_issue("tabela_inexistente", dim.name, f"tabela {dim.source_table} não existe"))
            continue
        for col in [dim.natural_key, *dim.columns]:
            if col and col not in columns[dim.source_table]:
                issues.append(_issue("coluna_inexistente", dim.name, f"{dim.source_table}.{col} não existe"))

    for fact in plan.facts:
        table_cols = columns.get(fact.source_table)
        if table_cols is None:
            issues.append(_issue("tabela_inexistente", fact.name, f"tabela {fact.source_table} não existe"))
            continue
        for col in [*fact.measures, *fact.date_columns, *fact.degenerate_dimensions]:
            if col not in table_cols:
                issues.append(_issue("coluna_inexistente", fact.name, f"{fact.source_table}.{col} não existe"))
        for measure in fact.measures:
            if measure in table_cols and not table_cols[measure].is_numeric:
                issues.append(_issue("medida_nao_numerica", fact.name, f"{measure} não é numérica"))

        targets = Counter(ref.dimension for ref in fact.dimensions)
        for name, count in targets.items():
            if count > 1:
                issues.append(_issue("juncao_duplicada", fact.name, f"{name} ligada {count} vezes (mesmo alias no SQL)"))
        for ref in fact.dimensions:
            if ref.dimension not in dims and not is_date_dimension(ref.dimension, None):
                issues.append(_issue("dimensao_inexistente", fact.name, f"liga em {ref.dimension}, que não existe"))
            if ref.source_column not in table_cols:
                issues.append(_issue("coluna_inexistente", fact.name, f"{fact.source_table}.{ref.source_column} não existe"))

    return issues


def _issue(kind: str, model: str, detail: str) -> dict[str, str]:
    return {"tipo": kind, "modelo": model, "detalhe": detail}


def blocking_plan_errors(plan: ModelPlan, profile: DatasetProfile) -> list[dict[str, str]]:
    """Errors that make the generated project fail (a duplicated reference is fixed by the generator)."""
    return [issue for issue in plan_checks(plan, profile) if issue["tipo"] != "juncao_duplicada"]
