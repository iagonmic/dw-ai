"""Structural validation of a model plan and of the dbt project generated from it.

Two layers:

1. Plan checks (no data needed): duplicated joins, joins to dimensions that do not
   exist, columns that do not exist in the source table, measures that are not
   numeric, date roles without a link to the date dimension.
2. Execution checks (``dw_ai/execution.py``, shared with the app): the generated
   project is built in DuckDB, its declared tests are run and fan-out is checked.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from dw_ai.execution import date_link_checks, execute_bundle, render_sql  # noqa: F401 (re-exported)
from dw_ai.validation import _issue, is_date_dimension, plan_checks  # noqa: F401 (re-exported)

def summarize(plan_issues: list[dict[str, str]], execution: dict[str, Any]) -> dict[str, int]:
    """Count of structural errors used in the tables and by the v0.2.0 guard."""
    counts = Counter(issue["tipo"] for issue in plan_issues)
    return {
        # Counted on the generated SQL: also catches a date dimension joined twice
        # (AI adds dim_date as a dimension and the generator adds the date join).
        "juncao_duplicada": len(execution["alias_duplicado"]),
        "dimensao_inexistente": counts["dimensao_inexistente"],
        "coluna_inexistente": counts["coluna_inexistente"],
        "medida_nao_numerica": counts["medida_nao_numerica"],
        "data_sem_ligacao": counts["data_sem_ligacao"],
        "modelos_com_erro": len(execution["erros_execucao"]),
        "testes_falhos": execution["testes_total"] - execution["testes_ok"],
        "fatos_com_fanout": len(execution["fanout"]),
    }


def blocking_errors(summary: dict[str, int]) -> int:
    """Errors that break the artefact (used by the guard): not data-quality test failures."""
    return (
        summary["juncao_duplicada"]
        + summary["dimensao_inexistente"]
        + summary["coluna_inexistente"]
        + summary["modelos_com_erro"]
        + summary["fatos_com_fanout"]
    )
