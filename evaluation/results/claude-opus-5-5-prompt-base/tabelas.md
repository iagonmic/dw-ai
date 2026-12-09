# Resultados da avaliação

Gerado em 2026-12-08T19:37:33+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.68 ± 0.03 | +0.01 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.48 ± 0.01 | +0.01 |
| varejo | datas | 0.67 | 0.81 ± 0.06 | +0.15 |
| varejo | degeneradas | 0.29 | 0.39 ± 0.16 | +0.10 |
| varejo | f1_medio | 0.78 | 0.79 ± 0.01 | +0.00 |
| universidade | fatos | 1.00 | 0.67 ± 0.00 | -0.33 |
| universidade | dimensoes | 0.75 | 0.77 ± 0.05 | +0.02 |
| universidade | medidas | 1.00 | 0.87 ± 0.13 | -0.13 |
| universidade | ligacoes | 0.86 | 0.61 ± 0.03 | -0.24 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.56 ± 0.05 | +0.56 |
| universidade | f1_medio | 0.90 | 0.73 ± 0.03 | -0.17 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.84 ± 0.01 | +0.00 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.85 ± 0.00 | +0.18 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.70 ± 0.03 | +0.60 |
| saude | f1_medio | 0.85 | 0.90 ± 0.00 | +0.05 |
| adventureworks | fatos | 0.33 | 0.80 ± 0.00 | +0.47 |
| adventureworks | dimensoes | 0.78 | 0.95 ± 0.00 | +0.17 |
| adventureworks | medidas | 0.32 | 0.63 ± 0.00 | +0.31 |
| adventureworks | ligacoes | 0.36 | 0.40 ± 0.00 | +0.04 |
| adventureworks | datas | 0.00 | 0.22 ± 0.00 | +0.22 |
| adventureworks | degeneradas | 0.17 | 0.19 ± 0.01 | +0.02 |
| adventureworks | f1_medio | 0.45 | 0.69 ± 0.00 | +0.25 |
| olist | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| olist | dimensoes | 0.67 | 0.67 ± 0.00 | +0.00 |
| olist | medidas | 0.91 | 1.00 ± 0.00 | +0.09 |
| olist | ligacoes | 0.00 | 0.60 ± 0.00 | +0.60 |
| olist | datas | 0.89 | 0.89 ± 0.00 | +0.00 |
| olist | degeneradas | 0.00 | 0.76 ± 0.07 | +0.76 |
| olist | f1_medio | 0.64 | 0.82 ± 0.00 | +0.17 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 27 | 0 | 30/30 | sim | 1.00 |
| varejo | ia_2 | 23 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_3 | 21 | 0 | 24/24 | sim | 1.00 |
| varejo | ia_4 | 22 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_5 | 22 | 0 | 29/29 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 19 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_2 | 20 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_3 | 15 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_4 | 17 | 0 | 24/24 | sim | 0.50 |
| universidade | ia_5 | 15 | 0 | 28/28 | sim | 0.50 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 26 | 0 | 67/67 | sim | 1.00 |
| saude | ia_2 | 27 | 0 | 75/75 | sim | 1.00 |
| saude | ia_3 | 26 | 0 | 67/67 | sim | 1.00 |
| saude | ia_4 | 26 | 0 | 67/67 | sim | 1.00 |
| saude | ia_5 | 26 | 0 | 67/67 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 43 | 0 | 46/47 | sim | 0.67 |
| adventureworks | ia_2 | 42 | 0 | 46/47 | sim | 0.67 |
| adventureworks | ia_3 | 43 | 0 | 46/47 | sim | 0.67 |
| adventureworks | ia_4 | 41 | 0 | 46/47 | sim | 0.67 |
| adventureworks | ia_5 | 41 | 0 | 44/45 | sim | 0.67 |
| olist | deterministico | 21 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 | 12 | 0 | 34/34 | sim | 1.00 |
| olist | ia_2 | 14 | 0 | 34/34 | sim | 1.00 |
| olist | ia_3 | 12 | 0 | 34/34 | sim | 1.00 |
| olist | ia_4 | 14 | 0 | 32/32 | sim | 1.00 |
| olist | ia_5 | 14 | 0 | 34/34 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 1 | 7 | não | 27 |
| varejo | ia_2 | 3 | 5 | não | 23 |
| varejo | ia_3 | 6 | 6 | não | 21 |
| varejo | ia_4 | 5 | 6 | não | 22 |
| varejo | ia_5 | 5 | 6 | não | 22 |
| universidade | ia_1 | 7 | 17 | não | 19 |
| universidade | ia_2 | 7 | 18 | não | 20 |
| universidade | ia_3 | 7 | 13 | não | 15 |
| universidade | ia_4 | 7 | 15 | não | 17 |
| universidade | ia_5 | 7 | 13 | não | 15 |
| saude | ia_1 | 26 | 3 | não | 26 |
| saude | ia_2 | 26 | 4 | não | 27 |
| saude | ia_3 | 26 | 3 | não | 26 |
| saude | ia_4 | 26 | 3 | não | 26 |
| saude | ia_5 | 26 | 3 | não | 26 |
| adventureworks | ia_1 | 23 | 13 | não | 43 |
| adventureworks | ia_2 | 24 | 13 | não | 42 |
| adventureworks | ia_3 | 23 | 13 | não | 43 |
| adventureworks | ia_4 | 23 | 11 | não | 41 |
| adventureworks | ia_5 | 23 | 11 | não | 41 |
| olist | ia_1 | 14 | 5 | não | 12 |
| olist | ia_2 | 12 | 5 | não | 14 |
| olist | ia_3 | 14 | 5 | não | 12 |
| olist | ia_4 | 12 | 5 | não | 14 |
| olist | ia_5 | 12 | 5 | não | 14 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
