"""Combine the result folders of every model and prompt into one comparison table.

    uv run --frozen python -m evaluation.combine

Reads ``evaluation/results/<folder>/resumo.csv`` (no provider calls) and writes
``evaluation/results/comparativo.md``.
"""

from __future__ import annotations

import csv
import statistics
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
ARMS = [
    ("GPT-6 Luna", "base", "nous-gpt-6-luna-prompt-base"),
    ("GPT-6 Luna", "regras", "nous-gpt-6-luna"),
    ("DeepSeek V4 Flash", "base", "nous-deepseek-v4-flash-prompt-base"),
    ("DeepSeek V4 Flash", "regras", "nous-deepseek-v4-flash"),
    ("Claude Opus 5.5 (teto)", "base", "claude-opus-5-5-prompt-base"),
    ("Claude Opus 5.5 (teto)", "regras", "claude-opus-5-5"),
]
SCENARIOS = ("varejo", "universidade", "saude", "adventureworks", "olist")


def _mean_sd(values: list[float], digits: int = 2) -> str:
    if not values:
        return "–"
    sd = statistics.stdev(values) if len(values) > 1 else 0.0
    return f"{statistics.mean(values):.{digits}f} ± {sd:.{digits}f}"


def main() -> None:
    out = [
        "# Comparativo: determinístico × IA (3 modelos × 2 prompts)",
        "",
        "Média ± desvio das execuções válidas (5 por braço). 'Quebra' = planos que gerariam projeto dbt com erro",
        "(a trava os troca pelo determinístico). Melhora/piora = itens que a IA pôs ou tirou em relação ao",
        "determinístico, aproximando ou afastando do gabarito.",
        "",
    ]
    for scenario in SCENARIOS:
        out += [
            f"## {scenario}",
            "",
            "| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |",
            "|---|---|---|---|---|---|---|---|",
        ]
        det_written = False
        for model, prompt, folder in ARMS:
            path = RESULTS / folder / "resumo.csv"
            if not path.exists():
                continue
            rows = [r for r in csv.DictReader(path.open(encoding="utf-8")) if r["cenario"] == scenario]
            if not rows:  # scenario not run for this arm yet
                continue
            if not det_written:
                det = next(r for r in rows if r["execucao"] == "deterministico")
                out.append(f"| determinístico | – | – | {float(det['f1_medio']):.2f} | {det['correcoes']} | – | – | 0 |")
                det_written = True
            runs = [r for r in rows if r["execucao"] != "deterministico"]
            valid = [r for r in runs if r["ia_falhou"] == "0"]
            out.append(
                f"| {model} | {prompt} | {len(valid)}/{len(runs)} | "
                f"{_mean_sd([float(r['f1_medio']) for r in valid])} | "
                f"{_mean_sd([float(r['correcoes']) for r in valid], 1)} | "
                f"{sum(int(r['ia_melhora']) for r in valid)} | {sum(int(r['ia_piora']) for r in valid)} | "
                f"{sum(int(r['erros_bloqueantes']) > 0 for r in valid)} |"
            )
        out.append("")
    (RESULTS / "comparativo.md").write_text("\n".join(out), encoding="utf-8")
    print(f"Escrito em {(RESULTS / 'comparativo.md').relative_to(RESULTS.parents[1])}")


if __name__ == "__main__":
    main()
