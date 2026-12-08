# Resultados da avaliação

Gerado em 2026-12-07T22:50:29+00:00 · DW-AI 0.2.0 · commit 21f7c49

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| varejo | fatos | 1.00 | – | – |
| varejo | dimensoes | 0.67 | – | – |
| varejo | medidas | 1.00 | – | – |
| varejo | ligacoes | 0.47 | – | – |
| varejo | datas | 0.67 | – | – |
| varejo | degeneradas | 0.29 | – | – |
| varejo | f1_medio | 0.78 | – | – |
| universidade | fatos | 1.00 | – | – |
| universidade | dimensoes | 0.75 | – | – |
| universidade | medidas | 1.00 | – | – |
| universidade | ligacoes | 0.86 | – | – |
| universidade | datas | 1.00 | – | – |
| universidade | degeneradas | 0.00 | – | – |
| universidade | f1_medio | 0.90 | – | – |
| saude | fatos | 1.00 | – | – |
| saude | dimensoes | 0.83 | – | – |
| saude | medidas | 0.91 | – | – |
| saude | ligacoes | 0.67 | – | – |
| saude | datas | 1.00 | – | – |
| saude | degeneradas | 0.10 | – | – |
| saude | f1_medio | 0.85 | – | – |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| varejo | deterministico | 21 | 0 | 31/31 | sim | 1.00 |
| universidade | deterministico | 9 | 0 | 20/20 | sim | 1.00 |
| saude | deterministico | 49 | 0 | 55/55 | sim | 1.00 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| varejo | 6 | 0 | 1 | 0.92 |
| universidade | 4 | 0 | 1 | 0.89 |
| saude | 13 | 0 | 6 | 0.81 |
