# Resultados da avaliação

Gerado em 2026-12-08T00:40:55+00:00 · DW-AI 0.2.0 · commit 21f7c49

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

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
