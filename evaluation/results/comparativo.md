# Comparativo: determinístico × IA (3 modelos × 2 prompts)

Média ± desvio das execuções válidas (5 por braço). 'Quebra' = planos que gerariam projeto dbt com erro
(a trava os troca pelo determinístico). Melhora/piora = itens que a IA pôs ou tirou em relação ao
determinístico, aproximando ou afastando do gabarito.

## varejo

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.78 | 21 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.79 ± 0.00 | 23.2 ± 0.8 | 16 | 27 | 5 |
| GPT-6 Luna | regras | 5/5 | 0.89 ± 0.04 | 12.6 ± 3.6 | 50 | 8 | 0 |
| DeepSeek V4 Flash | base | 4/5 | 0.77 ± 0.01 | 26.0 ± 1.2 | 6 | 26 | 1 |
| DeepSeek V4 Flash | regras | 5/5 | 0.78 ± 0.00 | 19.6 ± 1.3 | 11 | 4 | 0 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.79 ± 0.00 | 25.8 ± 1.5 | 35 | 59 | 5 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.92 ± 0.01 | 9.8 ± 2.5 | 62 | 6 | 0 |

## universidade

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.90 | 9 | – | – | 0 |
| GPT-6 Luna | base | 5/5 | 0.91 ± 0.02 | 4.0 ± 1.2 | 35 | 10 | 2 |
| GPT-6 Luna | regras | 5/5 | 0.92 ± 0.02 | 6.6 ± 1.5 | 17 | 5 | 1 |
| DeepSeek V4 Flash | base | 3/5 | 0.87 ± 0.08 | 5.3 ± 3.2 | 18 | 7 | 1 |
| DeepSeek V4 Flash | regras | 5/5 | 0.91 ± 0.02 | 7.0 ± 2.3 | 21 | 11 | 1 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.72 ± 0.03 | 17.6 ± 2.1 | 35 | 78 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.92 ± 0.01 | 7.2 ± 0.4 | 25 | 16 | 0 |

## saude

| modelo | prompt | válidas | F1 médio | correções | melhoras | pioras | quebra |
|---|---|---|---|---|---|---|---|
| determinístico | – | – | 0.85 | 49 | – | – | 0 |
| GPT-6 Luna | base | 4/5 | 0.92 ± 0.01 | 33.5 ± 5.1 | 64 | 2 | 4 |
| GPT-6 Luna | regras | 5/5 | 0.91 ± 0.05 | 31.4 ± 11.9 | 118 | 30 | 1 |
| DeepSeek V4 Flash | base | 5/5 | 0.84 ± 0.01 | 33.6 ± 2.2 | 91 | 14 | 1 |
| DeepSeek V4 Flash | regras | 5/5 | 0.90 ± 0.06 | 32.0 ± 13.6 | 113 | 28 | 0 |
| Claude Opus 5.5 (teto) | base | 5/5 | 0.94 ± 0.02 | 17.8 ± 7.2 | 160 | 4 | 0 |
| Claude Opus 5.5 (teto) | regras | 5/5 | 0.85 ± 0.02 | 42.2 ± 6.6 | 84 | 50 | 0 |
