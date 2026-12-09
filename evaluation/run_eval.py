"""Run the DW-AI evaluation against the reference models.

For each scenario: ingest the demo CSVs, profile them, build the deterministic
plan, call the AI N times (same prompt, temperature 0.1), and score every plan
against ``evaluation/reference/<scenario>.yaml``. Every plan is saved as JSON so
the scores can be recomputed later without calling the provider again.

Usage (from the repository root):

    uv run --frozen python -m evaluation.run_eval                      # deterministic only
    GROQ_API_KEY=... uv run --frozen python -m evaluation.run_eval --ai-runs 5
    uv run --frozen python -m evaluation.run_eval --rescore evaluation/results/<run>

The API key is read only from the environment and is never written to disk.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import statistics
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dw_ai import __version__ as dw_ai_version
from dw_ai.ai_agent import AIProviderConfig, generate_model_plan, plan_from_content
from dw_ai.dbt_generator import generate_dbt_project
from dw_ai.ingestion import ingest_files
from dw_ai.modelling import deterministic_model_plan
from dw_ai.models import ModelPlan
from dw_ai.profiling import profile_duckdb
from evaluation import claude_cli, scoring, structural

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_DIR = ROOT / "evaluation" / "reference"
RESULTS_DIR = ROOT / "evaluation" / "results"
SCENARIOS = ("varejo", "universidade", "saude", "adventureworks", "olist")
SAMPLE_ROWS = 100  # same default as the Streamlit app


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scenarios", nargs="+", default=list(SCENARIOS), choices=SCENARIOS)
    parser.add_argument("--ai-runs", type=int, default=0, help="AI executions per scenario (0 = deterministic only)")
    parser.add_argument("--provider", default="groq")
    parser.add_argument("--model", default=None)
    parser.add_argument("--prompt-base", action="store_true", help="v0.1.0 prompt, without the Kimball rules (ablation)")
    parser.add_argument("--temperature", default="0.1", help="'padrao' omits it (models that only accept the default)")
    parser.add_argument("--label", default=None, help="name of the results folder")
    parser.add_argument("--rescore", type=Path, default=None, help="recompute scores from saved plans")
    args = parser.parse_args()

    out_dir = (args.rescore.resolve() if args.rescore else None) or RESULTS_DIR / (args.label or datetime.now().strftime("%Y-%m-%d_%H%M"))
    out_dir.mkdir(parents=True, exist_ok=True)
    temperature = None if args.temperature in {"padrao", "default", "none"} else float(args.temperature)
    config = AIProviderConfig(
        provider=args.provider, model=args.model, temperature=temperature, kimball_guidance=not args.prompt_base
    )
    if args.ai_runs and config.normalized_provider != "claude-cli" and not config.resolved_api_key:
        raise SystemExit(f"Defina a chave em {args.provider.upper()}_API_KEY antes de rodar as execuções com IA.")

    rows: list[dict[str, Any]] = []
    details: dict[str, Any] = {
        "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dw_ai_versao": dw_ai_version,
        "git_commit": _git_commit(),
        "provedor": config.display_name if args.ai_runs else None,
        "modelo": config.resolved_model if args.ai_runs else None,
        "temperatura": config.temperature if args.ai_runs else None,
        "prompt": ("base (v0.1.0)" if args.prompt_base else "com regras do Kimball (v0.2.0)") if args.ai_runs else None,
        "cenarios": {},
    }
    for scenario in args.scenarios:
        print(f"== {scenario}")
        rows += run_scenario(scenario, args, config, out_dir, details)

    _write_csv(rows, out_dir / "resumo.csv")
    (out_dir / "detalhes.json").write_text(json.dumps(details, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    (out_dir / "tabelas.md").write_text(render_tables(rows, details), encoding="utf-8")
    print(f"\nResultados em {out_dir.relative_to(ROOT)}")


def run_scenario(scenario: str, args: argparse.Namespace, config: AIProviderConfig, out_dir: Path, details: dict) -> list[dict]:
    reference = scoring.load_reference(REFERENCE_DIR / f"{scenario}.yaml")
    paths = sorted((ROOT / reference.source_folder).glob("*.csv"))
    conn, registry = ingest_files(paths)
    profile = profile_duckdb(conn, registry, sample_rows=SAMPLE_ROWS)
    plans_dir = out_dir / "planos" / scenario
    plans_dir.mkdir(parents=True, exist_ok=True)

    # The deterministic plan is free and reproducible: always rebuilt from the code.
    deterministic = deterministic_model_plan(profile)
    (plans_dir / "deterministico.json").write_text(deterministic.model_dump_json(indent=2), encoding="utf-8")
    plans: list[tuple[str, ModelPlan]] = [("deterministico", deterministic)]

    if args.rescore:
        run_ids = sorted(
            {path.name.split(".")[0] for path in plans_dir.glob("ia_*.json")}, key=lambda rid: int(rid.split("_")[1])
        )
    else:
        run_ids = [f"ia_{i}" for i in range(1, args.ai_runs + 1)]

    for run_id in run_ids:
        plan_path = plans_dir / f"{run_id}.json"
        raw_path = plans_dir / f"{run_id}.resposta.json"
        if raw_path.exists():
            # Already answered (and paid for): re-validate the saved answer with the
            # current code, never call the provider again.
            raw = json.loads(raw_path.read_text(encoding="utf-8"))
            plan = plan_from_content(raw["content"], profile, copy.deepcopy(deterministic), config, raw, guard=False)
            plan_path.write_text(plan.model_dump_json(indent=2), encoding="utf-8")
            plans.append((run_id, plan))
            status = "ok" if plan.generation_method == "ai" else f"FALHOU ({plan.ai_error})"
            print(f"   {run_id}: reaproveitada da resposta salva · {status}")
            continue
        if args.rescore:
            if plan_path.exists():  # failed before any answer arrived
                plans.append((run_id, ModelPlan.model_validate_json(plan_path.read_text(encoding="utf-8"))))
            continue

        raw: dict = {}
        if config.normalized_provider == "claude-cli":
            plan = claude_cli.generate(profile, copy.deepcopy(deterministic), config, raw, workdir=out_dir / "_isolado")
        else:
            plan = generate_model_plan(
                profile, copy.deepcopy(deterministic), enabled=True, provider_config=config, guard=False, raw_sink=raw
            )
        # Saved right away, one file per call, so a crash never loses a paid call.
        plan_path.write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        if raw:
            raw_path.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
        plans.append((run_id, plan))
        status = "ok" if plan.generation_method == "ai" else f"FALHOU ({plan.ai_error})"
        print(f"   {run_id}: {status}")
        if _is_transient_failure(plan):
            raise SystemExit("Limite ou falha de conexão do provedor: parei pra não gastar à toa. Rode de novo com o mesmo --label pra retomar.")

    det_plan = next(plan for run_id, plan in plans if run_id == "deterministico")
    scenario_details = {
        "tabelas": len(profile.tables),
        "relacionamentos_perfil": scoring.score_relationships(profile, reference),
        "execucoes": {},
    }
    rows = []
    det_row = None
    for run_id, plan in plans:
        row, info = evaluate_plan(scenario, run_id, plan, det_plan, profile, registry, conn, reference)
        if run_id == "deterministico":
            det_row = row
        elif row["ia_falhou"] == 0 and det_row is not None:
            # Guard (v0.2.0): if the AI plan breaks the artefact, fall back to the deterministic plan.
            guarded = det_row if row["erros_bloqueantes"] > 0 else row
            row.update({f"trava_{k}": guarded[k] for k in ("f1_medio", "correcoes", "erros_bloqueantes")})
            row["trava_acionada"] = int(row["erros_bloqueantes"] > 0)
        rows.append(row)
        scenario_details["execucoes"][run_id] = info
        print(f"   {run_id}: F1 médio {row['f1_medio']:.2f}, correções {row['correcoes']}, erros {row['erros_bloqueantes']}")
    details["cenarios"][scenario] = scenario_details
    return rows


def evaluate_plan(scenario, run_id, plan, det_plan, profile, registry, conn, reference) -> tuple[dict, dict]:
    score = scoring.score_plan(plan, reference)
    issues = structural.plan_checks(plan, profile)
    bundle = generate_dbt_project(plan, profile, registry)
    issues += structural.date_link_checks(plan, bundle)
    execution = structural.execute_bundle(bundle, conn)
    struct = structural.summarize(issues, execution)

    is_ai_run = run_id != "deterministico"
    row: dict[str, Any] = {
        "cenario": scenario,
        "execucao": run_id,
        "metodo": plan.generation_method,
        "ia_falhou": int(is_ai_run and plan.generation_method != "ai"),
        "modelo_ia": plan.ai_model or "",
        "tokens_entrada": plan.ai_prompt_tokens or 0,
        "tokens_saida": plan.ai_completion_tokens or 0,
        "n_fatos": len(plan.facts),
        "n_dimensoes": len(plan.dimensions),
    }
    for category in scoring.CATEGORIES:
        for metric in ("precisao", "revocacao", "f1", "vp", "fp", "fn"):
            row[f"{category}_{metric}"] = score[category][metric]
    row.update(
        {
            "f1_medio": score["f1_medio"],
            "grao_correto": score["grao_correto"],
            "aditividade": score["aditividade"] if score["aditividade"] is not None else "",
            "dimensao_data_correta": int(score["dimensao_data_correta"]),
            "correcoes": score["correcoes"],
            "modelos_ok": execution["modelos_ok"],
            "modelos_total": execution["modelos_total"],
            "testes_ok": execution["testes_ok"],
            "testes_total": execution["testes_total"],
            **{f"est_{k}": v for k, v in struct.items()},
            "erros_bloqueantes": structural.blocking_errors(struct),
        }
    )
    info = {
        "diferencas": scoring.item_diff(plan, reference),
        "problemas_plano": issues,
        "execucao_sql": execution,
    }
    if is_ai_run and plan.generation_method == "ai":
        changes = scoring.classify_ai_changes(det_plan, plan, reference)
        info["mudancas_ia"] = changes
        for kind in ("melhora", "piora"):
            row[f"ia_{kind}"] = sum(c[kind] for c in changes.values())
    return row, info


# --------------------------------------------------------------------------- output


def _write_csv(rows: list[dict], path: Path) -> None:
    fields: list[str] = []
    for row in rows:
        fields += [key for key in row if key not in fields]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _mean_sd(values: list[float]) -> str:
    if not values:
        return "–"
    if len(values) == 1:
        return f"{values[0]:.2f}"
    return f"{statistics.mean(values):.2f} ± {statistics.stdev(values):.2f}"


def render_tables(rows: list[dict], details: dict) -> str:
    out = [
        "# Resultados da avaliação",
        "",
        f"Gerado em {details['gerado_em']} · DW-AI {details['dw_ai_versao']} · commit {details['git_commit']}",
        "",
        "## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)",
        "",
        "| cenário | categoria | determinístico | IA | Δ (IA − det.) |",
        "|---|---|---|---|---|",
    ]
    for scenario in details["cenarios"]:
        det = [r for r in rows if r["cenario"] == scenario and r["execucao"] == "deterministico"][0]
        ai = [r for r in rows if r["cenario"] == scenario and r["execucao"] != "deterministico" and not r["ia_falhou"]]
        for category in (*scoring.CATEGORIES, "f1_medio"):
            key = category if category == "f1_medio" else f"{category}_f1"
            ai_values = [r[key] for r in ai]
            delta = f"{statistics.mean(ai_values) - det[key]:+.2f}" if ai_values else "–"
            out.append(f"| {scenario} | {category} | {det[key]:.2f} | {_mean_sd(ai_values)} | {delta} |")

    out += [
        "",
        "## Tabela 2 · Correções e erros estruturais",
        "",
        "| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        out.append(
            f"| {r['cenario']} | {r['execucao']}{' (falhou → det.)' if r['ia_falhou'] else ''} | {r['correcoes']} | "
            f"{r['erros_bloqueantes']} | {r['testes_ok']}/{r['testes_total']} | "
            f"{'sim' if r['dimensao_data_correta'] else 'não'} | {r['grao_correto']:.2f} |"
        )

    ai_rows = [r for r in rows if "ia_melhora" in r]
    if ai_rows:
        out += [
            "",
            "## Tabela 3 · O que a IA mudou em relação ao determinístico",
            "",
            "| cenário | execução | melhora | piora | trava acionada | correções com trava |",
            "|---|---|---|---|---|---|",
        ]
        for r in ai_rows:
            out.append(
                f"| {r['cenario']} | {r['execucao']} | {r['ia_melhora']} | {r['ia_piora']} | "
                f"{'sim' if r.get('trava_acionada') else 'não'} | {r.get('trava_correcoes', '–')} |"
            )

    out += ["", "## Tabela 4 · Relacionamentos encontrados no perfilamento", "", "| cenário | VP | FP | FN | F1 |", "|---|---|---|---|---|"]
    for scenario, info in details["cenarios"].items():
        rel = info["relacionamentos_perfil"]
        out.append(f"| {scenario} | {rel['vp']} | {rel['fp']} | {rel['fn']} | {rel['f1']:.2f} |")
    return "\n".join(out) + "\n"


def _is_transient_failure(plan: ModelPlan) -> bool:
    """Rate limit or connection error: nothing was generated (and nothing billed), so retry."""
    error = (plan.ai_error or "").lower()
    return plan.generation_method != "ai" and any(
        token in error for token in ("rate_limit", "429", "413", "connection", "timeout", "temporarily", "503", "502")
    )


def _git_commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:  # noqa: BLE001
        return "desconhecido"


if __name__ == "__main__":
    main()
