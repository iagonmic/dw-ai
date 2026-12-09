from __future__ import annotations

import copy
import json
from pathlib import Path

from dw_ai.dbt_generator import generate_dbt_project
from dw_ai.ingestion import ingest_files
from dw_ai.modelling import deterministic_model_plan, measure_additivity
from dw_ai.models import DimensionModel, DimensionRef
from dw_ai.profiling import profile_duckdb
from dw_ai.validation import blocking_plan_errors
from evaluation import scoring, structural

REFERENCE = Path("evaluation/reference")


def _retail():
    conn, registry = ingest_files(sorted(Path("test_data/easy_retail").glob("*.csv")))
    profile = profile_duckdb(conn, registry)
    return conn, registry, profile, deterministic_model_plan(profile)


def test_prf_counts_true_and_false_positives() -> None:
    result = scoring.prf({("a",), ("b",), ("x",)}, {("a",), ("b",), ("c",), ("d",)})
    assert (result["vp"], result["fp"], result["fn"]) == (2, 1, 2)
    assert round(result["precisao"], 2) == 0.67
    assert result["revocacao"] == 0.5


def test_matching_ignores_generated_names() -> None:
    _, _, _, plan = _retail()
    reference = scoring.load_reference(REFERENCE / "varejo.yaml")
    renamed = copy.deepcopy(plan)
    for fact in renamed.facts:
        fact.name = fact.name.replace("fct_", "fact_")
    assert scoring.score_plan(renamed, reference)["fatos"]["f1"] == scoring.score_plan(plan, reference)["fatos"]["f1"] == 1.0


def test_derived_dimension_matches_reference_and_generated_sql_runs() -> None:
    conn, registry, profile, plan = _retail()
    reference = scoring.load_reference(REFERENCE / "varejo.yaml")
    before = scoring.score_plan(plan, reference)

    ai_like = copy.deepcopy(plan)
    ai_like.dimensions.append(
        DimensionModel(name="dim_promotion", source_table="orders", natural_key="coupon_code", surrogate_key="promotion_key", columns=["coupon_code"])
    )
    orders = next(fact for fact in ai_like.facts if fact.source_table == "orders")
    orders.dimensions.append(DimensionRef(dimension="dim_promotion", source_column="coupon_code", dimension_key="coupon_code"))
    # the two mistakes the v1 AI made: dim_date as a regular dimension and a repeated reference
    orders.dimensions.append(DimensionRef(dimension="dim_date", source_column="order_date", dimension_key="date_day"))
    orders.dimensions.append(copy.deepcopy(orders.dimensions[0]))

    after = scoring.score_plan(ai_like, reference)
    assert after["dimensoes"]["vp"] == before["dimensoes"]["vp"] + 1
    assert after["ligacoes"]["vp"] == before["ligacoes"]["vp"] + 1
    assert scoring.classify_ai_changes(plan, ai_like, reference)["dimensoes"]["melhora"] == 1

    execution = structural.execute_bundle(generate_dbt_project(ai_like, profile, registry), conn)
    assert execution["erros_execucao"] == {}
    assert execution["alias_duplicado"] == []
    assert execution["fanout"] == []
    assert execution["testes_ok"] == execution["testes_total"]


def test_guard_rejects_plan_with_missing_column() -> None:
    _, _, profile, plan = _retail()
    broken = copy.deepcopy(plan)
    broken.facts[0].measures.append("does_not_exist")
    assert blocking_plan_errors(plan, profile) == []
    assert any(issue["tipo"] == "coluna_inexistente" for issue in blocking_plan_errors(broken, profile))


def test_every_date_role_joins_the_date_dimension() -> None:
    conn, registry, profile, plan = _retail()
    bundle = generate_dbt_project(plan, profile, registry)
    assert structural.date_link_checks(plan, bundle) == []
    items_sql = bundle.files["models/marts/fct_order_item.sql"]
    assert "dim_date__ship_date" in items_sql and "dim_date__delivery_date" in items_sql


def test_additivity_heuristic() -> None:
    assert measure_additivity("unit_price") == "non_additive"
    assert measure_additivity("attendance_percentage") == "non_additive"
    assert measure_additivity("line_total") == "additive"
    assert measure_additivity("stock_balance") == "semi_additive"


def test_base_prompt_drops_only_the_kimball_rules(monkeypatch) -> None:
    from dw_ai import ai_agent

    sent: list[dict] = []

    class FakeCompletions:
        def create(self, **kwargs):
            sent.append(kwargs)
            raise RuntimeError("no network in tests")

    class FakeClient:
        chat = type("Chat", (), {"completions": FakeCompletions()})()

    monkeypatch.setattr(ai_agent, "_build_client", lambda config, key: FakeClient())
    _, _, profile, plan = _retail()
    for guidance in (True, False):
        config = ai_agent.AIProviderConfig(provider="nous", api_key="x", kimball_guidance=guidance, temperature=None)
        ai_agent.generate_model_plan(profile, copy.deepcopy(plan), provider_config=config)
    with_rules, base = (call["messages"][0]["content"] for call in sent)
    assert with_rules == base + " " + ai_agent.MODELLING_GUIDANCE
    assert all("temperature" not in call for call in sent)


def test_both_prompts_carry_the_output_format() -> None:
    from dw_ai import ai_agent

    _, _, profile, plan = _retail()
    for guidance in (True, False):
        user = json.loads(ai_agent.build_messages(profile, plan, guidance)[1]["content"])
        assert user["output_format"] == ai_agent.OUTPUT_FORMAT
        link = user["output_format"]["facts"][0]["dimensions"][0]
        assert set(link) == {"dimension", "source_column"}
