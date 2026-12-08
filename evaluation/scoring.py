"""Compare a DW-AI model plan with a reference (gold) dimensional model.

Matching rule: elements are compared by source table and source column, never by
the generated name (``fct_orders`` and ``fact_order`` are the same fact when both
come from ``orders``). See ``evaluation/METODO.md`` for the full method.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from dw_ai.models import DatasetProfile, ModelPlan
from dw_ai.validation import is_date_dimension

CATEGORIES = ("fatos", "dimensoes", "medidas", "ligacoes", "datas", "degeneradas")
DERIVED_MATCH_THRESHOLD = 0.5


# --------------------------------------------------------------------------- reference


@dataclass
class RefDimension:
    id: str
    source_table: str
    derived: bool
    key_columns: set[str]


@dataclass
class Reference:
    scenario: str
    source_folder: str
    facts: list[dict[str, Any]]
    dimensions: list[RefDimension]
    date_dimension: bool
    relationships: set[tuple[str, str]]
    raw: dict[str, Any] = field(repr=False, default_factory=dict)

    @property
    def fact_tables(self) -> dict[str, dict[str, Any]]:
        return {fact["source_table"]: fact for fact in self.facts}


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    return list(value) if isinstance(value, list) else [value]


def _qualify(column: str, table: str) -> str:
    """Return ``table.column``; columns written without a table belong to ``table``."""
    return column if "." in column else f"{table}.{column}"


def load_reference(path: Path) -> Reference:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    dimensions = []
    for dim in raw["dimensions"]:
        derived = bool(dim.get("derived"))
        if derived:
            keys = set(_as_list(dim.get("columns")) or _as_list(dim.get("natural_key")))
        else:
            keys = set(_as_list(dim.get("natural_key")))
        dimensions.append(RefDimension(dim["id"], dim["source_table"], derived, keys))
    relationships = {(rel["from"], rel["to"]) for rel in raw.get("relationships", [])}
    return Reference(
        scenario=raw["scenario"],
        source_folder=raw["source_folder"],
        facts=raw["facts"],
        dimensions=dimensions,
        date_dimension=bool(raw.get("date_dimension", {}).get("required")),
        relationships=relationships,
        raw=raw,
    )


# --------------------------------------------------------------------------- matching


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def match_dimensions(plan: ModelPlan, reference: Reference) -> dict[str, str]:
    """Map plan dimension name -> reference dimension id (one-to-one).

    * dimension from its own table: same source table;
    * derived dimension (junk, promotion, academic term, medication): same source
      table and Jaccard >= 0.5 between the plan columns and the reference columns.
    """
    candidates: list[tuple[float, str, str]] = []
    for dim in plan.dimensions:
        if is_date_dimension(dim.name, dim.source_table) or not dim.source_table:
            continue
        plan_cols = set(dim.columns) | ({dim.natural_key} if dim.natural_key else set())
        for ref in reference.dimensions:
            if ref.source_table != dim.source_table:
                continue
            if ref.derived:
                score = _jaccard(plan_cols, ref.key_columns)
                if score >= DERIVED_MATCH_THRESHOLD:
                    candidates.append((score, dim.name, ref.id))
            else:
                score = 1.0 + (0.5 if dim.natural_key in ref.key_columns else 0.0)
                candidates.append((score, dim.name, ref.id))
    mapping: dict[str, str] = {}
    used_refs: set[str] = set()
    for score, plan_name, ref_id in sorted(candidates, key=lambda item: -item[0]):
        if plan_name in mapping or ref_id in used_refs:
            continue
        mapping[plan_name] = ref_id
        used_refs.add(ref_id)
    return mapping


# --------------------------------------------------------------------------- item sets


def reference_items(reference: Reference) -> dict[str, set[tuple]]:
    items: dict[str, set[tuple]] = {cat: set() for cat in CATEGORIES}
    for dim in reference.dimensions:
        items["dimensoes"].add((dim.id,))
    for fact in reference.facts:
        table = fact["source_table"]
        items["fatos"].add((table,))
        for measure in fact.get("measures", []):
            items["medidas"].add((table, _qualify(measure["column"], table)))
        for link in fact.get("dimensions", []):
            items["ligacoes"].add((table, link["dimension"]))
        for date in fact.get("dates", []):
            items["datas"].add((table, _qualify(date["column"], table)))
        for degenerate in _as_list(fact.get("degenerate_dimensions")):
            items["degeneradas"].add((table, _qualify(degenerate, table)))
    return items


def _reference_link_columns(reference: Reference) -> dict[tuple[str, str], set[str]]:
    columns: dict[tuple[str, str], set[str]] = {}
    for fact in reference.facts:
        table = fact["source_table"]
        for link in fact.get("dimensions", []):
            columns[(table, link["dimension"])] = {_qualify(col, table) for col in _as_list(link["via"])}
    return columns


def plan_items(plan: ModelPlan, reference: Reference) -> dict[str, set[tuple]]:
    """Translate a plan into the same keys used by the reference."""
    dim_map = match_dimensions(plan, reference)
    ref_fact_tables = reference.fact_tables
    link_columns = _reference_link_columns(reference)
    plan_dims = {dim.name: dim for dim in plan.dimensions}
    items: dict[str, set[tuple]] = {cat: set() for cat in CATEGORIES}

    for dim in plan.dimensions:
        if is_date_dimension(dim.name, dim.source_table):
            continue
        items["dimensoes"].add((dim_map.get(dim.name, f"extra:{dim.name}"),))

    seen_fact_tables: set[str] = set()
    for fact in plan.facts:
        table = fact.source_table
        # A second fact on the same table is an extra fact (false positive).
        fact_key = table if table not in seen_fact_tables else f"extra:{fact.name}"
        seen_fact_tables.add(table)
        items["fatos"].add((fact_key,))
        for measure in fact.measures:
            items["medidas"].add((fact_key, _qualify(measure, table)))
        for date in fact.date_columns:
            items["datas"].add((fact_key, _qualify(date, table)))
        for degenerate in fact.degenerate_dimensions:
            items["degeneradas"].add((fact_key, _qualify(degenerate, table)))
        for ref in fact.dimensions:
            target = plan_dims.get(ref.dimension)
            if is_date_dimension(ref.dimension, target.source_table if target else None):
                # Date links are scored as date roles, not as dimension links.
                items["datas"].add((fact_key, _qualify(ref.source_column, table)))
                continue
            ref_dim = dim_map.get(ref.dimension)
            via = _qualify(ref.source_column, table)
            if ref_dim and via in link_columns.get((table, ref_dim), set()) and table in ref_fact_tables:
                items["ligacoes"].add((fact_key, ref_dim))
            else:
                items["ligacoes"].add((fact_key, f"extra:{ref.dimension}:{via}"))
    return items


# --------------------------------------------------------------------------- metrics


def prf(predicted: set[tuple], expected: set[tuple]) -> dict[str, float | int]:
    tp = len(predicted & expected)
    fp = len(predicted - expected)
    fn = len(expected - predicted)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"vp": tp, "fp": fp, "fn": fn, "precisao": precision, "revocacao": recall, "f1": f1}


def score_plan(plan: ModelPlan, reference: Reference) -> dict[str, Any]:
    """Return precision, recall and F1 per category plus the correction count."""
    expected = reference_items(reference)
    predicted = plan_items(plan, reference)
    result: dict[str, Any] = {}
    corrections = 0
    for category in CATEGORIES:
        metrics = prf(predicted[category], expected[category])
        result[category] = metrics
        corrections += metrics["fp"] + metrics["fn"]

    date_ok = plan.date_dimension == reference.date_dimension
    corrections += 0 if date_ok else 1
    result["dimensao_data_correta"] = date_ok

    # Grain: DW-AI always generates facts at one row per source row (no GROUP BY),
    # and every reference fact is at the source-row (transaction) grain. A fact
    # therefore has the right grain exactly when it comes from a reference fact table.
    n_facts = len(plan.facts)
    result["grao_correto"] = result["fatos"]["vp"] / n_facts if n_facts else 0.0

    result["aditividade"] = _additivity_accuracy(plan, reference)
    result["correcoes"] = corrections
    main = ("fatos", "dimensoes", "medidas", "ligacoes")
    result["f1_medio"] = sum(result[c]["f1"] for c in main) / len(main)
    return result


def _additivity_accuracy(plan: ModelPlan, reference: Reference) -> float | None:
    """Share of correctly matched measures whose additivity label is right (v0.2.0+)."""
    expected = {
        (fact["source_table"], m["column"]): m["additivity"]
        for fact in reference.facts
        for m in fact.get("measures", [])
    }
    checked = correct = 0
    for fact in plan.facts:
        labels = getattr(fact, "measure_additivity", None) or {}
        for measure in fact.measures:
            key = (fact.source_table, measure)
            if key not in expected or measure not in labels:
                continue
            checked += 1
            correct += _normalize_additivity(labels[measure]) == expected[key]
    return correct / checked if checked else None


def _normalize_additivity(label: str) -> str:
    label = str(label).strip().lower().replace("-", "_").replace(" ", "_")
    if label in {"additive", "aditiva"}:
        return "aditiva"
    if label in {"semi_additive", "semiaditiva", "semi_aditiva"}:
        return "semi_aditiva"
    return "nao_aditiva"


def score_relationships(profile: DatasetProfile, reference: Reference) -> dict[str, float | int]:
    """Relationships found by profiling (identical for deterministic and AI runs)."""
    predicted = {
        (f"{rel.from_table}.{rel.from_column}", f"{rel.to_table}.{rel.to_column}") for rel in profile.relationships
    }
    return prf(predicted, reference.relationships)


def classify_ai_changes(
    deterministic: ModelPlan, ai: ModelPlan, reference: Reference
) -> dict[str, dict[str, int]]:
    """Classify each item the AI added or removed against the deterministic plan.

    melhora: the change moves the plan towards the reference;
    piora: the change moves it away; neutra: kept items (same in both plans).
    """
    expected = reference_items(reference)
    det = plan_items(deterministic, reference)
    new = plan_items(ai, reference)
    out: dict[str, dict[str, int]] = {}
    for category in CATEGORIES:
        added = new[category] - det[category]
        removed = det[category] - new[category]
        out[category] = {
            "melhora": len(added & expected[category]) + len(removed - expected[category]),
            "piora": len(added - expected[category]) + len(removed & expected[category]),
            "neutra": len(new[category] & det[category]),
        }
    return out


def item_diff(plan: ModelPlan, reference: Reference) -> dict[str, dict[str, list]]:
    """Readable list of what the modeller would have to add or remove."""
    expected = reference_items(reference)
    predicted = plan_items(plan, reference)
    return {
        category: {
            "faltou": sorted(map(list, expected[category] - predicted[category])),
            "sobrou": sorted(map(list, predicted[category] - expected[category])),
        }
        for category in CATEGORIES
    }
