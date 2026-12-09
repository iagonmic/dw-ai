# Resultados da avaliação

Gerado em 2026-12-08T12:58:38+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.67 ± 0.00 | +0.00 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.43 ± 0.03 | -0.04 |
| varejo | datas | 0.67 | 0.69 ± 0.04 | +0.02 |
| varejo | degeneradas | 0.29 | 0.00 ± 0.00 | -0.29 |
| varejo | f1_medio | 0.78 | 0.77 ± 0.01 | -0.01 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.73 ± 0.14 | -0.02 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.76 ± 0.16 | -0.10 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.86 ± 0.08 | +0.86 |
| universidade | f1_medio | 0.90 | 0.87 ± 0.08 | -0.03 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.81 ± 0.04 | -0.03 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.66 ± 0.01 | -0.01 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.68 ± 0.04 | +0.58 |
| saude | f1_medio | 0.85 | 0.84 ± 0.01 | -0.01 |
| adventureworks | fatos | 0.33 | 0.43 ± 0.09 | +0.10 |
| adventureworks | dimensoes | 0.78 | 0.87 ± 0.02 | +0.10 |
| adventureworks | medidas | 0.32 | 0.41 ± 0.09 | +0.09 |
| adventureworks | ligacoes | 0.36 | 0.26 ± 0.02 | -0.10 |
| adventureworks | datas | 0.00 | 0.00 ± 0.00 | +0.00 |
| adventureworks | degeneradas | 0.17 | 0.16 ± 0.02 | -0.00 |
| adventureworks | f1_medio | 0.45 | 0.49 ± 0.05 | +0.05 |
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
| varejo | ia_1 | 27 | 0 | 33/33 | sim | 1.00 |
| varejo | ia_2 | 25 | 0 | 33/33 | sim | 1.00 |
| varejo | ia_3 (falhou → det.) | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_4 | 25 | 0 | 33/33 | sim | 1.00 |
| varejo | ia_5 | 27 | 5 | 23/37 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 (falhou → det.) | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_2 | 3 | 0 | 18/18 | sim | 1.00 |
| universidade | ia_3 | 4 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_4 | 9 | 2 | 6/18 | sim | 1.00 |
| universidade | ia_5 (falhou → det.) | 9 | 0 | 20/20 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 36 | 0 | 59/59 | sim | 1.00 |
| saude | ia_2 | 34 | 0 | 55/55 | sim | 1.00 |
| saude | ia_3 | 34 | 0 | 55/55 | sim | 1.00 |
| saude | ia_4 | 30 | 0 | 55/55 | sim | 1.00 |
| saude | ia_5 | 34 | 2 | 42/59 | sim | 1.00 |
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |
| adventureworks | ia_1 | 62 | 0 | 54/57 | sim | 0.25 |
| adventureworks | ia_2 | 44 | 2 | 29/47 | sim | 0.50 |
| adventureworks | ia_3 | 56 | 0 | 50/53 | sim | 0.25 |
| adventureworks | ia_4 | 44 | 0 | 47/49 | sim | 0.50 |
| adventureworks | ia_5 | 41 | 0 | 43/45 | sim | 0.50 |
| olist | deterministico | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_1 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_2 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_3 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_4 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |
| olist | ia_5 (falhou → det.) | 19 | 0 | 28/28 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 1 | 7 | não | 27 |
| varejo | ia_2 | 1 | 5 | não | 25 |
| varejo | ia_4 | 1 | 5 | não | 25 |
| varejo | ia_5 | 3 | 9 | sim | 21 |
| universidade | ia_2 | 6 | 0 | não | 3 |
| universidade | ia_3 | 6 | 1 | não | 4 |
| universidade | ia_4 | 6 | 6 | sim | 9 |
| saude | ia_1 | 17 | 4 | não | 36 |
| saude | ia_2 | 17 | 2 | não | 34 |
| saude | ia_3 | 17 | 2 | não | 34 |
| saude | ia_4 | 21 | 2 | não | 30 |
| saude | ia_5 | 19 | 4 | sim | 49 |
| adventureworks | ia_1 | 4 | 13 | não | 62 |
| adventureworks | ia_2 | 15 | 6 | sim | 53 |
| adventureworks | ia_3 | 4 | 7 | não | 56 |
| adventureworks | ia_4 | 15 | 6 | não | 44 |
| adventureworks | ia_5 | 15 | 3 | não | 41 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
| adventureworks | 5 | 0 | 11 | 0.48 |
| olist | 0 | 0 | 7 | 0.00 |
