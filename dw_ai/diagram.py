"""Mermaid diagram renderers for generated dimensional models."""

from __future__ import annotations

from dw_ai.models import DatasetProfile, ModelPlan


def build_mermaid_diagram(plan: ModelPlan, profile: DatasetProfile | None = None) -> str:
    """Render a Mermaid ER diagram with the same keys and columns as the generated dbt models.

    v0.2.0: the diagram mirrors the SQL. Facts carry the surrogate keys of their
    dimensions (``product_key``), one ``<role>_key`` per date role and the degenerate
    dimensions; dimensions expose their business key as ``natural_key``; and each
    relationship is labelled with the fact column that implements it.
    """
    # Imported here: dbt_generator imports this module.
    from dw_ai.dbt_generator import _castable_date_columns, _fact_dimension_joins, _is_date_dimension

    lines = ["erDiagram"]
    for dimension in plan.dimensions:
        if _is_date_dimension(dimension):
            continue
        lines.append(f"    {dimension.name} {{")
        lines.append(f"        string {dimension.surrogate_key} PK")
        if dimension.natural_key:
            lines.append(f'        string natural_key UK "{dimension.natural_key}"')
        for column in dimension.columns:
            if column not in {dimension.surrogate_key, dimension.natural_key}:
                lines.append(f"        string {column}")
        lines.append("    }")

    fact_roles = {
        fact.name: (_castable_date_columns(fact, profile) if profile else list(dict.fromkeys(fact.date_columns)))
        for fact in plan.facts
    }
    if plan.date_dimension and any(fact_roles.values()):
        lines.extend(
            [
                "    dim_date {",
                "        int date_key PK",
                "        date date_day UK",
                "        int year",
                "        int quarter",
                "        int month",
                "        string month_name",
                "        int day_of_month",
                "        int day_of_week",
                "    }",
            ]
        )

    for fact in plan.facts:
        joins = _fact_dimension_joins(fact, plan)
        roles = fact_roles[fact.name] if plan.date_dimension else []
        lines.append(f"    {fact.name} {{")
        lines.append("        string fact_row_key PK")
        for join in joins:
            lines.append(f'        string {join.output_key} FK "{join.source_column}"')
        for role in roles:
            lines.append(f"        int {role}_key FK")
        for role in roles:
            lines.append(f"        date {role}")
        for measure in fact.measures:
            lines.append(f"        number {measure}")
        for degenerate in fact.degenerate_dimensions:
            lines.append(f'        string {degenerate} "degenerate"')
        lines.append("    }")
        for join in joins:
            lines.append(f'    {join.dimension.name} ||--o{{ {fact.name} : "{join.output_key}"')
        for role in roles:
            lines.append(f'    dim_date ||--o{{ {fact.name} : "{role}_key"')
    return "\n".join(lines) + "\n"


def build_compact_mermaid_diagram(plan: ModelPlan) -> str:
    """Render a readable star-schema overview without listing every column."""
    lines = [
        "flowchart LR",
        "    classDef fact fill:#fff3cd,stroke:#b7791f,stroke-width:2px,color:#1f2937",
        "    classDef dimension fill:#e0f2fe,stroke:#0369a1,stroke-width:1px,color:#0f172a",
        "    classDef date fill:#dcfce7,stroke:#15803d,stroke-width:1px,color:#052e16",
    ]
    dimension_lookup = {dimension.name: dimension for dimension in plan.dimensions}
    used_dimensions: set[str] = set()

    for fact in plan.facts:
        measure_label = ", ".join(fact.measures[:4]) if fact.measures else "no measures detected"
        date_label = ", ".join(fact.date_columns[:3]) if fact.date_columns else "no dates"
        lines.append(f'    {fact.name}["{fact.name}<br/>grain: {fact.grain}<br/>measures: {measure_label}<br/>dates: {date_label}"]:::fact')
        for dimension_name in sorted({dimension.dimension for dimension in fact.dimensions}):
            dimension = dimension_lookup.get(dimension_name)
            if dimension:
                key_label = dimension.natural_key or dimension.surrogate_key
                lines.append(f'    {dimension.name}["{dimension.name}<br/>key: {key_label}"]:::dimension')
                lines.append(f"    {dimension.name} --> {fact.name}")
                used_dimensions.add(dimension.name)
        if plan.date_dimension and fact.date_columns:
            lines.append('    dim_date["dim_date<br/>calendar attributes"]:::date')
            lines.append(f"    dim_date --> {fact.name}")
            used_dimensions.add("dim_date")

    for dimension in plan.dimensions:
        if dimension.name not in used_dimensions and dimension.name != "dim_date":
            key_label = dimension.natural_key or dimension.surrogate_key
            lines.append(f'    {dimension.name}["{dimension.name}<br/>key: {key_label}"]:::dimension')
    return "\n".join(lines) + "\n"
