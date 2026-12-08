# Resultados da avaliação

Gerado em 2026-12-08T00:53:10+00:00 · DW-AI 0.2.0 · commit 21f7c49

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.73 ± 0.00 | +0.06 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.42 ± 0.00 | -0.05 |
| varejo | datas | 0.67 | 0.75 ± 0.00 | +0.08 |
| varejo | degeneradas | 0.29 | 0.45 ± 0.04 | +0.17 |
| varejo | f1_medio | 0.78 | 0.79 ± 0.00 | +0.00 |
| universidade | fatos | 1.00 | 0.67 ± 0.00 | -0.33 |
| universidade | dimensoes | 0.75 | 0.77 ± 0.05 | +0.02 |
| universidade | medidas | 1.00 | 0.82 ± 0.11 | -0.18 |
| universidade | ligacoes | 0.86 | 0.61 ± 0.03 | -0.24 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.56 ± 0.05 | +0.56 |
| universidade | f1_medio | 0.90 | 0.72 ± 0.03 | -0.18 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.94 ± 0.03 | +0.11 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.91 ± 0.05 | +0.24 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.80 ± 0.10 | +0.69 |
| saude | f1_medio | 0.85 | 0.94 ± 0.02 | +0.09 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 24 | 5 | 19/31 | sim | 1.00 |
| varejo | ia_2 | 26 | 5 | 19/31 | sim | 1.00 |
| varejo | ia_3 | 25 | 6 | 19/31 | sim | 1.00 |
| varejo | ia_4 | 26 | 7 | 19/31 | sim | 1.00 |
| varejo | ia_5 | 28 | 5 | 19/31 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 19 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_2 | 20 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_3 | 15 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_4 | 16 | 0 | 28/28 | sim | 0.50 |
| universidade | ia_5 | 18 | 0 | 24/24 | sim | 0.50 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 21 | 0 | 71/71 | sim | 1.00 |
| saude | ia_2 | 21 | 0 | 71/71 | sim | 1.00 |
| saude | ia_3 | 21 | 0 | 71/71 | sim | 1.00 |
| saude | ia_4 | 21 | 0 | 71/71 | sim | 1.00 |
| saude | ia_5 | 5 | 0 | 61/61 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 7 | 10 | sim | 21 |
| varejo | ia_2 | 7 | 12 | sim | 21 |
| varejo | ia_3 | 7 | 11 | sim | 21 |
| varejo | ia_4 | 7 | 12 | sim | 21 |
| varejo | ia_5 | 7 | 14 | sim | 21 |
| universidade | ia_1 | 7 | 17 | não | 19 |
| universidade | ia_2 | 7 | 18 | não | 20 |
| universidade | ia_3 | 7 | 13 | não | 15 |
| universidade | ia_4 | 7 | 14 | não | 16 |
| universidade | ia_5 | 7 | 16 | não | 18 |
| saude | ia_1 | 29 | 1 | não | 21 |
| saude | ia_2 | 29 | 1 | não | 21 |
| saude | ia_3 | 29 | 1 | não | 21 |
| saude | ia_4 | 29 | 1 | não | 21 |
| saude | ia_5 | 44 | 0 | não | 5 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
