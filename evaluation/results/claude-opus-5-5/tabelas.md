# Resultados da avaliação

Gerado em 2026-12-08T00:41:50+00:00 · DW-AI 0.2.0 · commit 21f7c49

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | dimensoes | 0.67 | 0.97 ± 0.04 | +0.31 |
| varejo | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| varejo | ligacoes | 0.47 | 0.72 ± 0.02 | +0.25 |
| varejo | datas | 0.67 | 0.86 ± 0.00 | +0.19 |
| varejo | degeneradas | 0.29 | 0.67 ± 0.23 | +0.38 |
| varejo | f1_medio | 0.78 | 0.92 ± 0.01 | +0.14 |
| universidade | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | dimensoes | 0.75 | 0.79 ± 0.03 | +0.04 |
| universidade | medidas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | ligacoes | 0.86 | 0.89 ± 0.00 | +0.03 |
| universidade | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| universidade | degeneradas | 0.00 | 0.50 ± 0.00 | +0.50 |
| universidade | f1_medio | 0.90 | 0.92 ± 0.01 | +0.02 |
| saude | fatos | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | dimensoes | 0.83 | 0.71 ± 0.05 | -0.12 |
| saude | medidas | 0.91 | 0.91 ± 0.00 | +0.00 |
| saude | ligacoes | 0.67 | 0.79 ± 0.03 | +0.12 |
| saude | datas | 1.00 | 1.00 ± 0.00 | +0.00 |
| saude | degeneradas | 0.10 | 0.33 ± 0.16 | +0.23 |
| saude | f1_medio | 0.85 | 0.85 ± 0.02 | -0.00 |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| varejo | ia_1 | 8 | 0 | 37/37 | sim | 1.00 |
| varejo | ia_2 | 8 | 0 | 37/37 | sim | 1.00 |
| varejo | ia_3 | 10 | 0 | 41/41 | sim | 1.00 |
| varejo | ia_4 | 14 | 0 | 41/41 | sim | 1.00 |
| varejo | ia_5 | 9 | 0 | 37/37 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| universidade | ia_1 | 8 | 0 | 30/30 | sim | 1.00 |
| universidade | ia_2 | 7 | 0 | 26/26 | sim | 1.00 |
| universidade | ia_3 | 7 | 0 | 28/28 | sim | 1.00 |
| universidade | ia_4 | 7 | 0 | 28/28 | sim | 1.00 |
| universidade | ia_5 | 7 | 0 | 28/28 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |
| saude | ia_1 | 43 | 0 | 87/87 | sim | 1.00 |
| saude | ia_2 | 47 | 0 | 91/91 | sim | 1.00 |
| saude | ia_3 | 31 | 0 | 79/79 | sim | 1.00 |
| saude | ia_4 | 47 | 0 | 91/91 | sim | 1.00 |
| saude | ia_5 | 43 | 0 | 87/87 | sim | 1.00 |

## Tabela 3 · O que a IA mudou em relação ao determinístico

| cenário | execução | melhora | piora | trava acionada | correções com trava |
|---|---|---|---|---|---|
| varejo | ia_1 | 14 | 1 | não | 8 |
| varejo | ia_2 | 14 | 1 | não | 8 |
| varejo | ia_3 | 11 | 0 | não | 10 |
| varejo | ia_4 | 9 | 2 | não | 14 |
| varejo | ia_5 | 14 | 2 | não | 9 |
| universidade | ia_1 | 5 | 4 | não | 8 |
| universidade | ia_2 | 5 | 3 | não | 7 |
| universidade | ia_3 | 5 | 3 | não | 7 |
| universidade | ia_4 | 5 | 3 | não | 7 |
| universidade | ia_5 | 5 | 3 | não | 7 |
| saude | ia_1 | 16 | 10 | não | 43 |
| saude | ia_2 | 14 | 12 | não | 47 |
| saude | ia_3 | 24 | 6 | não | 31 |
| saude | ia_4 | 14 | 12 | não | 47 |
| saude | ia_5 | 16 | 10 | não | 43 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
