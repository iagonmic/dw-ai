"""Shared data contracts for the DW-AI pipeline.

Each processing stage passes Pydantic models to the next stage instead of loose
dictionaries. That keeps the Streamlit app, deterministic rules, optional AI
layer, and dbt generator aligned on the same schema.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class SourceTable(BaseModel):
    """One physical source table as it appears after ingestion into DuckDB."""

    name: str
    relation: str
    original_name: str
    source_type: str
    path: str | None = None


class SourceRegistry(BaseModel):
    """Collection of raw source tables exposed to generated dbt `source()` calls."""

    name: str = "raw"
    tables: list[SourceTable] = Field(default_factory=list)


class ColumnProfile(BaseModel):
    """Column-level statistics and semantic hints used by relationship detection."""

    name: str
    data_type: str
    null_count: int = 0
    null_rate: float = 0.0
    distinct_count: int = 0
    unique_ratio: float = 0.0
    sample_values: list[Any] = Field(default_factory=list)
    is_numeric: bool = False
    is_temporal: bool = False
    is_identifier: bool = False
    is_candidate_key: bool = False


class TableProfile(BaseModel):
    """Table-level profile containing row counts, column profiles, and sample rows."""

    name: str
    row_count: int
    columns: list[ColumnProfile] = Field(default_factory=list)
    sample_rows: list[dict[str, Any]] = Field(default_factory=list)


class RelationshipCandidate(BaseModel):
    """Potential foreign-key relationship inferred from names and value overlap."""

    from_table: str
    from_column: str
    to_table: str
    to_column: str
    confidence: float
    reason: str


class DatasetProfile(BaseModel):
    """Complete profiled dataset passed into deterministic and AI modelling."""

    tables: list[TableProfile] = Field(default_factory=list)
    relationships: list[RelationshipCandidate] = Field(default_factory=list)

    def table(self, name: str) -> TableProfile:
        for table in self.tables:
            if table.name == name:
                return table
        raise KeyError(name)


class DimensionRef(BaseModel):
    """Join path from a fact column to a generated dimension key."""

    dimension: str
    source_column: str
    # Informative only: the generator joins on the dimension's natural key. Optional
    # since v0.2.0 (4 of 30 AI answers were rejected because it came null or missing).
    dimension_key: str | None = None


class DimensionModel(BaseModel):
    """Kimball dimension proposal produced by deterministic rules or AI."""

    name: str
    source_table: str | None = None
    natural_key: str | None = None
    surrogate_key: str
    columns: list[str] = Field(default_factory=list)
    description: str = ""


class FactModel(BaseModel):
    """Kimball fact proposal, including grain, measures, dates, and dimensions."""

    name: str
    source_table: str
    grain: str
    measures: list[str] = Field(default_factory=list)
    measure_additivity: dict[str, Literal["additive", "semi_additive", "non_additive"]] = Field(default_factory=dict)
    degenerate_dimensions: list[str] = Field(default_factory=list)
    dimensions: list[DimensionRef] = Field(default_factory=list)
    date_columns: list[str] = Field(default_factory=list)
    description: str = ""


class ModelPlan(BaseModel):
    """Full dimensional model plan consumed by the dbt and diagram generators."""

    facts: list[FactModel] = Field(default_factory=list)
    dimensions: list[DimensionModel] = Field(default_factory=list)
    date_dimension: bool = False
    assumptions: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    confidence_breakdown: dict[str, float] = Field(default_factory=dict)
    rationale: str = ""
    generation_method: Literal["deterministic", "ai"] = "deterministic"
    ai_provider: str | None = None
    ai_model: str | None = None
    ai_response_id: str | None = None
    ai_prompt_tokens: int | None = None
    ai_completion_tokens: int | None = None
    ai_error: str | None = None


class ArtifactBundle(BaseModel):
    """Generated text files plus the detailed Mermaid diagram selected for preview."""

    files: dict[str, str]
    diagram: str
