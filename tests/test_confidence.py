from __future__ import annotations

from dw_ai.confidence import CONFIDENCE_WEIGHTS, calibrate_plan_confidence
from dw_ai.models import (
    ColumnProfile,
    DatasetProfile,
    DimensionModel,
    DimensionRef,
    FactModel,
    ModelPlan,
    RelationshipCandidate,
    TableProfile,
)


def test_confidence_is_evidence_based_and_varies_with_plan_quality() -> None:
    profile = DatasetProfile(
        tables=[
            TableProfile(
                name="orders",
                row_count=100,
                columns=[
                    ColumnProfile(name="customer_id", data_type="BIGINT", is_identifier=True),
                    ColumnProfile(name="amount", data_type="DOUBLE", is_numeric=True),
                    ColumnProfile(name="order_date", data_type="DATE", is_temporal=True),
                ],
            ),
            TableProfile(
                name="customers",
                row_count=20,
                columns=[
                    ColumnProfile(name="id", data_type="BIGINT", is_identifier=True, is_candidate_key=True),
                    ColumnProfile(name="name", data_type="VARCHAR"),
                ],
            ),
        ],
        relationships=[
            RelationshipCandidate(
                from_table="orders",
                from_column="customer_id",
                to_table="customers",
                to_column="id",
                confidence=0.95,
                reason="Name and value overlap",
            )
        ],
    )
    strong = ModelPlan(
        facts=[
            FactModel(
                name="fct_order",
                source_table="orders",
                grain="One row per order.",
                measures=["amount"],
                date_columns=["order_date"],
                dimensions=[DimensionRef(dimension="dim_customer", source_column="customer_id", dimension_key="id")],
            )
        ],
        dimensions=[
            DimensionModel(
                name="dim_customer",
                source_table="customers",
                natural_key="id",
                surrogate_key="customer_key",
                columns=["name"],
            )
        ],
    )
    weak = ModelPlan(
        facts=[FactModel(name="fct_unknown", source_table="missing", grain="row")],
        unresolved_questions=["What is the business grain?", "Which source contains measures?"],
    )

    calibrate_plan_confidence(profile, strong)
    calibrate_plan_confidence(profile, weak)

    assert strong.confidence > weak.confidence
    assert strong.confidence not in {0.72, 0.8}
    assert set(strong.confidence_breakdown) == set(CONFIDENCE_WEIGHTS)
    assert strong.confidence == round(
        sum(strong.confidence_breakdown[name] * weight for name, weight in CONFIDENCE_WEIGHTS.items()),
        3,
    )
