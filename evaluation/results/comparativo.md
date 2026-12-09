# Comparativo: determinístico × IA (3 modelos × 2 prompts)

Média ± desvio das execuções válidas (5 por braço). 'Quebra' = planos que gerariam projeto dbt com erro
(a trava os troca pelo determinístico). Melhora/piora = itens que a IA pôs ou tirou em relação ao
determinístico, aproximando ou afastando do gabarito.

## varejo

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.78 | 21 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.80 ± 0.01 | 22.6 ± 3.3 | 17 | 25 | 1 |
| GPT-6 Luna | regras | 5/5 | 0.83 ± 0.04 | 17.4 ± 2.7 | 41 | 23 | 0 |
| DeepSeek V4 Flash | base | 4/5 | 0.78 ± 0.00 | 24.8 ± 2.1 | 3 | 18 | 0 |
| DeepSeek V4 Flash | regras | 5/5 | 0.82 ± 0.06 | 19.8 ± 4.9 | 28 | 22 | 1 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.79 ± 0.01 | 23.0 ± 2.3 | 20 | 30 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.93 ± 0.01 | 8.4 ± 1.7 | 67 | 4 | 0 |

## universidade

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.90 | 9 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.93 ± 0.00 | 4.2 ± 1.8 | 30 | 6 | 0 |
| GPT-6 Luna | regras | 5/5 | 0.92 ± 0.02 | 6.2 ± 2.2 | 24 | 10 | 0 |
| DeepSeek V4 Flash | base | 5/5 | 0.91 ± 0.01 | 3.8 ± 0.4 | 30 | 4 | 0 |
| DeepSeek V4 Flash | regras | 5/5 | 0.91 ± 0.03 | 6.2 ± 2.3 | 26 | 12 | 1 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.73 ± 0.03 | 17.2 ± 2.3 | 35 | 76 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.92 ± 0.00 | 7.2 ± 0.4 | 24 | 15 | 0 |

## saude

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.85 | 49 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.94 ± 0.03 | 30.4 ± 6.6 | 95 | 2 | 0 |
| GPT-6 Luna | regras | 5/5 | 0.86 ± 0.03 | 28.2 ± 11.9 | 143 | 39 | 0 |
| DeepSeek V4 Flash | base | 5/5 | 0.91 ± 0.05 | 27.6 ± 19.8 | 115 | 8 | 0 |
| DeepSeek V4 Flash | regras | 5/5 | 0.92 ± 0.03 | 23.8 ± 10.7 | 148 | 22 | 1 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.90 ± 0.00 | 26.2 ± 0.4 | 130 | 16 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.87 ± 0.02 | 33.6 ± 7.6 | 131 | 54 | 0 |

## adventureworks

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.45 | 53 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.59 ± 0.10 | 42.0 ± 6.8 | 100 | 45 | 0 |
| GPT-6 Luna | regras | 5/5 | 0.64 ± 0.03 | 35.8 ± 1.8 | 125 | 39 | 0 |
| DeepSeek V4 Flash | base | 4/5 | 0.57 ± 0.07 | 45.2 ± 3.6 | 67 | 36 | 2 |
| DeepSeek V4 Flash | regras | 5/5 | 0.59 ± 0.10 | 45.6 ± 5.2 | 102 | 65 | 4 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.69 ± 0.00 | 42.0 ± 1.0 | 116 | 61 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.68 ± 0.00 | 40.2 ± 0.8 | 120 | 56 | 0 |

## olist

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.64 | 21 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.85 ± 0.03 | 13.0 ± 1.4 | 60 | 20 | 0 |
| GPT-6 Luna | regras | 5/5 | 0.88 ± 0.02 | 12.4 ± 1.1 | 65 | 22 | 0 |
| DeepSeek V4 Flash | base | 5/5 | 0.78 ± 0.03 | 18.4 ± 2.4 | 41 | 28 | 0 |
| DeepSeek V4 Flash | regras | 4/5 | 0.74 ± 0.08 | 24.2 ± 8.2 | 31 | 44 | 0 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.82 ± 0.00 | 13.2 ± 1.1 | 64 | 25 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.84 ± 0.01 | 12.8 ± 1.1 | 70 | 29 | 0 |
