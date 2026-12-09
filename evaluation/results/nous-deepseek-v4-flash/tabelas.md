# Resultados da avaliação

Gerado em 2026-12-08T19:37:02+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.77 ± 0.14 | +0.10 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.50 ± 0.10 | +0.02 |
| varejo | datas | 0.67 | 0.86 ± 0.00 | +0.19 |
| varejo | degeneradas | 0.29 | 0.13 ± 0.30 | -0.15 |
| varejo | f1_medio | 0.78 | 0.82 ± 0.06 | +0.03 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.80 ± 0.09 | +0.05 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.84 ± 0.05 | -0.02 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.67 ± 0.22 | +0.67 |
| universidade | f1_medio | 0.90 | 0.91 ± 0.03 | +0.01 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.86 ± 0.09 | +0.03 |
| saude | medidas | 0.91 | 0.93 ± 0.03 | +0.02 |
| saude | ligacoes | 0.67 | 0.89 ± 0.06 | +0.23 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.65 ± 0.26 | +0.55 |
| saude | f1_medio | 0.85 | 0.92 ± 0.03 | +0.07 |
| adventureworks | fatos | 0.33 | 0.62 ± 0.16 | +0.29 |
| adventureworks | dimensoes | 0.78 | 0.89 ± 0.08 | +0.11 |
| adventureworks | medidas | 0.32 | 0.53 ± 0.09 | +0.21 |
| adventureworks | ligacoes | 0.36 | 0.31 ± 0.09 | -0.06 |
| adventureworks | datas | 0.00 | 0.09 ± 0.12 | +0.09 |
| adventureworks | degeneradas | 0.17 | 0.21 ± 0.06 | +0.05 |
| adventureworks | f1_medio | 0.45 | 0.59 ± 0.10 | +0.14 |
| olist | fatos | 1.00 | 0.89 ± 0.07 | -0.11 |
| olist | dimensoes | 0.67 | 0.68 ± 0.12 | +0.01 |
| olist | medidas | 0.91 | 1.00 ± 0.00 | +0.09 |
| olist | ligacoes | 0.00 | 0.40 ± 0.13 | +0.40 |
| olist | datas | 0.89 | 0.57 ± 0.21 | -0.32 |
| olist | degeneradas | 0.00 | 0.39 ± 0.15 | +0.39 |
| olist | f1_medio | 0.64 | 0.74 ± 0.08 | +0.10 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 23 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_2 | 18 | 15 | 10/43 | sim | 1.00 |
| varejo | ia_3 | 23 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_4 | 23 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_5 | 12 | 0 | 33/33 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 5 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_2 | 10 | 0 | 24/24 | sim | 1.00 |
| universidade | ia_3 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_4 | 6 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_5 | 6 | 20 | 6/18 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 42 | 3 | 85/85 | sim | 1.00 |
| saude | ia_2 | 16 | 0 | 57/57 | sim | 1.00 |
| saude | ia_3 | 16 | 0 | 63/63 | sim | 1.00 |
| saude | ia_4 | 21 | 0 | 75/75 | sim | 1.00 |
| saude | ia_5 | 24 | 0 | 61/61 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 51 | 8 | 35/51 | sim | 0.50 |
| adventureworks | ia_2 | 47 | 8 | 35/51 | sim | 0.50 |
| adventureworks | ia_3 | 43 | 3 | 45/46 | sim | 0.67 |
| adventureworks | ia_4 | 38 | 0 | 45/46 | sim | 0.67 |
| adventureworks | ia_5 | 49 | 27 | 10/35 | sim | 0.50 |
| olist | deterministico | 21 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 | 29 | 0 | 33/33 | sim | 1.00 |
| olist | ia_2 | 12 | 0 | 29/30 | sim | 1.00 |
| olist | ia_3 | 29 | 0 | 33/33 | sim | 1.00 |
| olist | ia_4 | 27 | 0 | 31/31 | sim | 1.00 |
| olist | ia_5 (falhou → det.) | 21 | 0 | 28/28 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 3 | 5 | não | 23 |
| varejo | ia_2 | 7 | 4 | sim | 21 |
| varejo | ia_3 | 3 | 5 | não | 23 |
| varejo | ia_4 | 3 | 5 | não | 23 |
| varejo | ia_5 | 12 | 3 | não | 12 |
| universidade | ia_1 | 6 | 2 | não | 5 |
| universidade | ia_2 | 2 | 3 | não | 10 |
| universidade | ia_3 | 7 | 2 | não | 4 |
| universidade | ia_4 | 6 | 3 | não | 6 |
| universidade | ia_5 | 5 | 2 | sim | 9 |
| saude | ia_1 | 16 | 9 | sim | 49 |
| saude | ia_2 | 35 | 2 | não | 16 |
| saude | ia_3 | 35 | 2 | não | 16 |
| saude | ia_4 | 34 | 6 | não | 21 |
| saude | ia_5 | 28 | 3 | não | 24 |
| adventureworks | ia_1 | 18 | 16 | sim | 53 |
| adventureworks | ia_2 | 18 | 12 | sim | 53 |
| adventureworks | ia_3 | 23 | 13 | sim | 53 |
| adventureworks | ia_4 | 24 | 9 | não | 38 |
| adventureworks | ia_5 | 19 | 15 | sim | 53 |
| olist | ia_1 | 7 | 15 | não | 29 |
| olist | ia_2 | 10 | 1 | não | 12 |
| olist | ia_3 | 7 | 15 | não | 29 |
| olist | ia_4 | 7 | 13 | não | 27 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
