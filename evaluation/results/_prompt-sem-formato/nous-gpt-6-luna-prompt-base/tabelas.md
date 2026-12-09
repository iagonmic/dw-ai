# Resultados da avaliação

Gerado em 2026-12-08T12:56:32+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.73 ± 0.00 | +0.06 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.42 ± 0.00 | -0.05 |
| varejo | datas | 0.67 | 0.65 ± 0.09 | -0.01 |
| varejo | degeneradas | 0.29 | 0.41 ± 0.02 | +0.12 |
| varejo | f1_medio | 0.78 | 0.79 ± 0.00 | +0.00 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.86 ± 0.00 | +0.11 |
| universidade | medidas | 1.00 | 0.94 ± 0.08 | -0.06 |
| universidade | ligacoes | 0.86 | 0.86 ± 0.00 | +0.00 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.89 ± 0.06 | +0.89 |
| universidade | f1_medio | 0.90 | 0.91 ± 0.02 | +0.01 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.91 ± 0.01 | +0.08 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.87 ± 0.03 | +0.21 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.42 ± 0.19 | +0.32 |
| saude | f1_medio | 0.85 | 0.92 ± 0.01 | +0.07 |
| adventureworks | fatos | 0.33 | 0.69 ± 0.16 | +0.35 |
| adventureworks | dimensoes | 0.78 | 0.81 ± 0.02 | +0.03 |
| adventureworks | medidas | 0.32 | 0.53 ± 0.14 | +0.21 |
| adventureworks | ligacoes | 0.36 | 0.33 ± 0.03 | -0.03 |
| adventureworks | datas | 0.00 | 0.18 ± 0.00 | +0.18 |
| adventureworks | degeneradas | 0.17 | 0.22 ± 0.02 | +0.05 |
| adventureworks | f1_medio | 0.45 | 0.59 ± 0.07 | +0.14 |
| olist | fatos | 1.00 | – | – |
| olist | dimensoes | 0.67 | – | – |
| olist | medidas | 0.91 | – | – |
| olist | ligacoes | 0.00 | – | – |
| olist | datas | 0.89 | – | – |
| olist | degeneradas | 0.00 | – | – |
| olist | f1_medio | 0.64 | – | – |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 24 | 5 | 21/33 | sim | 1.00 |
| varejo | ia_2 | 24 | 5 | 21/33 | sim | 1.00 |
| varejo | ia_3 | 22 | 5 | 21/33 | sim | 1.00 |
| varejo | ia_4 | 23 | 5 | 21/33 | sim | 1.00 |
| varejo | ia_5 | 23 | 4 | 21/33 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_2 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 5 | 2 | 8/18 | sim | 1.00 |
| universidade | ia_4 | 5 | 2 | 8/18 | sim | 1.00 |
| universidade | ia_5 | 2 | 0 | 18/18 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 26 | 7 | 38/55 | sim | 1.00 |
| saude | ia_2 | 35 | 6 | 38/69 | sim | 1.00 |
| saude | ia_3 (falhou → det.) | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_4 | 37 | 5 | 34/51 | sim | 1.00 |
| saude | ia_5 | 36 | 2 | 55/55 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 (falhou → det.) | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_2 (falhou → det.) | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_3 (falhou → det.) | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_4 | 45 | 8 | 29/38 | sim | 0.67 |
| adventureworks | ia_5 | 55 | 9 | 34/46 | sim | 0.40 |
| olist | deterministico | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_2 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_3 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_4 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_5 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 3 | 6 | sim | 21 |
| varejo | ia_2 | 3 | 6 | sim | 21 |
| varejo | ia_3 | 4 | 5 | sim | 21 |
| varejo | ia_4 | 3 | 5 | sim | 21 |
| varejo | ia_5 | 3 | 5 | sim | 21 |
| universidade | ia_1 | 7 | 2 | não | 4 |
| universidade | ia_2 | 7 | 2 | não | 4 |
| universidade | ia_3 | 7 | 3 | sim | 9 |
| universidade | ia_4 | 7 | 3 | sim | 9 |
| universidade | ia_5 | 7 | 0 | não | 2 |
| saude | ia_1 | 25 | 2 | sim | 49 |
| saude | ia_2 | 14 | 0 | sim | 49 |
| saude | ia_4 | 12 | 0 | sim | 49 |
| saude | ia_5 | 13 | 0 | sim | 49 |
| adventureworks | ia_4 | 23 | 15 | sim | 53 |
| adventureworks | ia_5 | 17 | 19 | sim | 53 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
