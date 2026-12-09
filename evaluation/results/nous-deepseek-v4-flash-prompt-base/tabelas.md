# Resultados da avaliação

Gerado em 2026-12-08T19:37:11+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.67 ± 0.00 | +0.00 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.46 ± 0.02 | -0.01 |
| varejo | datas | 0.67 | 0.67 ± 0.00 | +0.00 |
| varejo | degeneradas | 0.29 | 0.21 ± 0.17 | -0.08 |
| varejo | f1_medio | 0.78 | 0.78 ± 0.00 | -0.00 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.77 ± 0.05 | +0.02 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.86 ± 0.00 | +0.00 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.91 ± 0.00 | +0.91 |
| universidade | f1_medio | 0.90 | 0.91 ± 0.01 | +0.01 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.88 ± 0.04 | +0.05 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.84 ± 0.16 | +0.17 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.57 ± 0.43 | +0.46 |
| saude | f1_medio | 0.85 | 0.91 ± 0.05 | +0.05 |
| adventureworks | fatos | 0.33 | 0.57 ± 0.15 | +0.24 |
| adventureworks | dimensoes | 0.78 | 0.88 ± 0.04 | +0.10 |
| adventureworks | medidas | 0.32 | 0.51 ± 0.08 | +0.19 |
| adventureworks | ligacoes | 0.36 | 0.30 ± 0.07 | -0.07 |
| adventureworks | datas | 0.00 | 0.05 ± 0.09 | +0.05 |
| adventureworks | degeneradas | 0.17 | 0.17 ± 0.08 | +0.01 |
| adventureworks | f1_medio | 0.45 | 0.57 ± 0.07 | +0.12 |
| olist | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| olist | dimensoes | 0.67 | 0.66 ± 0.06 | -0.01 |
| olist | medidas | 0.91 | 0.93 ± 0.04 | +0.02 |
| olist | ligacoes | 0.00 | 0.54 ± 0.08 | +0.54 |
| olist | datas | 0.89 | 0.89 ± 0.00 | +0.00 |
| olist | degeneradas | 0.00 | 0.45 ± 0.01 | +0.45 |
| olist | f1_medio | 0.64 | 0.78 ± 0.03 | +0.14 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 27 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_2 (falhou → det.) | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_3 | 25 | 0 | 33/33 | sim | 1.00 |
| varejo | ia_4 | 22 | 0 | 33/33 | sim | 1.00 |
| varejo | ia_5 | 25 | 0 | 31/31 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 4 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_2 | 3 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 4 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_4 | 4 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_5 | 4 | 0 | 18/18 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 18 | 0 | 55/55 | sim | 1.00 |
| saude | ia_2 | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_3 | 10 | 0 | 57/57 | sim | 1.00 |
| saude | ia_4 | 12 | 0 | 57/57 | sim | 1.00 |
| saude | ia_5 | 49 | 0 | 55/55 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 46 | 7 | 22/43 | sim | 0.67 |
| adventureworks | ia_2 | 42 | 0 | 43/45 | sim | 0.50 |
| adventureworks | ia_3 | 43 | 0 | 43/45 | sim | 0.50 |
| adventureworks | ia_4 (falhou → det.) | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_5 | 50 | 11 | 36/53 | sim | 0.50 |
| olist | deterministico | 21 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 | 21 | 0 | 40/40 | sim | 1.00 |
| olist | ia_2 | 17 | 0 | 32/32 | sim | 1.00 |
| olist | ia_3 | 21 | 0 | 40/40 | sim | 1.00 |
| olist | ia_4 | 16 | 0 | 29/30 | sim | 1.00 |
| olist | ia_5 | 17 | 0 | 32/32 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 0 | 6 | não | 27 |
| varejo | ia_3 | 1 | 5 | não | 25 |
| varejo | ia_4 | 0 | 1 | não | 22 |
| varejo | ia_5 | 2 | 6 | não | 25 |
| universidade | ia_1 | 6 | 1 | não | 4 |
| universidade | ia_2 | 6 | 0 | não | 3 |
| universidade | ia_3 | 6 | 1 | não | 4 |
| universidade | ia_4 | 6 | 1 | não | 4 |
| universidade | ia_5 | 6 | 1 | não | 4 |
| saude | ia_1 | 33 | 2 | não | 18 |
| saude | ia_2 | 0 | 0 | não | 49 |
| saude | ia_3 | 41 | 2 | não | 10 |
| saude | ia_4 | 41 | 4 | não | 12 |
| saude | ia_5 | 0 | 0 | não | 49 |
| adventureworks | ia_1 | 21 | 14 | sim | 53 |
| adventureworks | ia_2 | 16 | 5 | não | 42 |
| adventureworks | ia_3 | 15 | 5 | não | 43 |
| adventureworks | ia_5 | 15 | 12 | sim | 53 |
| olist | ia_1 | 9 | 9 | não | 21 |
| olist | ia_2 | 8 | 4 | não | 17 |
| olist | ia_3 | 8 | 8 | não | 21 |
| olist | ia_4 | 8 | 3 | não | 16 |
| olist | ia_5 | 8 | 4 | não | 17 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
