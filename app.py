"""Streamlit entrypoint for DW-AI (v0.2.0).

The interface follows the pipeline of the tool, one step per tab:

1. Source: demo scenario or uploaded files, loaded into DuckDB.
2. Profile: tables, columns, roles and the relationships found.
3. Model: the deterministic plan, the AI proposal (live call or a saved answer
   from the evaluation) and what the AI changed; the structural guard decides
   which plan is used.
4. Validation: the generated dbt project is executed in DuckDB and its tests run.
5. dbt project: the files and the ZIP.
"""

from __future__ import annotations

import hashlib
import html
import json
import tempfile
import threading
from pathlib import Path

# Streamlit runs each script rerun in a secondary thread. On macOS those threads get a
# 512 KB stack, too small for the pandas/pyarrow conversion behind st.dataframe after a
# model is generated, and the server dies with a segmentation fault. A larger stack for
# the threads created from here on avoids it (Linux already defaults to 8 MB).
threading.stack_size(64 * 1024 * 1024)
from typing import Any

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from dw_ai import __version__
from dw_ai.ai_agent import MODELLING_GUIDANCE, NO_KEY_ERROR, SYSTEM_PROMPT_BASE, AIProviderConfig, build_messages, generate_model_plan, plan_from_content
from dw_ai.artifacts import build_artifact_zip
from dw_ai.diagram import build_mermaid_diagram
from dw_ai.execution import date_link_checks, execute_bundle
from dw_ai.ingestion import SUPPORTED_FILE_SUFFIXES, ingest_files
from dw_ai.modelling import deterministic_model_plan
from dw_ai.models import DatasetProfile, DimensionModel, DimensionRef, FactModel, ModelPlan
from dw_ai.profiling import profile_duckdb
from dw_ai.validation import blocking_plan_errors, is_date_dimension, plan_checks
from evaluation.scoring import load_reference, reference_items, score_plan
from evaluation.scoring import plan_items as reference_plan_items

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "evaluation" / "results"

# key: (Portuguese label, English label, folder, public dataset?)
SCENARIOS = {
    "varejo": ("Varejo", "Retail", "test_data/easy_retail", False),
    "universidade": ("Universidade", "University", "test_data/medium_university", False),
    "saude": ("Saúde", "Healthcare", "test_data/hard_healthcare", False),
    "adventureworks": ("AdventureWorks (público)", "AdventureWorks (public)", "test_data/adventureworks_sales", True),
    "olist": ("Olist (público, dados reais)", "Olist (public, real data)", "test_data/olist", True),
}

# Saved answers of the evaluation (evaluation/results/<folder>/planos/<scenario>/ia_N.resposta.json).
# Saved evaluation answers: model -> (folder with the guided prompt, folder with the base prompt).
SAVED_MODELS = {
    "GPT-6 Luna": ("nous-gpt-6-luna", "nous-gpt-6-luna-prompt-base"),
    "DeepSeek V4 Flash": ("nous-deepseek-v4-flash", "nous-deepseek-v4-flash-prompt-base"),
    "Claude Opus 5.5": ("claude-opus-5-5", "claude-opus-5-5-prompt-base"),
}

LIVE_PROVIDERS = {
    "nous": ["openai/gpt-6-luna", "deepseek/deepseek-v4-flash-20260423"],
    "openai": [],
    "groq": [],
    "deepseek": [],
}

ADDITIVITY = {
    "additive": ("aditiva", "additive"),
    "semi_additive": ("semiaditiva", "semi-additive"),
    "non_additive": ("não aditiva", "non-additive"),
}

# Interface text: key -> (Portuguese, English).
TEXT = {
    "caption": (
        "Proposta inicial de modelo dimensional (Kimball) e projeto dbt a partir de dados operacionais.",
        "Initial dimensional model (Kimball) and dbt project from operational data.",
    ),
    "steps": (
        ["Fonte", "Perfil", "Modelo", "Validação", "Projeto dbt"],
        ["Source", "Profile", "Model", "Validation", "dbt project"],
    ),
    "settings": ("Configuração", "Settings"),
    "sample_rows": ("Linhas de amostra por tabela", "Sample rows per table"),
    "ai_mode": ("Refinamento por IA", "AI refinement"),
    "ai_modes": (
        ["Desligado (só regras)", "Resposta salva da avaliação", "Chamar o provedor agora"],
        ["Off (rules only)", "Saved answer from the evaluation", "Call the provider now"],
    ),
    "ai_caption": (
        "A IA recebe só metadados e amostras limitadas. O plano das regras é gerado antes e fica como reserva.",
        "The AI receives metadata and bounded samples only. The rule-based plan is built first and kept as fallback.",
    ),
    "saved_arm": ("Modelo", "Model"),
    "prompt_choice": ("Prompt", "Prompt"),
    "prompt_options": (["Orientado (base + 5 orientações de Kimball)", "Base"], ["Guided (base + 5 Kimball rules)", "Base"]),
    "prompt_stats": (
        "Na avaliação, o orientado teve F1 médio de {guided} contra {base} do base e foi melhor em {wins} de {total} combinações de modelo e cenário. O efeito é pequeno e depende do caso: grande no Claude Opus 5.5 (varejo e universitário), negativo no GPT-6 Luna na saúde.",
        "In the evaluation the guided prompt had a mean F1 of {guided} against {base} for the base prompt and won {wins} of {total} model and scenario combinations. The effect is small and case-dependent: large for Claude Opus 5.5 (retail and university), negative for GPT-6 Luna in healthcare.",
    ),
    "scenario_stats": ("Na avaliação, neste cenário (F1 médio de 5 execuções)", "In the evaluation, this scenario (mean F1 of 5 runs)"),
    "rules_col": ("Regras", "Rules"),
    "guided_col": ("Orientado", "Guided"),
    "saved_run": ("Execução", "Run"),
    "saved_help": (
        "Reaproveita uma das 150 respostas da avaliação, sem nova chamada. Disponível nos cinco cenários de demonstração.",
        "Replays one of the 150 evaluation answers, without a new call. Available for the five demo scenarios.",
    ),
    "provider": ("Provedor", "Provider"),
    "api_key": ("Chave de API (ou variável de ambiente)", "API key (or environment variable)"),
    "model": ("Modelo", "Model"),
    "guard": ("Trava estrutural", "Structural guard"),
    "guard_help": (
        "Descarta o plano da IA que geraria um projeto dbt quebrado e volta para o plano das regras.",
        "Discards an AI plan that would generate a broken dbt project and returns to the rule-based plan.",
    ),
    "source_title": ("1. Escolha a fonte", "1. Choose the source"),
    "demo": ("Cenário de demonstração", "Demo scenario"),
    "upload": ("Ou envie seus arquivos", "Or upload your files"),
    "upload_help": ("CSV, TSV, XLSX, Parquet, JSON ou NDJSON.", "CSV, TSV, XLSX, Parquet, JSON or NDJSON."),
    "missing_public": (
        "Os dados deste cenário público não estão na pasta. Veja o README: `scripts/download_adventureworks.py` ou o zip da Olist no Kaggle.",
        "This public scenario's data is not in the folder. See the README: `scripts/download_adventureworks.py` or the Olist zip from Kaggle.",
    ),
    "loading": ("Carregando no DuckDB e perfilando...", "Loading into DuckDB and profiling..."),
    "uploads_active": ("Usando os arquivos enviados.", "Using the uploaded files."),
    "tables": ("Tabelas", "Tables"),
    "rows": ("Registros", "Rows"),
    "columns": ("Colunas", "Columns"),
    "relationships": ("Relacionamentos encontrados", "Relationships found"),
    "rel_note": (
        "O perfilamento reconhece uma chave quando ela é única, sem vazios e tem o nome no formato `<tabela>_id`; "
        "a ligação é confirmada pelos valores. Nomes fora dessa convenção não são reconhecidos.",
        "Profiling recognises a key when it is unique, has no nulls and is named `<table>_id`; "
        "the link is confirmed by the values. Names outside that convention are not recognised.",
    ),
    "no_rel": ("Nenhum relacionamento encontrado.", "No relationship found."),
    "role": ("papel", "role"),
    "generate": ("Gerar modelo dimensional", "Generate dimensional model"),
    "generating": ("Gerando o plano das regras e consultando a IA...", "Building the rule-based plan and asking the AI..."),
    "need_model": ("Gere o modelo na aba Modelo.", "Generate the model in the Model tab."),
    "status_rules": ("Plano das regras (IA desligada).", "Rule-based plan (AI off)."),
    "status_ai": ("Plano da IA aceito: {model}.", "AI plan accepted: {model}."),
    "status_guard": (
        "A trava descartou o plano da IA ({model}), que quebraria o projeto. Foi usado o plano das regras.",
        "The guard discarded the AI plan ({model}), which would break the project. The rule-based plan was used.",
    ),
    "status_unguarded": (
        "Trava desligada: o plano da IA ({model}) foi usado mesmo com erros estruturais.",
        "Guard off: the AI plan ({model}) was used despite structural errors.",
    ),
    "status_nokey": ("Nenhuma chave informada; foi usado o plano das regras.", "No API key provided; the rule-based plan was used."),
    "status_failed": ("A IA não devolveu um plano válido; foi usado o plano das regras.", "The AI did not return a valid plan; the rule-based plan was used."),
    "facts": ("Fatos", "Facts"),
    "dimensions": ("Dimensões", "Dimensions"),
    "measures": ("Medidas", "Measures"),
    "links": ("Ligações", "Links"),
    "dates": ("Papéis de data", "Date roles"),
    "degenerate": ("Degeneradas", "Degenerate"),
    "additivity": ("Aditividade", "Additivity"),
    "changes_caption": (
        "Comparação pela tabela e coluna de origem, nunca pelo nome gerado.",
        "Compared by source table and column, never by the generated name.",
    ),
    "added": ("Acrescentou", "Added"),
    "removed": ("Tirou", "Removed"),
    "rules": ("Regras", "Rules"),
    "metric_help": {
        "facts": ("Tabelas de eventos ou transações que viram fatos.", "Event or transaction tables that become facts."),
        "dimensions": ("Dimensões propostas, inclusive as derivadas de colunas de texto.", "Proposed dimensions, including those derived from text columns."),
        "measures": ("Colunas numéricas tratadas como medidas dos fatos.", "Numeric columns treated as fact measures."),
        "links": ("Ligações entre cada fato e suas dimensões.", "Links between each fact and its dimensions."),
        "dates": ("Colunas de data ligadas à dimensão de data (data do pedido, de envio...).", "Date columns linked to the date dimension (order date, ship date...)."),
        "degenerate": ("Identificadores mantidos no fato sem dimensão própria, como o número do pedido.", "Identifiers kept in the fact without a dimension of their own, such as the order number."),
    },
    "metric_neutral": (
        "Ter mais ou menos não é melhor nem pior por si só: o que importa é acertar o que um especialista modelaria.",
        "More or fewer is neither better nor worse in itself: what matters is matching what an expert would model.",
    ),
    "metric_scored": (
        "F1 contra o gabarito do cenário: regras {rules}, este plano {plan}. Quantidade nas regras: {count}.",
        "F1 against the scenario answer key: rules {rules}, this plan {plan}. Count in the rules: {count}.",
    ),
    "metrics_caption_scored": (
        "Abaixo de cada número, a variação do F1 contra o gabarito do cenário em relação às regras: verde melhorou, vermelho piorou. F1 médio: regras {rules}, este plano {plan}.",
        "Below each number, the change in F1 against the scenario answer key relative to the rules: green improved, red got worse. Mean F1: rules {rules}, this plan {plan}.",
    ),
    "key_caption": (
        "Cada item do gabarito do cenário, das regras e deste plano, casado pela tabela e coluna de origem como na avaliação. Verde: concorda com o gabarito. Vermelho: sobrou (não está no gabarito) ou faltou (está no gabarito). Gabarito completo, com as justificativas: `evaluation/reference/{scenario}.yaml` no repositório.",
        "Every item of the scenario answer key, the rules and this plan, matched by source table and column as in the evaluation. Green: agrees with the key. Red: extra (not in the key) or missing (in the key). Full answer key, with the reasoning: `evaluation/reference/{scenario}.yaml` in the repository.",
    ),
    "key_only_diff": ("Mostrar só onde as regras e este plano diferem", "Show only where the rules and this plan differ"),
    "key_cols": (("Elemento", "Item", "Gabarito", "Regras", "Este plano"), ("Element", "Item", "Answer key", "Rules", "This plan")),
    "key_marks": (("sim", "sobrou", "faltou", "não"), ("yes", "extra", "missing", "no")),
    "metrics_caption_neutral": (
        "Abaixo de cada número, a diferença de quantidade em relação às regras. Sem gabarito para estes dados, não dá para dizer se a mudança melhorou ou piorou.",
        "Below each number, the difference in count relative to the rules. With no answer key for this data, there is no telling whether the change helped.",
    ),
    "ai": ("IA", "AI"),
    "guard_errors": ("Erros que quebrariam o projeto", "Errors that would break the project"),
    "view_plan": ("Ver o plano", "Show plan"),
    "plan_final": ("Usado no projeto", "Used in the project"),
    "plan_rules": ("Das regras", "Rule-based"),
    "plan_ai": ("Proposta da IA", "AI proposal"),
    "plan_key": ("Gabarito do cenário", "Scenario answer key"),
    "plan_title": ("Plano dimensional", "Dimensional plan"),
    "key_plan_caption": (
        "Modelo de referência elaborado pelo autor pelos quatro passos de Kimball, antes de qualquer execução do DW-AI, e usado como gabarito na avaliação. Arquivo completo: `evaluation/reference/{scenario}.yaml`.",
        "Reference model written by the author with Kimball's four steps, before any DW-AI run, and used as the answer key in the evaluation. Full file: `evaluation/reference/{scenario}.yaml`.",
    ),
    "compare_title": ("Como o plano usado se compara", "How the plan in use compares"),
    "tab_key": ("Gabarito item a item", "Answer key item by item"),
    "tab_changes": ("O que a IA mudou", "What the AI changed"),
    "grain": ("Grão", "Grain"),
    "source": ("origem", "source"),
    "star": ("Esquema estrela", "Star schema"),
    "er": ("Diagrama entidade-relacionamento", "Entity-relationship diagram"),
    "er_caption": (
        "As mesmas chaves e colunas dos modelos dbt gerados; cada ligação leva o nome da coluna do fato que a implementa.",
        "The same keys and columns as the generated dbt models; each link is named after the fact column that implements it.",
    ),
    "rationale": ("Justificativa e premissas", "Rationale and assumptions"),
    "tokens": ("Tokens", "Tokens"),
    "prompt_title": ("Prompt enviado à IA", "Prompt sent to the AI"),
    "prompt_base": ("prompt base", "base prompt"),
    "prompt_guided": ("prompt orientado", "guided prompt"),
    "prompt_caption": (
        "A mesma mensagem para os três modelos. O prompt orientado é o base acrescido das cinco orientações de Kimball (o bloco \"Kimball rules to apply\"). A mensagem do usuário leva o perfil compacto das fontes, o plano das regras (fallback_plan) e o formato da resposta.",
        "The same message for all three models. The guided prompt is the base prompt plus the five Kimball rules (the \"Kimball rules to apply\" block). The user message carries the compact profile, the rule-based plan (fallback_plan) and the answer format.",
    ),
    "prompt_system": ("Mensagem de sistema (prompt base)", "System message (base prompt)"),
    "prompt_guidance": ("Acrescentado no prompt orientado", "Added in the guided prompt"),
    "prompt_user": ("Mensagem do usuário (JSON)", "User message (JSON)"),
    "plan_checks": ("Conferência do plano", "Plan checks"),
    "no_issues": ("Nenhum problema no plano.", "No issue in the plan."),
    "run": ("Executar o projeto dbt no DuckDB", "Run the dbt project in DuckDB"),
    "run_help": (
        "Cria cada modelo numa cópia dos dados, na ordem das dependências, roda os testes declarados no schema.yml "
        "e confere se cada fato mantém o número de linhas da origem.",
        "Builds every model on a copy of the data in dependency order, runs the tests declared in schema.yml "
        "and checks that each fact keeps the row count of its source.",
    ),
    "models_ok": ("Modelos criados", "Models built"),
    "tests_ok": ("Testes aprovados", "Tests passed"),
    "fanout": ("Fatos com linhas duplicadas", "Facts with duplicated rows"),
    "exec_errors": ("Modelos com erro", "Models with errors"),
    "failed_tests": ("Testes que falharam", "Failed tests"),
    "all_ok": ("O projeto roda e passa em todos os testes que declara.", "The project runs and passes every test it declares."),
    "download": ("Baixar o projeto dbt (.zip)", "Download the dbt project (.zip)"),
    "file": ("Arquivo", "File"),
}

ROLE_LABELS = {
    "key": ("chave", "key"),
    "id": ("identificador", "identifier"),
    "date": ("data", "date"),
    "number": ("numérica", "numeric"),
    "text": ("texto", "text"),
}


def tr(key: str) -> Any:
    return TEXT[key][st.session_state.get("lang", 0)]


def label(pair: tuple[str, str]) -> str:
    return pair[st.session_state.get("lang", 0)]


# --------------------------------------------------------------------------- data loading


@st.cache_resource(show_spinner=False)
def load_folder(folder: str, sample_rows: int):
    """Ingest and profile a demo folder once per sample size (Olist has 1.5 million rows)."""
    conn, registry = ingest_files(sorted((ROOT / folder).glob("*.csv")))
    return conn, registry, profile_duckdb(conn, registry, sample_rows=sample_rows)


@st.cache_resource(show_spinner=False)
def load_uploads(digest: str, files: tuple[tuple[str, bytes], ...], sample_rows: int):
    """Uploads are written to a private temporary folder because DuckDB readers need paths."""
    folder = Path(tempfile.mkdtemp(prefix=f"dw_ai_{digest[:8]}_"))
    paths = []
    for name, data in files:
        target = folder / Path(name).name
        target.write_bytes(data)
        paths.append(target)
    conn, registry = ingest_files(paths)
    return conn, registry, profile_duckdb(conn, registry, sample_rows=sample_rows)


def clear_model() -> None:
    for key in ("result", "execution"):
        st.session_state.pop(key, None)


# --------------------------------------------------------------------------- sidebar


def sidebar() -> dict[str, Any]:
    with st.sidebar:
        st.session_state["lang"] = ["Português", "English"].index(
            st.radio("Idioma / Language", ["Português", "English"], horizontal=True, key="lang_choice")
        )
        st.header(tr("settings"))
        sample_rows = st.slider(tr("sample_rows"), 10, 1000, 100, 10)
        modes = tr("ai_modes")
        mode = modes.index(st.radio(tr("ai_mode"), modes, index=1))
        options: dict[str, Any] = {"sample_rows": sample_rows, "mode": mode}
        if mode == 1:
            st.caption(tr("saved_help"))
            options["saved_model"] = st.selectbox(tr("saved_arm"), list(SAVED_MODELS))
            options["guidance"] = prompt_choice()
            options["run"] = st.selectbox(tr("saved_run"), [1, 2, 3, 4, 5])
        elif mode == 2:
            provider = st.selectbox(tr("provider"), list(LIVE_PROVIDERS), format_func=lambda p: AIProviderConfig(provider=p).display_name)
            known = LIVE_PROVIDERS[provider]
            default = known[0] if known else AIProviderConfig(provider=provider).default_model
            options["provider"] = provider
            options["model"] = st.selectbox(tr("model"), known) if known else st.text_input(tr("model"), value=default)
            options["api_key"] = st.text_input(tr("api_key"), type="password")
            options["guidance"] = prompt_choice()
        if mode:
            options["guard"] = st.toggle(tr("guard"), value=True, help=tr("guard_help"))
            st.caption(tr("ai_caption"))
        st.divider()
        st.caption(f"DW-AI v{__version__}")
    return options


def num(value: float) -> str:
    text = f"{value:.2f}"
    return text.replace(".", ",") if st.session_state.get("lang", 0) == 0 else text


def prompt_choice() -> bool:
    """Base or guided prompt, with what the evaluation found about each. True = guided."""
    choices = tr("prompt_options")
    guided = st.radio(tr("prompt_choice"), choices, index=0) == choices[0]
    stats = evaluation_stats()
    if stats:
        overall = stats["overall"]
        st.caption(tr("prompt_stats").format(**{**overall, "guided": num(overall["guided"]), "base": num(overall["base"])}))
    return guided


@st.cache_data
def evaluation_stats() -> dict[str, Any] | None:
    """Mean F1 per model, prompt and scenario, from the saved evaluation (valid answers only)."""
    import csv

    per_cell: dict[tuple[str, str, str], float] = {}
    rules: dict[str, float] = {}
    for model, folders in SAVED_MODELS.items():
        for prompt, folder in zip(("guided", "base"), folders):
            path = RESULTS / folder / "resumo.csv"
            if not path.exists():
                return None
            values: dict[str, list[float]] = {}
            for row in csv.DictReader(path.open(encoding="utf-8")):
                if row["execucao"] == "deterministico":
                    rules[row["cenario"]] = float(row["f1_medio"])
                elif row["ia_falhou"] in ("", "0", "False"):
                    values.setdefault(row["cenario"], []).append(float(row["f1_medio"]))
            for scenario, scores in values.items():
                per_cell[(model, prompt, scenario)] = sum(scores) / len(scores)
    pairs = [(per_cell[(m, "guided", s)], per_cell[(m, "base", s)]) for (m, p, s) in per_cell if p == "guided"]
    mean = lambda xs: sum(xs) / len(xs)
    return {
        "cells": per_cell,
        "rules": rules,
        "overall": {
            "guided": mean([g for g, _ in pairs]),
            "base": mean([b for _, b in pairs]),
            "wins": sum(g > b for g, b in pairs),
            "total": len(pairs),
        },
    }


def scenario_stats_table(scenario: str) -> None:
    stats = evaluation_stats()
    if not stats or scenario not in stats["rules"]:
        return
    cells = stats["cells"]
    rows = [
        {
            tr("saved_arm"): model,
            "Base": num(cells[(model, "base", scenario)]),
            tr("guided_col"): num(cells[(model, "guided", scenario)]),
        }
        for model in SAVED_MODELS
    ]
    st.caption(f"{tr('scenario_stats')}. {tr('rules_col')}: {num(stats['rules'][scenario])}.")
    st.dataframe(rows, hide_index=True, width=520)


# --------------------------------------------------------------------------- step 1: source


def source_step(options: dict[str, Any]):
    st.subheader(tr("source_title"))
    demo_col, upload_col = st.columns([1, 1])
    with upload_col:
        uploads = st.file_uploader(
            tr("upload"),
            type=[suffix.lstrip(".") for suffix in SUPPORTED_FILE_SUFFIXES],
            accept_multiple_files=True,
            help=tr("upload_help"),
        )
    with demo_col:
        scenario = st.selectbox(
            tr("demo"), list(SCENARIOS), format_func=lambda key, lang=st.session_state.get("lang", 0): SCENARIOS[key][lang], disabled=bool(uploads)
        )
    source_key = scenario
    if uploads:
        files = tuple((upload.name, upload.getvalue()) for upload in uploads)
        digest = hashlib.sha256(b"".join(name.encode() + data for name, data in files)).hexdigest()
        source_key = f"upload:{digest}"
        with st.spinner(tr("loading")):
            loaded = load_uploads(digest, files, options["sample_rows"])
        st.caption(tr("uploads_active"))
        scenario = None
    else:
        folder = SCENARIOS[scenario][2]
        if not any((ROOT / folder).glob("*.csv")):
            st.warning(tr("missing_public"))
            return None
        with st.spinner(tr("loading")):
            loaded = load_folder(folder, options["sample_rows"])

    # A new source or a new AI setting invalidates the generated model.
    signature = json.dumps({"source": source_key, **{k: v for k, v in options.items() if k != "api_key"}}, sort_keys=True)
    if st.session_state.get("signature") != signature:
        st.session_state["signature"] = signature
        clear_model()
    conn, registry, profile = loaded
    return {"conn": conn, "registry": registry, "profile": profile, "scenario": scenario}


def step_bar(done: list[bool]) -> None:
    """Pipeline indicator: done steps in colour, pending in grey."""
    chips = []
    for i, name in enumerate(tr("steps")):
        cls = "done" if done[i] else "todo"
        chips.append(f'<span class="step {cls}">{i + 1}. {html.escape(name)}</span>')
    st.markdown('<div class="steps">' + '<span class="arrow">→</span>'.join(chips) + "</div>", unsafe_allow_html=True)


# --------------------------------------------------------------------------- step 2: profile


def column_role(col) -> str:
    if col.is_candidate_key:
        return label(ROLE_LABELS["key"])
    if col.is_identifier:
        return label(ROLE_LABELS["id"])
    if col.is_temporal:
        return label(ROLE_LABELS["date"])
    if col.is_numeric:
        return label(ROLE_LABELS["number"])
    return label(ROLE_LABELS["text"])


def profile_tab(profile: DatasetProfile) -> None:
    cols = st.columns(4)
    cols[0].metric(tr("tables"), len(profile.tables))
    cols[1].metric(tr("rows"), f"{sum(t.row_count for t in profile.tables):,}".replace(",", "."))
    cols[2].metric(tr("columns"), sum(len(t.columns) for t in profile.tables))
    cols[3].metric(tr("relationships"), len(profile.relationships))

    st.markdown(f"**{tr('relationships')}**")
    st.caption(tr("rel_note"))
    if profile.relationships:
        st.dataframe(
            [
                {
                    "de": f"{r.from_table}.{r.from_column}",
                    "para": f"{r.to_table}.{r.to_column}",
                    "confiança": f"{r.confidence:.0%}",
                }
                for r in profile.relationships
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info(tr("no_rel"))

    for table in profile.tables:
        with st.expander(f"{table.name} ({table.row_count:,} ".replace(",", ".") + label(("linhas", "rows")) + ")"):
            st.dataframe(
                [
                    {
                        label(("coluna", "column")): col.name,
                        label(("tipo", "type")): col.data_type,
                        tr("role"): column_role(col),
                        label(("% vazios", "% null")): f"{col.null_rate:.0%}",
                        label(("distintos", "distinct")): col.distinct_count,
                        label(("amostra", "sample")): ", ".join(map(str, col.sample_values[:3])),
                    }
                    for col in table.columns
                ],
                hide_index=True,
                width="stretch",
            )


# --------------------------------------------------------------------------- step 3: model


def build_model(ctx: dict[str, Any], options: dict[str, Any]) -> dict[str, Any]:
    """Rules first; then the AI proposal (saved or live); then the guard picks the plan."""
    profile = ctx["profile"]
    rules = deterministic_model_plan(profile)
    rules.generation_method = "deterministic"
    proposal: ModelPlan | None = None
    ai_error: str | None = None
    guidance: bool | None = None

    if options["mode"] == 1 and ctx["scenario"]:
        folder = SAVED_MODELS[options["saved_model"]][0 if options["guidance"] else 1]
        path = RESULTS / folder / "planos" / ctx["scenario"] / f"ia_{options['run']}.resposta.json"
        saved = json.loads(path.read_text(encoding="utf-8"))
        provider = "claude-cli" if "claude" in folder else "nous"
        guidance = bool(saved.get("kimball_guidance"))
        config = AIProviderConfig(provider=provider, model=saved.get("model"), kimball_guidance=guidance)
        candidate = plan_from_content(saved["content"], profile, rules.model_copy(deep=True), config, saved, guard=False)
    elif options["mode"] == 2:
        model = options["model"]
        config = AIProviderConfig(
            provider=options["provider"],
            api_key=options.get("api_key") or None,
            model=model,
            temperature=None if "gpt-6" in model else 0.1,
            kimball_guidance=options["guidance"],
        )
        guidance = options["guidance"]
        candidate = generate_model_plan(profile, rules.model_copy(deep=True), True, config, guard=False)
    else:
        candidate = None

    if candidate is not None:
        if candidate.generation_method == "ai":
            proposal = candidate
        else:
            ai_error = candidate.ai_error or "?"

    errors = blocking_plan_errors(proposal, profile) if proposal else []
    if proposal and (not errors or not options.get("guard", True)):
        final, status = proposal, ("unguarded" if errors else "ai")
    else:
        final = rules
        status = "guard" if proposal else ("failed" if ai_error else "rules")
        if status == "failed" and ai_error == NO_KEY_ERROR:
            status, ai_error = "nokey", None
    zip_bytes, bundle = build_artifact_zip(final, profile, ctx["registry"])
    return {
        "rules": rules,
        "proposal": proposal,
        "final": final,
        "status": status,
        "errors": errors,
        "ai_error": ai_error,
        # The exact messages the AI receives for this source (None when the AI is off).
        "messages": build_messages(profile, rules, guidance) if guidance is not None else None,
        "guidance": guidance,
        "zip": zip_bytes,
        "bundle": bundle,
        "scores": score_against_reference(ctx["scenario"], rules, final),
    }


SCORE_KEYS = {"facts": "fatos", "dimensions": "dimensoes", "measures": "medidas", "links": "ligacoes", "dates": "datas", "degenerate": "degeneradas"}


def score_against_reference(scenario: str | None, rules: ModelPlan, final: ModelPlan) -> dict[str, Any] | None:
    """Score the rules and the final plan against the demo scenario's answer key, as in the evaluation."""
    path = ROOT / "evaluation" / "reference" / f"{scenario}.yaml"
    if not scenario or not path.exists():
        return None
    reference = load_reference(path)
    return {
        "rules": score_plan(rules, reference),
        "final": score_plan(final, reference),
        "items": {
            "key": reference_items(reference),
            "rules": reference_plan_items(rules, reference),
            "final": reference_plan_items(final, reference),
        },
    }


ADDITIVITY_KEY = {"aditiva": "additive", "semi_aditiva": "semi_additive", "nao_aditiva": "non_additive"}


@st.cache_data(show_spinner=False)
def reference_plan(scenario: str) -> ModelPlan | None:
    """The scenario's answer key as a plan, so it is drawn like the other plans."""
    import yaml

    path = ROOT / "evaluation" / "reference" / f"{scenario}.yaml"
    if not path.exists():
        return None
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    as_list = lambda value: value if isinstance(value, list) else ([value] if value else [])
    facts, notes = [], []
    for fact in raw["facts"]:
        name = f"fct_{fact['id']}"
        measures = [m["column"] for m in fact.get("measures", [])]
        facts.append(
            FactModel(
                name=name,
                source_table=fact["source_table"],
                grain=fact.get("grain", ""),
                measures=measures,
                measure_additivity={m["column"]: ADDITIVITY_KEY.get(m.get("additivity"), "additive") for m in fact.get("measures", [])},
                degenerate_dimensions=as_list(fact.get("degenerate_dimensions")),
                dimensions=[DimensionRef(dimension=f"dim_{link['dimension']}", source_column=", ".join(as_list(link["via"]))) for link in fact.get("dimensions", [])],
                date_columns=[d["column"] for d in fact.get("dates", [])],
            )
        )
        if fact.get("justification"):
            notes.append(f"**{name}**: {' '.join(str(fact['justification']).split())}")
    dimensions = []
    for dim in raw["dimensions"]:
        name = f"dim_{dim['id']}"
        dimensions.append(
            DimensionModel(
                name=name,
                source_table=dim.get("source_table"),
                natural_key=", ".join(as_list(dim.get("natural_key"))) or None,
                surrogate_key=f"{dim['id']}_key",
                columns=as_list(dim.get("columns")),
            )
        )
        if dim.get("justification"):
            notes.append(f"**{name}**: {' '.join(str(dim['justification']).split())}")
    date = raw.get("date_dimension") or {}
    if date.get("justification"):
        notes.append(f"**dim_date**: {' '.join(str(date['justification']).split())}")
    return ModelPlan(
        facts=facts,
        dimensions=dimensions,
        date_dimension=bool(date.get("required")),
        rationale=f"{label(('Processo de negócio', 'Business process'))}: {raw.get('business_process', '–')}.",
        assumptions=notes,
    )


def readable_item(category: str, item: tuple) -> str:
    """Item key of the evaluation (source table and column, answer-key dimension id) in plain text."""
    def name(value: str) -> str:
        if value.startswith("extra:"):
            parts = value.split(":")
            return f"{parts[1]} (via {parts[2]})" if len(parts) > 2 else parts[1]
        return value
    if category in ("fatos", "dimensoes"):
        return name(item[0])
    if category == "ligacoes":
        return f"{name(item[0])} → {name(item[1])}"
    fact, column = name(item[0]), item[1]
    if column.startswith(f"{fact}."):
        return column
    return f"{column} ({label(('no fato', 'in fact'))} {fact})"


def answer_key_section(result: dict[str, Any], scenario: str) -> None:
    """Item-by-item comparison of the rules and the final plan with the scenario's answer key."""
    items = result["scores"]["items"]
    cols = tr("key_cols")
    yes, extra, missing, no = tr("key_marks")
    st.caption(tr("key_caption").format(scenario=scenario))
    only_diff = st.toggle(tr("key_only_diff"), value=False)
    rows = []
    for key, category in SCORE_KEYS.items():
        expected, rules, final = items["key"][category], items["rules"][category], items["final"][category]
        for item in sorted(expected | rules | final, key=lambda t: readable_item(category, t)):
            if only_diff and (item in rules) == (item in final):
                continue
            def mark(present: bool) -> str:
                if item in expected:
                    return yes if present else missing
                return extra if present else no
            rows.append({cols[0]: tr(key), cols[1]: readable_item(category, item), cols[2]: yes if item in expected else no, cols[3]: mark(item in rules), cols[4]: mark(item in final)})
    if not rows:
        return
    def colour(value: str) -> str:
        if value in (extra, missing):
            return "background-color: #fde2e1; color: #a61b1b"
        if value == yes:
            return "background-color: #e3f4e6; color: #19692c"
        return "color: #8a8f98"
    styled = pd.DataFrame(rows).style.map(colour, subset=[cols[3], cols[4]])
    st.dataframe(styled, hide_index=True, width="stretch", height=min(38 + 35 * len(rows), 460))


def plan_items(plan: ModelPlan) -> dict[str, set[str]]:
    """Plan elements identified by source table and column, as in the evaluation."""
    dims = {d.name: d for d in plan.dimensions if not is_date_dimension(d.name, d.source_table)}
    fact_tables = {f.source_table for f in plan.facts}

    def dim_id(name: str) -> str:
        # A dimension of its own table is that table; one derived from columns of a
        # fact table (payment type, order status) is the table plus its key column.
        d = dims.get(name)
        if d is None:
            return name
        if d.source_table in fact_tables or not d.source_table:
            columns = sorted(d.columns)
            key = d.natural_key or (columns[0] + (f" +{len(columns) - 1}" if len(columns) > 1 else "") if columns else "?")
            return f"{d.source_table or '?'}.{key}"
        return d.source_table

    items: dict[str, set[str]] = {k: set() for k in ("facts", "dimensions", "measures", "links", "dates", "degenerate", "additivity")}
    for name in dims:
        items["dimensions"].add(dim_id(name))
    for f in plan.facts:
        t = f.source_table
        items["facts"].add(t)
        items["measures"] |= {f"{t}.{m}" for m in f.measures}
        items["links"] |= {f"{t}.{r.source_column} → {dim_id(r.dimension)}" for r in f.dimensions}
        items["dates"] |= {f"{t}.{c}" for c in f.date_columns}
        items["degenerate"] |= {f"{t}.{c}" for c in f.degenerate_dimensions}
        items["additivity"] |= {f"{t}.{m}|{a}" for m, a in f.measure_additivity.items() if m in f.measures}
    return items


def changes_table(rules: ModelPlan, proposal: ModelPlan) -> list[dict[str, Any]]:
    """One row per item the AI added or removed, grouped by element."""
    before, after = plan_items(rules), plan_items(proposal)
    rows = []
    old = dict(item.split("|") for item in before.pop("additivity"))
    new = dict(item.split("|") for item in after.pop("additivity"))
    for key in before:
        for sign, items in (("+", sorted(after[key] - before[key])), ("−", sorted(before[key] - after[key]))):
            for item in items:
                rows.append(
                    {
                        label(("elemento", "element")): tr(key),
                        label(("mudança", "change")): f"{sign} {tr('added') if sign == '+' else tr('removed')}",
                        "item": item,
                    }
                )
    for measure in sorted(set(old) & set(new)):
        if old[measure] != new[measure]:
            rows.append(
                {
                    label(("elemento", "element")): tr("additivity"),
                    label(("mudança", "change")): label(("≠ Reclassificou", "≠ Reclassified")),
                    "item": f"{measure}: {label(ADDITIVITY[old[measure]])} → {label(ADDITIVITY[new[measure]])}",
                }
            )
    return rows


def model_tab(ctx: dict[str, Any], options: dict[str, Any]) -> None:
    if options["mode"] == 1 and not ctx["scenario"]:
        st.info(label(("A resposta salva só existe para os cenários de demonstração.", "Saved answers exist only for the demo scenarios.")))
    if options["mode"] and ctx["scenario"]:
        scenario_stats_table(ctx["scenario"])
    if st.button(tr("generate"), type="primary"):
        with st.spinner(tr("generating")):
            st.session_state["result"] = build_model(ctx, options)
        st.session_state.pop("execution", None)
    result = st.session_state.get("result")
    if not result:
        return

    proposal, status = result["proposal"], result["status"]
    model_name = proposal.ai_model if proposal else ""
    message = tr(f"status_{status}").format(model=model_name)
    {"ai": st.success, "rules": st.info, "guard": st.warning, "unguarded": st.error, "failed": st.warning, "nokey": st.warning}[status](message)
    if result["ai_error"]:
        st.caption(result["ai_error"])
    if result["errors"]:
        with st.expander(tr("guard_errors"), expanded=status == "guard"):
            st.dataframe(result["errors"], hide_index=True, width="stretch")

    final = result["final"]
    key_plan = reference_plan(ctx["scenario"]) if ctx["scenario"] else None
    plan_view(ctx, result, key_plan)

    st.divider()
    st.markdown(f"### {tr('compare_title')}")
    scores = result.get("scores") if proposal and final is proposal else None
    metric_cards(result, scores)

    tabs = []
    if scores:
        tabs.append(("key", tr("tab_key")))
    if proposal:
        tabs.append(("changes", tr("tab_changes")))
    if result.get("messages"):
        kind = tr("prompt_guided") if result["guidance"] else tr("prompt_base")
        tabs.append(("prompt", f"{tr('prompt_title')} ({kind})"))
    for (kind, _), tab in zip(tabs, st.tabs([name for _, name in tabs]) if tabs else []):
        with tab:
            if kind == "key":
                answer_key_section(result, ctx["scenario"])
            elif kind == "changes":
                st.caption(tr("changes_caption"))
                changes = changes_table(result["rules"], proposal)
                if changes:
                    st.dataframe(changes, hide_index=True, width="stretch", height=min(38 + 35 * len(changes), 420))
                else:
                    st.info(label(("A IA manteve o plano das regras.", "The AI kept the rule-based plan.")))
                if proposal.ai_prompt_tokens:
                    st.caption(f"{tr('tokens')}: {proposal.ai_prompt_tokens} + {proposal.ai_completion_tokens or 0}. ID: {proposal.ai_response_id or '-'}")
            else:
                prompt_section(result["messages"], result["guidance"])


def plan_view(ctx: dict[str, Any], result: dict[str, Any], key_plan: ModelPlan | None) -> None:
    """The main output: the chosen plan as a star schema, fact cards, ER diagram and rationale."""
    final, proposal = result["final"], result["proposal"]
    st.markdown(f"### {tr('plan_title')}")
    choices = {tr("plan_final"): final, tr("plan_rules"): result["rules"]}
    if proposal and proposal is not final:
        choices[tr("plan_ai")] = proposal
    if key_plan is not None:
        choices[tr("plan_key")] = key_plan
    shown = choices[st.radio(tr("view_plan"), list(choices), horizontal=True, label_visibility="collapsed")]
    is_key = shown is key_plan
    if is_key:
        st.caption(tr("key_plan_caption").format(scenario=ctx["scenario"]))

    st.markdown(f"**{tr('star')}**")
    mermaid(star_diagram(shown), height=max(280, 58 * (len(shown.dimensions) + 1) + 20))
    columns = st.columns(2)
    for i, fact in enumerate(shown.facts):
        with columns[i % 2]:
            fact_card(fact, shown)
    # A toggle, not an expander: Mermaid cannot measure a diagram inside a collapsed
    # expander and draws "Syntax error in text" instead of the ER diagram.
    # The answer key has no generated SQL, so it has no ER diagram of keys.
    if not is_key and st.toggle(tr("er")):
        st.caption(tr("er_caption"))
        mermaid(build_mermaid_diagram(shown, ctx["profile"]), height=900)
    with st.expander(tr("rationale")):
        st.write(shown.rationale or "–")
        for line in shown.assumptions + shown.unresolved_questions:
            st.markdown(f"- {line}")


def metric_cards(result: dict[str, Any], scores: dict[str, Any] | None) -> None:
    final, proposal = result["final"], result["proposal"]
    items = plan_items(final)
    rule_items = plan_items(result["rules"])
    cols = st.columns(6)
    for col, key in zip(cols, ("facts", "dimensions", "measures", "links", "dates", "degenerate")):
        help_text = label(TEXT["metric_help"][key])
        delta, color = None, "off"
        if scores:
            before, after = scores["rules"][SCORE_KEYS[key]]["f1"], scores["final"][SCORE_KEYS[key]]["f1"]
            diff = round(after - before, 2)
            delta = f"{'+' if diff > 0 else ''}{num(diff)} F1" if diff else None
            color = "normal"
            help_text += " " + tr("metric_scored").format(rules=num(before), plan=num(after), count=len(rule_items[key]))
        elif proposal and final is proposal:
            count = len(items[key]) - len(rule_items[key])
            delta = f"{count:+d} vs. {tr('rules').lower()}" if count else None
            help_text += " " + tr("metric_neutral")
        col.metric(tr(key), len(items[key]), delta=delta, delta_color=color, help=help_text)
    if scores:
        st.caption(tr("metrics_caption_scored").format(rules=num(scores["rules"]["f1_medio"]), plan=num(scores["final"]["f1_medio"])))
    elif proposal and final is proposal:
        st.caption(tr("metrics_caption_neutral"))


def prompt_section(messages: list[dict[str, str]], guidance: bool) -> None:
    st.caption(tr("prompt_caption"))
    st.markdown(f"**{tr('prompt_system')}**")
    st.code(SYSTEM_PROMPT_BASE, language="text", wrap_lines=True)
    if guidance:
        st.markdown(f"**{tr('prompt_guidance')}**")
        st.code(MODELLING_GUIDANCE, language="text", wrap_lines=True)
    # The two parts above are exactly what build_messages joins (checked here, not assumed).
    assert messages[0]["content"] == SYSTEM_PROMPT_BASE + (" " + MODELLING_GUIDANCE if guidance else "")
    st.markdown(f"**{tr('prompt_user')}**")
    st.code(json.dumps(json.loads(messages[1]["content"]), indent=2, ensure_ascii=False), language="json", height=420)


def fact_card(fact, plan: ModelPlan) -> None:
    with st.container(border=True):
        st.markdown(f"**{fact.name}** ({tr('source')}: `{fact.source_table}`)")
        st.caption(f"{tr('grain')}: {fact.grain}")
        if fact.measures:
            st.dataframe(
                [
                    {
                        tr("measures"): m,
                        tr("additivity"): label(ADDITIVITY.get(fact.measure_additivity.get(m, ""), ("–", "–"))),
                    }
                    for m in fact.measures
                ],
                hide_index=True,
                width="stretch",
            )
        lines = []
        if fact.dimensions:
            lines.append(f"**{tr('links')}:** " + ", ".join(f"`{r.source_column}` → {r.dimension}" for r in fact.dimensions))
        if fact.date_columns:
            lines.append(f"**{tr('dates')}:** " + ", ".join(f"`{c}`" for c in fact.date_columns))
        if fact.degenerate_dimensions:
            lines.append(f"**{tr('degenerate')}:** " + ", ".join(f"`{c}`" for c in fact.degenerate_dimensions))
        st.markdown("  \n".join(lines) or "–")


def _safe(text: str) -> str:
    return text.replace('"', "'").replace("<", "(").replace(">", ")")


def star_diagram(plan: ModelPlan) -> str:
    """Star schema overview: facts with measures and dates, dimensions with their keys."""
    lines = [
        "flowchart LR",
        "classDef fact fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#1f2937",
        "classDef dim fill:#dbeafe,stroke:#1d4ed8,color:#0f172a",
        "classDef date fill:#dcfce7,stroke:#15803d,color:#052e16",
    ]
    dims = {d.name: d for d in plan.dimensions}
    for fact in plan.facts:
        measures = ", ".join(fact.measures[:3]) + (f" +{len(fact.measures) - 3}" if len(fact.measures) > 3 else "")
        lines.append(f'{fact.name}["<b>{fact.name}</b><br/>{_safe(measures or "–")}"]:::fact')
        for name in sorted({r.dimension for r in fact.dimensions}):
            d = dims.get(name)
            key = d.natural_key if d and d.natural_key else (", ".join(d.columns[:2]) if d else "?")
            lines.append(f'{name}["{name}<br/><i>{_safe(key or "")}</i>"]:::dim')
            lines.append(f"{name} --- {fact.name}")
        if plan.date_dimension and fact.date_columns:
            lines.append('dim_date["dim_date"]:::date')
            lines.append(f'dim_date -. "{_safe(", ".join(fact.date_columns))}" .- {fact.name}')
    for d in plan.dimensions:
        if not any(r.dimension == d.name for f in plan.facts for r in f.dimensions):
            lines.append(f'{d.name}["{d.name}<br/><i>{_safe(d.natural_key or "")}</i>"]:::dim')
    return "\n".join(lines)


def mermaid(code: str, height: int) -> None:
    components.html(
        f"""
        <div class="mermaid">{html.escape(code)}</div>
        <script type="module">
          import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.esm.min.mjs";
          mermaid.initialize({{ startOnLoad: true, securityLevel: "loose", theme: "neutral",
                                themeVariables: {{ fontSize: "13px" }},
                                flowchart: {{ htmlLabels: true, useMaxWidth: false, nodeSpacing: 14, rankSpacing: 140 }},
                                er: {{ useMaxWidth: false }} }});
        </script>
        """,
        height=height,
        scrolling=True,
    )


# --------------------------------------------------------------------------- step 4: validation


def validation_tab(ctx: dict[str, Any]) -> None:
    result = st.session_state.get("result")
    if not result:
        st.info(tr("need_model"))
        return
    final, bundle = result["final"], result["bundle"]
    st.markdown(f"**{tr('plan_checks')}**")
    issues = plan_checks(final, ctx["profile"]) + date_link_checks(final, bundle)
    if issues:
        st.dataframe(issues, hide_index=True, width="stretch")
    else:
        st.success(tr("no_issues"))

    st.caption(tr("run_help"))
    if st.button(tr("run"), type="primary"):
        with st.spinner("DuckDB..."):
            st.session_state["execution"] = execute_bundle(bundle, ctx["conn"])
    execution = st.session_state.get("execution")
    if not execution:
        return
    cols = st.columns(4)
    cols[0].metric(tr("models_ok"), f"{execution['modelos_ok']}/{execution['modelos_total']}")
    cols[1].metric(tr("tests_ok"), f"{execution['testes_ok']}/{execution['testes_total']}")
    cols[2].metric(tr("fanout"), len(execution["fanout"]))
    cols[3].metric(tr("exec_errors"), len(execution["erros_execucao"]))
    clean = (
        execution["modelos_ok"] == execution["modelos_total"]
        and execution["testes_ok"] == execution["testes_total"]
        and not execution["fanout"]
    )
    if clean:
        st.success(tr("all_ok"))
    if execution["erros_execucao"]:
        st.markdown(f"**{tr('exec_errors')}**")
        st.dataframe([{"modelo": k, "erro": v} for k, v in execution["erros_execucao"].items()], hide_index=True, width="stretch")
    if execution["testes_falhos"]:
        st.markdown(f"**{tr('failed_tests')}**")
        st.dataframe(execution["testes_falhos"], hide_index=True, width="stretch")
    if execution["fanout"]:
        st.dataframe(execution["fanout"], hide_index=True, width="stretch")


# --------------------------------------------------------------------------- step 5: dbt project


def dbt_tab() -> None:
    result = st.session_state.get("result")
    if not result:
        st.info(tr("need_model"))
        return
    files = result["bundle"].files
    st.download_button(tr("download"), data=result["zip"], file_name="dw_ai_dbt_project.zip", mime="application/zip", type="primary")
    left, right = st.columns([1, 2])
    with left:
        st.dataframe(
            [{tr("file"): path, "bytes": len(content.encode("utf-8"))} for path, content in sorted(files.items())],
            hide_index=True,
            width="stretch",
            height=420,
        )
    with right:
        path = st.selectbox(tr("file"), sorted(files), index=sorted(files).index(next((p for p in sorted(files) if "/marts/fct_" in p), sorted(files)[0])))
        language = "sql" if path.endswith(".sql") else ("yaml" if path.endswith((".yml", ".yaml")) else None)
        st.code(files[path], language=language)


# --------------------------------------------------------------------------- page


STYLE = """
<style>
.steps { display:flex; flex-wrap:wrap; align-items:center; gap:.35rem; margin:.2rem 0 1rem; }
.step { padding:.25rem .7rem; border-radius:999px; font-size:.85rem; font-weight:600; }
.step.done { background:#1d4ed8; color:#fff; }
.step.todo { background:#e5e7eb; color:#6b7280; }
.arrow { color:#9ca3af; }
div[data-testid="stMetricValue"] { font-size:1.6rem; }
</style>
"""


def main() -> None:
    st.set_page_config(page_title="DW-AI", page_icon="🧊", layout="wide")
    st.markdown(STYLE, unsafe_allow_html=True)
    options = sidebar()
    st.title("DW-AI")
    st.caption(tr("caption"))

    ctx = source_step(options)
    bar = st.empty()
    if ctx is None:
        with bar:
            step_bar([False] * 5)
        return

    names = tr("steps")[1:]
    profile_t, model_t, validation_t, dbt_t = st.tabs([f"{i + 2}. {n}" for i, n in enumerate(names)])
    with profile_t:
        profile_tab(ctx["profile"])
    with model_t:
        model_tab(ctx, options)
    with validation_t:
        validation_tab(ctx)
    with dbt_t:
        dbt_tab()
    # Drawn last so a click in this run (generate, execute) is already reflected.
    result = bool(st.session_state.get("result"))
    with bar:
        step_bar([True, True, result, bool(st.session_state.get("execution")), result])


if __name__ == "__main__":
    main()
