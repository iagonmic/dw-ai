# Resultados da avaliação

Gerado em 2026-12-08T12:51:23+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.89 ± 0.10 | +0.23 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.65 ± 0.08 | +0.18 |
| varejo | datas | 0.67 | 0.86 ± 0.00 | +0.19 |
| varejo | degeneradas | 0.29 | 0.52 ± 0.07 | +0.23 |
| varejo | f1_medio | 0.78 | 0.89 ± 0.04 | +0.10 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.86 ± 0.01 | +0.11 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.82 ± 0.09 | -0.04 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.44 ± 0.25 | +0.44 |
| universidade | f1_medio | 0.90 | 0.92 ± 0.02 | +0.02 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.85 ± 0.14 | +0.02 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.88 ± 0.08 | +0.21 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.47 ± 0.25 | +0.36 |
| saude | f1_medio | 0.85 | 0.91 ± 0.05 | +0.06 |
| adventureworks | fatos | 0.33 | 0.80 ± 0.00 | +0.47 |
| adventureworks | dimensoes | 0.78 | 0.75 ± 0.13 | -0.02 |
| adventureworks | medidas | 0.32 | 0.63 ± 0.00 | +0.31 |
| adventureworks | ligacoes | 0.36 | 0.39 ± 0.04 | +0.02 |
| adventureworks | datas | 0.00 | 0.25 ± 0.00 | +0.25 |
| adventureworks | degeneradas | 0.17 | 0.27 ± 0.07 | +0.10 |
| adventureworks | f1_medio | 0.45 | 0.64 ± 0.03 | +0.19 |
| olist | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| olist | dimensoes | 0.67 | 0.84 ± 0.06 | +0.18 |
| olist | medidas | 0.91 | 0.84 ± 0.06 | -0.06 |
| olist | ligacoes | 0.00 | 0.64 ± 0.04 | +0.64 |
| olist | datas | 0.89 | 0.89 ± 0.00 | +0.00 |
| olist | degeneradas | 0.00 | 0.77 ± 0.00 | +0.77 |
| olist | f1_medio | 0.64 | 0.83 ± 0.01 | +0.19 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 9 | 0 | 37/37 | sim | 1.00 |
| varejo | ia_2 | 15 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_3 | 17 | 0 | 41/41 | sim | 1.00 |
| varejo | ia_4 | 13 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_5 | 9 | 0 | 37/37 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_2 | 7 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 7 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_4 | 8 | 5 | 10/26 | sim | 1.00 |
| universidade | ia_5 | 7 | 0 | 18/18 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 33 | 0 | 59/59 | sim | 1.00 |
| saude | ia_2 | 45 | 2 | 56/89 | sim | 1.00 |
| saude | ia_3 | 37 | 0 | 75/75 | sim | 1.00 |
| saude | ia_4 | 13 | 0 | 61/61 | sim | 1.00 |
| saude | ia_5 | 29 | 0 | 61/61 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 37 | 0 | 45/46 | sim | 0.67 |
| adventureworks | ia_2 | 36 | 0 | 34/34 | sim | 0.67 |
| adventureworks | ia_3 | 37 | 0 | 49/50 | sim | 0.67 |
| adventureworks | ia_4 | 36 | 0 | 49/50 | sim | 0.67 |
| adventureworks | ia_5 | 43 | 0 | 38/38 | sim | 0.67 |
| olist | deterministico | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 | 13 | 3 | 33/42 | sim | 1.00 |
| olist | ia_2 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_3 | 12 | 2 | 27/38 | sim | 1.00 |
| olist | ia_4 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_5 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 12 | 0 | não | 9 |
| varejo | ia_2 | 8 | 2 | não | 15 |
| varejo | ia_3 | 10 | 6 | não | 17 |
| varejo | ia_4 | 8 | 0 | não | 13 |
| varejo | ia_5 | 12 | 0 | não | 9 |
| universidade | ia_1 | 7 | 2 | não | 4 |
| universidade | ia_2 | 2 | 0 | não | 7 |
| universidade | ia_3 | 2 | 0 | não | 7 |
| universidade | ia_4 | 4 | 3 | sim | 9 |
| universidade | ia_5 | 2 | 0 | não | 7 |
| saude | ia_1 | 19 | 3 | não | 33 |
| saude | ia_2 | 19 | 15 | sim | 49 |
| saude | ia_3 | 20 | 8 | não | 37 |
| saude | ia_4 | 39 | 3 | não | 13 |
| saude | ia_5 | 21 | 1 | não | 29 |
| adventureworks | ia_1 | 28 | 12 | não | 37 |
| adventureworks | ia_2 | 24 | 7 | não | 36 |
| adventureworks | ia_3 | 25 | 9 | não | 37 |
| adventureworks | ia_4 | 24 | 7 | não | 36 |
| adventureworks | ia_5 | 23 | 13 | não | 43 |
| olist | ia_1 | 13 | 7 | sim | 19 |
| olist | ia_3 | 13 | 6 | sim | 19 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
