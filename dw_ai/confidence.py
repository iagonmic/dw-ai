"""Evidence-based confidence scoring shared by deterministic and AI plans."""

from __future__ import annotations

from statistics import mean

from dw_ai.models import DatasetProfile, FactModel, ModelPlan, TableProfile


CONFIDENCE_WEIGHTS = {
    "relationship_evidence": 0.20,
    "source_coverage": 0.20,
    "fact_definition_quality": 0.25,
    "reference_consistency": 0.25,
    "ambiguity_control": 0.10,
}


def calibrate_plan_confidence(profile: DatasetProfile, plan: ModelPlan) -> ModelPlan:
    """Calculate and attach a reproducible 0..1 confidence score and its components."""
    if not profile.tables or not plan.facts:
        plan.confidence = 0.0
        plan.confidence_breakdown = {name: 0.0 for name in CONFIDENCE_WEIGHTS}
        return plan

    components = {
        "relationship_evidence": _relationship_evidence(profile),
        "source_coverage": _source_coverage(profile, plan),
        "fact_definition_quality": _fact_definition_quality(profile, plan),
        "reference_consistency": _reference_consistency(profile, plan),
        "ambiguity_control": _ambiguity_control(profile, plan),
    }
    plan.confidence_breakdown = {name: round(value, 3) for name, value in components.items()}
    plan.confidence = round(
        sum(plan.confidence_breakdown[name] * weight for name, weight in CONFIDENCE_WEIGHTS.items()),
        3,
    )
    return plan


def _relationship_evidence(profile: DatasetProfile) -> float:
    if profile.relationships:
        table_map = {table.name: table for table in profile.tables}
        evidence_scores = []
        for relationship in profile.relationships:
            source_rows = table_map[relationship.from_table].row_count
            sample_support = source_rows / (source_rows + 20)
            conservative_prior = 0.35
            evidence_scores.append(
                conservative_prior + ((relationship.confidence - conservative_prior) * sample_support)
            )
        return mean(evidence_scores)
    return 0.50 if len(profile.tables) == 1 else 0.25


def _source_coverage(profile: DatasetProfile, plan: ModelPlan) -> float:
    source_names = {fact.source_table for fact in plan.facts}
    source_names.update(dimension.source_table for dimension in plan.dimensions if dimension.source_table)
    profiled_names = {table.name for table in profile.tables}
    return len(source_names & profiled_names) / len(profiled_names)


def _fact_definition_quality(profile: DatasetProfile, plan: ModelPlan) -> float:
    table_map = {table.name: table for table in profile.tables}
    return mean(_one_fact_quality(fact, table_map.get(fact.source_table), profile) for fact in plan.facts)


def _one_fact_quality(fact: FactModel, source: TableProfile | None, profile: DatasetProfile) -> float:
    if source is None:
        return 0.0
    source_measures = [column for column in source.columns if column.is_numeric and not column.is_identifier]
    source_dates = [column for column in source.columns if column.is_temporal]
    expected_relationships = [rel for rel in profile.relationships if rel.from_table == source.name]
    scores = [
        1.0,
        1.0 if len(fact.grain.strip()) >= 12 else 0.25,
        1.0 if fact.measures else (0.60 if not source_measures else 0.25),
        1.0 if fact.date_columns else (0.80 if not source_dates else 0.25),
        min(1.0, len(fact.dimensions) / len(expected_relationships)) if expected_relationships else 0.75,
    ]
    return mean(scores)


def _reference_consistency(profile: DatasetProfile, plan: ModelPlan) -> float:
    table_map = {table.name: table for table in profile.tables}
    dimension_map = {dimension.name: dimension for dimension in plan.dimensions}
    checks: list[bool] = []

    for fact in plan.facts:
        source = table_map.get(fact.source_table)
        checks.append(source is not None)
        source_columns = {column.name for column in source.columns} if source else set()
        checks.extend(column in source_columns for column in fact.measures + fact.date_columns)
        for reference in fact.dimensions:
            checks.append(reference.dimension in dimension_map)
            checks.append(reference.source_column in source_columns)

    for dimension in plan.dimensions:
        if dimension.source_table is None:
            continue
        source = table_map.get(dimension.source_table)
        checks.append(source is not None)
        source_columns = {column.name for column in source.columns} if source else set()
        if dimension.natural_key:
            checks.append(dimension.natural_key in source_columns)
        checks.extend(column in source_columns for column in dimension.columns)

    return sum(checks) / len(checks) if checks else 0.50


def _ambiguity_control(profile: DatasetProfile, plan: ModelPlan) -> float:
    extra_assumptions = max(0, len(plan.assumptions) - 2)
    multiple_fact_penalty = 0.025 * max(0, len(plan.facts) - 1)
    relationship_density_penalty = 0.01 * max(0, len(profile.relationships) - len(profile.tables))
    penalty = (
        (0.12 * len(plan.unresolved_questions))
        + (0.03 * extra_assumptions)
        + multiple_fact_penalty
        + relationship_density_penalty
    )
    return max(0.20, 1.0 - penalty)
