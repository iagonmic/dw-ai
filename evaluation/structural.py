"""Structural validation of a model plan and of the dbt project generated from it.

Two layers:

1. Plan checks (no data needed): duplicated joins, joins to dimensions that do not
   exist, columns that do not exist in the source table, measures that are not
   numeric, date roles without a link to the date dimension.
2. Execution checks: the generated dbt SQL is rendered (``ref()``/``source()``
   replaced by table names) and executed in DuckDB in dependency order; then the
   dbt tests declared in ``schema.yml`` (not_null, unique, relationships) are run
   as SQL, and each fact's row count is compared with its source table to catch
   join fan-out (a join that duplicates fact rows).
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

import duckdb
import yaml

from dw_ai.models import ArtifactBundle, DatasetProfile, ModelPlan
from dw_ai.validation import _issue, is_date_dimension, plan_checks  # noqa: F401 (re-exported)

REF_PATTERN = re.compile(r"\{\{\s*ref\('([^']+)'\)\s*\}\}")
SOURCE_PATTERN = re.compile(r"\{\{\s*source\('[^']+',\s*'([^']+)'\)\s*\}\}")
JOIN_ALIAS_PATTERN = re.compile(r"left join \S+ as (\w+)", re.IGNORECASE)


def date_link_checks(plan: ModelPlan, bundle: ArtifactBundle) -> list[dict[str, str]]:
    """Date roles that the generated SQL does not join to the date dimension.

    Read from the SQL itself, so it works for any generator version: v0.1.0 joins
    only the first date column of each fact, v0.2.0 joins every date role.
    """
    if not plan.date_dimension:
        return []
    issues = []
    for fact in plan.facts:
        sql = bundle.files.get(f"models/marts/{fact.name}.sql", "")
        for column in fact.date_columns:
            pattern = rf'cast\(source\."?{re.escape(column)}"? as date\) = \w+\.date_day'
            if not re.search(pattern, sql):
                issues.append(_issue("data_sem_ligacao", fact.name, f"{column} não liga na dimensão de data"))
    return issues


# --------------------------------------------------------------------------- execution


def render_sql(sql: str) -> str:
    sql = SOURCE_PATTERN.sub(lambda m: f'"{m.group(1)}"', sql)
    return REF_PATTERN.sub(lambda m: f'"{m.group(1)}"', sql)


def execute_bundle(bundle: ArtifactBundle, conn: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """Build every generated model in an isolated copy of the raw data and run the tests.

    A fresh in-memory database per bundle (instead of one transaction) keeps one
    failing model from aborting the others: each model succeeds or fails on its own.
    """
    db = duckdb.connect(database=":memory:")
    try:
        for (table,) in conn.execute("select table_name from information_schema.tables where table_type = 'BASE TABLE'").fetchall():
            frame = conn.execute(f'select * from "{table}"').arrow()
            db.register("_raw", frame)
            db.execute(f'CREATE TABLE "{table}" AS SELECT * FROM _raw')
            db.unregister("_raw")
        return _execute(bundle, db)
    finally:
        db.close()


def _execute(bundle: ArtifactBundle, db: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    files = bundle.files
    models = {
        path.rsplit("/", 1)[-1].removesuffix(".sql"): sql
        for path, sql in files.items()
        if path.endswith(".sql")
    }
    staging = sorted(name for name in models if name.startswith("stg_"))
    marts = [name for name in models if not name.startswith("stg_")]
    order = staging + _toposort(marts, models)

    built: dict[str, str] = {}
    errors: dict[str, str] = {}
    for name in order:
        sql = models[name]
        if not sql.strip():
            errors[name] = "SQL vazio"
            continue
        kind = "VIEW" if name.startswith("stg_") else "TABLE"
        try:
            db.execute(f'CREATE {kind} "{name}" AS {render_sql(sql)}')
            built[name] = kind
        except Exception as exc:  # noqa: BLE001 - every failure is a finding
            errors[name] = str(exc).splitlines()[0][:300]

    tests = _run_schema_tests(files.get("models/marts/schema.yml", ""), db, built)
    fanout = _fanout(models, db, built)
    alias_dups = []
    for name, sql in models.items():
        aliases = Counter(alias.lower() for alias in JOIN_ALIAS_PATTERN.findall(sql))
        alias_dups += [f"{name}: {alias} x{count}" for alias, count in aliases.items() if count > 1]

    marts_total = len(marts)
    marts_ok = len([name for name in marts if name in built])
    return {
        "modelos_total": marts_total,
        "modelos_ok": marts_ok,
        "erros_execucao": errors,
        "testes_total": len(tests),
        "testes_ok": sum(1 for t in tests if t["ok"]),
        "testes_falhos": [t for t in tests if not t["ok"]],
        "fanout": fanout,
        "alias_duplicado": alias_dups,
    }


def _toposort(names: list[str], models: dict[str, str]) -> list[str]:
    deps = {name: {d for d in REF_PATTERN.findall(models[name]) if d in names} for name in names}
    order: list[str] = []
    pending = sorted(names)
    while pending:
        ready = [n for n in pending if deps[n] <= set(order)]
        if not ready:  # cycle: keep going, the failure will show up as an error
            ready = pending[:1]
        for n in ready:
            order.append(n)
            pending.remove(n)
    return order


def _run_schema_tests(schema_text: str, db: duckdb.DuckDBPyConnection, built: dict[str, str]) -> list[dict[str, Any]]:
    if not schema_text:
        return []
    schema = yaml.safe_load(schema_text) or {}
    results = []
    for model in schema.get("models", []):
        name = model["name"]
        for column in model.get("columns", []):
            for test in column.get("data_tests", []):
                label, sql = _test_sql(name, column["name"], test)
                if sql is None:
                    continue
                entry = {"modelo": name, "coluna": column["name"], "teste": label}
                if name not in built:
                    results.append({**entry, "ok": False, "falhas": None, "erro": "modelo não foi construído"})
                    continue
                try:
                    failures = db.execute(sql).fetchone()[0]
                    results.append({**entry, "ok": failures == 0, "falhas": failures})
                except Exception as exc:  # noqa: BLE001
                    results.append({**entry, "ok": False, "falhas": None, "erro": str(exc).splitlines()[0][:200]})
    return results


def _test_sql(model: str, column: str, test: Any) -> tuple[str, str | None]:
    m, c = f'"{model}"', f'"{column}"'
    if test == "not_null":
        return "not_null", f"select count(*) from {m} where {c} is null"
    if test == "unique":
        return "unique", f"select count(*) from (select {c} from {m} where {c} is not null group by {c} having count(*) > 1)"
    if isinstance(test, dict) and "relationships" in test:
        rel = test["relationships"]
        target = REF_PATTERN.sub(lambda x: x.group(1), "{{ " + rel["to"] + " }}")
        target = target.strip("{} ")
        field = rel["field"]
        return "relationships", (
            f'select count(*) from {m} as child left join "{target}" as parent '
            f'on child.{c} = parent."{field}" where child.{c} is not null and parent."{field}" is null'
        )
    return str(test), None


def _fanout(models: dict[str, str], db: duckdb.DuckDBPyConnection, built: dict[str, str]) -> list[dict[str, Any]]:
    """Facts must keep one row per source row; more rows means a join duplicated them."""
    out = []
    for name, sql in models.items():
        if not name.startswith("fct_") and "fct" not in name and "fact" not in name:
            continue
        if name not in built:
            continue
        match = re.search(r"ref\('stg_([^']+)'\)", sql)
        if not match:
            continue
        source = match.group(1)
        fact_rows = db.execute(f'select count(*) from "{name}"').fetchone()[0]
        source_rows = db.execute(f'select count(*) from "{source}"').fetchone()[0]
        if fact_rows != source_rows:
            out.append({"modelo": name, "linhas_fato": fact_rows, "linhas_origem": source_rows})
    return out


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
