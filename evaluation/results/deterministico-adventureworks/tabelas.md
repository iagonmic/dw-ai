# Resultados da avaliação

Gerado em 2026-12-08T12:46:45+00:00 · DW-AI 0.2.0 · commit dbba663

## Tabela 1 · F1 por categoria (determinístico × IA, média ± desvio)

| cenário | categoria | determinístico | IA | Δ (IA − det.) |
|---|---|---|---|---|
| adventureworks | fatos | 0.33 | – | – |
| adventureworks | dimensoes | 0.78 | – | – |
| adventureworks | medidas | 0.32 | – | – |
| adventureworks | ligacoes | 0.36 | – | – |
| adventureworks | datas | 0.00 | – | – |
| adventureworks | degeneradas | 0.17 | – | – |
| adventureworks | f1_medio | 0.45 | – | – |

## Tabela 2 · Correções e erros estruturais

| cenário | execução | correções | erros que quebram | testes dbt ok | dimensão de data | grão certo |
|---|---|---|---|---|---|---|
| adventureworks | deterministico | 53 | 0 | 41/41 | sim | 0.25 |

## Tabela 4 · Relacionamentos encontrados no perfilamento

| cenário | VP | FP | FN | F1 |
|---|---|---|---|---|
| adventureworks | 5 | 0 | 11 | 0.48 |
