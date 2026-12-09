# Resultados da avaliação

Gerado em 2026-12-08T19:36:54+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.72 ± 0.03 | +0.05 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.48 ± 0.03 | +0.01 |
| varejo | datas | 0.67 | 0.67 ± 0.00 | +0.00 |
| varejo | degeneradas | 0.29 | 0.43 ± 0.10 | +0.15 |
| varejo | f1_medio | 0.78 | 0.80 ± 0.01 | +0.01 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.86 ± 0.00 | +0.11 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.86 ± 0.00 | +0.00 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.77 ± 0.28 | +0.77 |
| universidade | f1_medio | 0.90 | 0.93 ± 0.00 | +0.03 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.91 ± 0.06 | +0.08 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.92 ± 0.06 | +0.25 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.47 ± 0.21 | +0.37 |
| saude | f1_medio | 0.85 | 0.94 ± 0.03 | +0.08 |
| adventureworks | fatos | 0.33 | 0.63 ± 0.15 | +0.30 |
| adventureworks | dimensoes | 0.78 | 0.86 ± 0.11 | +0.08 |
| adventureworks | medidas | 0.32 | 0.53 ± 0.10 | +0.21 |
| adventureworks | ligacoes | 0.36 | 0.34 ± 0.06 | -0.03 |
| adventureworks | datas | 0.00 | 0.15 ± 0.14 | +0.15 |
| adventureworks | degeneradas | 0.17 | 0.26 ± 0.02 | +0.09 |
| adventureworks | f1_medio | 0.45 | 0.59 ± 0.10 | +0.14 |
| olist | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| olist | dimensoes | 0.67 | 0.84 ± 0.05 | +0.18 |
| olist | medidas | 0.91 | 0.96 ± 0.06 | +0.05 |
| olist | ligacoes | 0.00 | 0.61 ± 0.03 | +0.61 |
| olist | datas | 0.89 | 0.89 ± 0.00 | +0.00 |
| olist | degeneradas | 0.00 | 0.68 ± 0.02 | +0.68 |
| olist | f1_medio | 0.64 | 0.85 ± 0.03 | +0.21 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 22 | 4 | 21/33 | sim | 1.00 |
| varejo | ia_2 | 27 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_3 | 18 | 0 | 27/27 | sim | 1.00 |
| varejo | ia_4 | 22 | 0 | 27/27 | sim | 1.00 |
| varejo | ia_5 | 24 | 0 | 27/27 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 2 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_2 | 7 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_4 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_5 | 4 | 0 | 18/18 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 28 | 0 | 61/61 | sim | 1.00 |
| saude | ia_2 | 33 | 0 | 51/51 | sim | 1.00 |
| saude | ia_3 | 35 | 0 | 55/55 | sim | 1.00 |
| saude | ia_4 | 36 | 0 | 55/55 | sim | 1.00 |
| saude | ia_5 | 20 | 0 | 61/61 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 53 | 0 | 57/60 | sim | 0.40 |
| adventureworks | ia_2 | 43 | 0 | 31/33 | sim | 0.50 |
| adventureworks | ia_3 | 36 | 0 | 44/44 | sim | 0.67 |
| adventureworks | ia_4 | 37 | 0 | 48/50 | sim | 0.67 |
| adventureworks | ia_5 | 41 | 0 | 37/39 | sim | 0.50 |
| olist | deterministico | 21 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 | 12 | 0 | 30/30 | sim | 1.00 |
| olist | ia_2 | 12 | 0 | 38/38 | sim | 1.00 |
| olist | ia_3 | 14 | 0 | 30/30 | sim | 1.00 |
| olist | ia_4 | 12 | 0 | 28/28 | sim | 1.00 |
| olist | ia_5 | 15 | 0 | 32/32 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 3 | 4 | sim | 21 |
| varejo | ia_2 | 1 | 7 | não | 27 |
| varejo | ia_3 | 3 | 0 | não | 18 |
| varejo | ia_4 | 5 | 6 | não | 22 |
| varejo | ia_5 | 5 | 8 | não | 24 |
| universidade | ia_1 | 7 | 0 | não | 2 |
| universidade | ia_2 | 2 | 0 | não | 7 |
| universidade | ia_3 | 7 | 2 | não | 4 |
| universidade | ia_4 | 7 | 2 | não | 4 |
| universidade | ia_5 | 7 | 2 | não | 4 |
| saude | ia_1 | 21 | 0 | não | 28 |
| saude | ia_2 | 16 | 0 | não | 33 |
| saude | ia_3 | 14 | 0 | não | 35 |
| saude | ia_4 | 13 | 0 | não | 36 |
| saude | ia_5 | 31 | 2 | não | 20 |
| adventureworks | ia_1 | 15 | 15 | não | 53 |
| adventureworks | ia_2 | 19 | 9 | não | 43 |
| adventureworks | ia_3 | 24 | 7 | não | 36 |
| adventureworks | ia_4 | 23 | 7 | não | 37 |
| adventureworks | ia_5 | 19 | 7 | não | 41 |
| olist | ia_1 | 12 | 3 | não | 12 |
| olist | ia_2 | 13 | 4 | não | 12 |
| olist | ia_3 | 12 | 5 | não | 14 |
| olist | ia_4 | 12 | 3 | não | 12 |
| olist | ia_5 | 11 | 5 | não | 15 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
