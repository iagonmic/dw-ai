"""Smoke test of the Streamlit interface (v0.2.0): every step runs without errors."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def _app() -> AppTest:
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.run()
    return at


def _click(at: AppTest, prefix: str) -> None:
    next(b for b in at.button if b.label.startswith(prefix)).click().run()


@pytest.mark.parametrize("scenario", ["varejo", "universidade", "saude"])
def test_saved_answer_runs_end_to_end(scenario):
    at = _app()
    next(s for s in at.selectbox if s.label == "Cenário de demonstração").set_value(scenario).run()
    _click(at, "Gerar modelo dimensional")
    _click(at, "Executar o projeto dbt")
    assert not at.exception
    assert any(a.value.startswith("Plano da IA") or a.value.startswith("A trava") for a in [*at.success, *at.warning])
    models = next(m for m in at.metric if m.label == "Modelos criados").value
    built, total = models.split("/")
    assert built == total
    # The prompt the AI received is shown, with the rule-based plan inside the user message.
    assert any(t.label.startswith("Prompt enviado à IA") for t in at.tabs)
    assert any('"fallback_plan"' in c.value for c in at.code)
    # The prompt choice shows what the evaluation found (guided won 10 of 15 combinations).
    assert any("10 de 15" in c.value for c in at.sidebar.caption)


def test_metrics_compare_with_the_answer_key():
    # Default: GPT-6 Luna, guided prompt, run 1 on retail. The evaluation scored it 0.78 (rules 0.78).
    at = _app()
    _click(at, "Gerar modelo dimensional")
    assert not at.exception
    assert any("verde melhorou" in c.value and "regras 0,78, este plano 0,78" in c.value for c in at.caption)
    dims = next(m for m in at.metric if m.label == "Dimensões")
    assert dims.delta == "-0,04 F1"  # rules 0.67, this answer 0.63 in resumo.csv
    assert "gabarito" in dims.help
    # Item-by-item comparison with the answer key, right below the cards.
    table = next(d for d in at.dataframe if "Gabarito" in d.value.columns).value
    assert {"Regras", "Este plano"} <= set(table.columns)
    assert ((table["Elemento"] == "Fatos") & (table["Item"] == "order_items")).any()
    assert (table["Este plano"] == "sobrou").any() and (table["Regras"] == "faltou").any()


def test_answer_key_can_be_drawn_like_a_plan():
    at = _app()
    _click(at, "Gerar modelo dimensional")
    next(r for r in at.radio if "Gabarito do cenário" in r.options).set_value("Gabarito do cenário").run()
    assert not at.exception
    assert any("evaluation/reference/varejo.yaml" in c.value for c in at.caption)
    assert any("fct_venda_item" in m.value for m in at.markdown)
    assert not any(t.label == "Diagrama entidade-relacionamento" for t in at.toggle)  # no SQL keys for the key


def test_base_prompt_uses_the_base_answers():
    at = _app()
    next(r for r in at.radio if r.label == "Prompt").set_value("Base").run()
    _click(at, "Gerar modelo dimensional")
    assert not at.exception
    assert any(t.label == "Prompt enviado à IA (prompt base)" for t in at.tabs)
    assert not any("Kimball rules to apply" in c.value for c in at.code)


def test_rules_only_mode_in_english():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=300)
    at.session_state["lang_choice"] = "English"  # language switches rebuild the labelled widgets
    at.run()
    next(r for r in at.radio if r.label == "AI refinement").set_value("Off (rules only)").run()
    _click(at, "Generate dimensional model")
    assert not at.exception
    assert any("Rule-based plan" in a.value for a in at.info)
    assert not any(t.label.startswith("Prompt sent") for t in at.tabs)  # AI off: no prompt
