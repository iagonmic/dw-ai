# Resultados da avaliação

Gerado em 2026-12-08T19:36:46+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.77 ± 0.09 | +0.10 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.55 ± 0.06 | +0.08 |
| varejo | datas | 0.67 | 0.86 ± 0.00 | +0.19 |
| varejo | degeneradas | 0.29 | 0.52 ± 0.04 | +0.23 |
| varejo | f1_medio | 0.78 | 0.83 ± 0.04 | +0.05 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.84 ± 0.05 | +0.09 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.84 ± 0.05 | -0.02 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.60 ± 0.32 | +0.60 |
| universidade | f1_medio | 0.90 | 0.92 ± 0.02 | +0.02 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.74 ± 0.09 | -0.10 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.81 ± 0.06 | +0.15 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.66 ± 0.26 | +0.56 |
| saude | f1_medio | 0.85 | 0.86 ± 0.03 | +0.01 |
| adventureworks | fatos | 0.33 | 0.80 ± 0.00 | +0.47 |
| adventureworks | dimensoes | 0.78 | 0.73 ± 0.15 | -0.05 |
| adventureworks | medidas | 0.32 | 0.63 ± 0.00 | +0.31 |
| adventureworks | ligacoes | 0.36 | 0.41 ± 0.03 | +0.04 |
| adventureworks | datas | 0.00 | 0.25 ± 0.00 | +0.25 |
| adventureworks | degeneradas | 0.17 | 0.31 ± 0.03 | +0.14 |
| adventureworks | f1_medio | 0.45 | 0.64 ± 0.03 | +0.19 |
| olist | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| olist | dimensoes | 0.67 | 0.89 ± 0.00 | +0.22 |
| olist | medidas | 0.91 | 0.96 ± 0.06 | +0.05 |
| olist | ligacoes | 0.00 | 0.67 ± 0.00 | +0.67 |
| olist | datas | 0.89 | 0.89 ± 0.00 | +0.00 |
| olist | degeneradas | 0.00 | 0.67 ± 0.03 | +0.67 |
| olist | f1_medio | 0.64 | 0.88 ± 0.02 | +0.23 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 21 | 0 | 45/45 | sim | 1.00 |
| varejo | ia_2 | 19 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_3 | 16 | 0 | 25/25 | sim | 1.00 |
| varejo | ia_4 | 17 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_5 | 14 | 0 | 29/29 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 7 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_2 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 9 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_4 | 4 | 0 | 16/16 | sim | 1.00 |
| universidade | ia_5 | 7 | 0 | 18/18 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 37 | 0 | 75/75 | sim | 1.00 |
| saude | ia_2 | 23 | 0 | 55/55 | sim | 1.00 |
| saude | ia_3 | 44 | 0 | 87/87 | sim | 1.00 |
| saude | ia_4 | 15 | 0 | 47/47 | sim | 1.00 |
| saude | ia_5 | 22 | 0 | 59/59 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 37 | 0 | 37/38 | sim | 0.67 |
| adventureworks | ia_2 | 33 | 0 | 38/38 | sim | 0.67 |
| adventureworks | ia_3 | 37 | 0 | 34/34 | sim | 0.67 |
| adventureworks | ia_4 | 37 | 0 | 34/34 | sim | 0.67 |
| adventureworks | ia_5 | 35 | 0 | 49/50 | sim | 0.67 |
| olist | deterministico | 21 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 | 11 | 0 | 36/36 | sim | 1.00 |
| olist | ia_2 | 13 | 0 | 38/38 | sim | 1.00 |
| olist | ia_3 | 12 | 0 | 38/38 | sim | 1.00 |
| olist | ia_4 | 12 | 0 | 38/38 | sim | 1.00 |
| olist | ia_5 | 14 | 0 | 38/38 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 8 | 8 | não | 21 |
| varejo | ia_2 | 10 | 8 | não | 19 |
| varejo | ia_3 | 5 | 0 | não | 16 |
| varejo | ia_4 | 10 | 6 | não | 17 |
| varejo | ia_5 | 8 | 1 | não | 14 |
| universidade | ia_1 | 6 | 4 | não | 7 |
| universidade | ia_2 | 7 | 2 | não | 4 |
| universidade | ia_3 | 2 | 2 | não | 9 |
| universidade | ia_4 | 7 | 2 | não | 4 |
| universidade | ia_5 | 2 | 0 | não | 7 |
| saude | ia_1 | 21 | 9 | não | 37 |
| saude | ia_2 | 34 | 8 | não | 23 |
| saude | ia_3 | 20 | 15 | não | 44 |
| saude | ia_4 | 37 | 3 | não | 15 |
| saude | ia_5 | 31 | 4 | não | 22 |
| adventureworks | ia_1 | 25 | 9 | não | 37 |
| adventureworks | ia_2 | 25 | 5 | não | 33 |
| adventureworks | ia_3 | 24 | 8 | não | 37 |
| adventureworks | ia_4 | 24 | 8 | não | 37 |
| adventureworks | ia_5 | 27 | 9 | não | 35 |
| olist | ia_1 | 13 | 3 | não | 11 |
| olist | ia_2 | 13 | 5 | não | 13 |
| olist | ia_3 | 13 | 4 | não | 12 |
| olist | ia_4 | 13 | 4 | não | 12 |
| olist | ia_5 | 13 | 6 | não | 14 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
