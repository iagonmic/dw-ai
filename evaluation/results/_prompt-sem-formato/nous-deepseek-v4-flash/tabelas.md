# Resultados da avaliação

Gerado em 2026-12-08T12:51:23+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.67 ± 0.00 | +0.00 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.47 ± 0.01 | -0.01 |
| varejo | datas | 0.67 | 0.86 ± 0.00 | +0.19 |
| varejo | degeneradas | 0.29 | 0.23 ± 0.13 | -0.06 |
| varejo | f1_medio | 0.78 | 0.78 ± 0.00 | -0.00 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.82 ± 0.07 | +0.07 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.82 ± 0.09 | -0.04 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.46 ± 0.42 | +0.46 |
| universidade | f1_medio | 0.90 | 0.91 ± 0.02 | +0.01 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.81 ± 0.13 | -0.02 |
| saude | medidas | 0.91 | 0.96 ± 0.03 | +0.05 |
| saude | ligacoes | 0.67 | 0.83 ± 0.10 | +0.16 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.51 ± 0.25 | +0.41 |
| saude | f1_medio | 0.85 | 0.90 ± 0.06 | +0.05 |
| adventureworks | fatos | 0.33 | 0.68 ± 0.16 | +0.35 |
| adventureworks | dimensoes | 0.78 | 0.89 ± 0.04 | +0.12 |
| adventureworks | medidas | 0.32 | 0.57 ± 0.09 | +0.25 |
| adventureworks | ligacoes | 0.36 | 0.35 ± 0.06 | -0.01 |
| adventureworks | datas | 0.00 | 0.12 ± 0.11 | +0.12 |
| adventureworks | degeneradas | 0.17 | 0.22 ± 0.01 | +0.05 |
| adventureworks | f1_medio | 0.45 | 0.62 ± 0.08 | +0.17 |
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
| varejo | ia_1 | 22 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_2 | 19 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_3 | 19 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_4 | 19 | 0 | 29/29 | sim | 1.00 |
| varejo | ia_5 | 19 | 0 | 29/29 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 5 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_2 | 5 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 10 | 6 | 10/26 | sim | 1.00 |
| universidade | ia_4 | 6 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_5 | 9 | 0 | 20/20 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 53 | 0 | 81/81 | sim | 1.00 |
| saude | ia_2 | 31 | 0 | 67/67 | sim | 1.00 |
| saude | ia_3 | 15 | 0 | 57/57 | sim | 1.00 |
| saude | ia_4 | 29 | 0 | 73/73 | sim | 1.00 |
| saude | ia_5 | 32 | 0 | 73/73 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 42 | 3 | 45/46 | sim | 0.67 |
| adventureworks | ia_2 | 44 | 0 | 41/43 | sim | 0.50 |
| adventureworks | ia_3 | 44 | 7 | 33/42 | sim | 0.67 |
| adventureworks | ia_4 | 41 | 1 | 48/50 | sim | 0.67 |
| adventureworks | ia_5 | 47 | 3 | 41/43 | sim | 0.50 |
| olist | deterministico | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_2 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_3 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_4 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_5 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 3 | 4 | não | 22 |
| varejo | ia_2 | 2 | 0 | não | 19 |
| varejo | ia_3 | 2 | 0 | não | 19 |
| varejo | ia_4 | 2 | 0 | não | 19 |
| varejo | ia_5 | 2 | 0 | não | 19 |
| universidade | ia_1 | 6 | 2 | não | 5 |
| universidade | ia_2 | 6 | 2 | não | 5 |
| universidade | ia_3 | 2 | 3 | sim | 9 |
| universidade | ia_4 | 6 | 3 | não | 6 |
| universidade | ia_5 | 1 | 1 | não | 9 |
| saude | ia_1 | 6 | 10 | não | 53 |
| saude | ia_2 | 23 | 5 | não | 31 |
| saude | ia_3 | 38 | 4 | não | 15 |
| saude | ia_4 | 24 | 4 | não | 29 |
| saude | ia_5 | 22 | 5 | não | 32 |
| adventureworks | ia_1 | 24 | 13 | sim | 53 |
| adventureworks | ia_2 | 18 | 9 | não | 44 |
| adventureworks | ia_3 | 24 | 15 | sim | 53 |
| adventureworks | ia_4 | 23 | 11 | sim | 53 |
| adventureworks | ia_5 | 18 | 12 | sim | 53 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
