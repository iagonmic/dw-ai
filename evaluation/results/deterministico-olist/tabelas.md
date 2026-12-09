# Resultados da avaliação

Gerado em 2026-12-08T12:49:34+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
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
| olist | deterministico | 19 | 0 | 28/28 | sim | 1.00 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| olist | 0 | 0 | 7 | 0.00 |
