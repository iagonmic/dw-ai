# Como o DW-AI v0.2.0 foi avaliado

Este arquivo é o passo a passo da avaliação. Ele serve de base pra seção 3 (procedimentos) e pra seção 5 (avaliação) do artigo, e de roteiro pra defesa. Cada passo diz o que foi feito, por quê, e onde está no código.

Respostas ao parecer: P1 (medir qualidade), P3 (modelo de referência), P4 (contribuição da IA) e, em parte, P2 (cenários pequenos).

---

## Passo 1 · Montar os modelos de referência (gabaritos)

**O quê.** Um modelo dimensional "certo" por cenário, em `evaluation/reference/{varejo,universidade,saude}.yaml`.

**Como.** Os quatro passos do Kimball e Ross (2013): processo de negócio, grão, dimensões e fatos. Cada escolha tem uma linha de justificativa no próprio YAML, e as decisões difíceis ficam registradas com data em `decisions`.

**Critério (fixado em 2026-12-06).** O gabarito é o que um DW real teria pelo Kimball, e não o que o DW-AI consegue gerar. Por isso entram coisas que a ferramenta não alcança, como a dimensão promoção, as junk dimensions e o período letivo. O gabarito foi fechado antes de qualquer execução da v0.2.0.

**O que cada gabarito tem.**

| cenário | fatos | dimensões | medidas | ligações fato → dimensão | papéis de data |
|---|---|---|---|---|---|
| varejo | 2 (item, pedido) | 7 | 11 | 12 | 4 |
| universidade | 1 (matrícula) | 4 | 3 | 4 | 2 |
| saúde | 4 (atendimento, cobrança, exame, prescrição) | 6 | 15 | 15 | 9 |

**Limitação declarada.** Os gabaritos dos três cenários de demonstração foram feitos pelo autor, sem revisor externo. As justificativas estão publicadas no repositório pra quem quiser conferir.

**Dois cenários públicos (acrescentados em 2026-12-08).** Respondem ao P2 (cenários pequenos e controlados) e à limitação acima:

| cenário | origem | por que entra | gabarito |
|---|---|---|---|
| AdventureWorks (fatia de vendas, 13 tabelas, 31 mil pedidos, 121 mil itens) | banco transacional de exemplo da Microsoft (MIT) | o gabarito **não é do autor**: é a estrutura do AdventureWorksDW oficial (FactInternetSales, FactResellerSales, FactCurrencyRate e as dimensões deles) | `evaluation/reference/adventureworks.yaml`, com 6 adaptações registradas em `decisions` (internet e revenda viram um fato, porque saem da mesma tabela; imposto e frete entram no item, como o DW rateia; vendedor sai de `sales_person`; geografia e motivo da venda fora da fatia) |
| Olist (9 tabelas, ~100 mil pedidos reais, 2016 a 2018) | Kaggle, CC BY-NC-SA 4.0 | dado real, com os nomes originais dos arquivos (`olist_*_dataset.csv`), e um cenário que as regras do prompt nunca viram | `evaluation/reference/olist.yaml`, feito com o Iago antes de qualquer execução: 4 fatos (item, pagamento, avaliação e o pedido como snapshot acumulado) e 4 dimensões (cliente, produto, vendedor e forma de pagamento, derivada) |

Os CSVs ficam fora do git. O AdventureWorks se baixa com `scripts/download_adventureworks.py`; a Olist, do Kaggle, descompactada em `test_data/olist/`.

## Passo 2 · Regra de casamento (como comparar com o gabarito)

O DW-AI inventa nomes (`fct_order_item`) e o gabarito usa ids (`venda_item`). Por isso a comparação **nunca usa o nome gerado, só a tabela e a coluna de origem**. `fct_orders` e `fact_order` são o mesmo fato quando os dois vêm de `orders`.

| elemento | casa quando… |
|---|---|
| fato | sai da mesma tabela de origem. Um segundo fato da mesma tabela conta como sobra |
| dimensão de tabela própria | sai da mesma tabela de origem |
| dimensão derivada (promoção, período, junk, medicamento) | sai da mesma tabela **e** as colunas batem em pelo menos metade (Jaccard ≥ 0,5) |
| medida | mesma tabela do fato + mesma coluna |
| ligação fato → dimensão | mesmo fato + dimensão que casou + coluna de ligação que está no gabarito |
| papel de data | mesmo fato + mesma coluna de data |
| dimensão degenerada | mesmo fato + mesma coluna |

Ligação herdada do cabeçalho (o item do pedido ligado ao cliente pelo `orders.customer_id`) só conta se a ferramenta fizer essa junção. O DW-AI não faz, então ela entra como falta.

Código: `evaluation/scoring.py` (`match_dimensions`, `plan_items`). Testes: `tests/test_evaluation.py`.

## Passo 3 · Métricas de qualidade (P1)

Pra cada categoria (fatos, dimensões, medidas, ligações, datas, degeneradas):

- **Precisão** = acertos ÷ tudo que a ferramenta propôs. Mede quanto do que ela gerou estava certo.
- **Revocação** = acertos ÷ tudo que o gabarito tem. Mede quanto do gabarito ela achou.
- **F1** = média harmônica das duas.
- **F1 médio** = média do F1 das quatro categorias principais (fatos, dimensões, medidas, ligações), que são as que o parecer cita. Datas e degeneradas aparecem nas tabelas, mas não entram no F1 médio.
- **Correções necessárias** = tudo que o modelador teria que acrescentar ou tirar (falsos positivos + falsos negativos de todas as categorias, mais 1 se errar a dimensão de data). É a métrica mais fácil de explicar: "quantas mexidas até chegar no modelo certo".
- **Grão certo** = fatos com o grão certo ÷ fatos propostos. O DW-AI sempre gera o fato com uma linha por linha da origem (não agrega), e todos os fatos do gabarito estão no grão da transação. Por isso o grão está certo exatamente quando o fato sai de uma tabela que é fato no gabarito.
- **Aditividade** (nova na v0.2.0) = medidas que acertaram se soma ou não ÷ medidas que casaram.

Também medimos à parte os **relacionamentos achados no perfilamento** contra os do gabarito. Essa etapa é igual com e sem IA, porque a IA não devolve relacionamentos.

## Passo 4 · Validação estrutural: o projeto dbt roda? (P1 e P4)

Na v1 o artigo dizia que os projetos dbt eram "gerados", mas eles nunca foram executados. Agora `evaluation/structural.py` executa cada projeto gerado:

1. Copia os dados brutos pra um banco DuckDB limpo, um banco por projeto, pra um modelo quebrado não derrubar os outros.
2. Troca `ref()` e `source()` pelo nome das tabelas e cria cada modelo na ordem das dependências: staging como view, depois as dimensões e por fim os fatos.
3. Roda os testes que o próprio projeto declara no `schema.yml` (`not_null`, `unique`, `relationships`) como SQL.
4. Confere se cada fato tem o mesmo número de linhas da origem. Se tiver mais, uma junção duplicou as linhas (fan-out).
5. Confere no plano e no SQL:
   - junção duplicada (o mesmo alias duas vezes no SQL);
   - ligação com dimensão que não existe;
   - coluna que não existe;
   - medida que não é numérica;
   - papel de data sem ligação com a dimensão de data.

É um `dbt run` + `dbt test` feito direto no DuckDB, sem instalar o dbt. Se der tempo, confirmar com o `dbt-duckdb` de verdade (`dbt build`).

## Passo 5 · O que a linha de base (v0.1.0) mostrou

Primeira rodada, só com o determinístico e o código como estava (`evaluation/results/baseline-v0.1.0/`):

| cenário | modelos que rodam | testes dbt ok | F1 médio | correções |
|---|---|---|---|---|
| varejo | 8/8 | 26/26 | 0,78 | 21 |
| universidade | 4/6 | 7/18 | 0,84 | 13 |
| saúde | 6/11 | 12/46 | 0,83 | 56 |

Na universidade e na saúde, **o projeto gerado quebrava**. A dimensão de data não era criada e, sem ela, nenhum fato era criado. A investigação achou dois bugs no perfilamento:

- **Bug 1 (data).** Qualquer coluna com year, term ou time no nome virava data. Os inteiros `year` e `term` e a hora `check_in_time` iam pra dimensão de data, e o `cast(... as date)` falhava.
- **Bug 2 (identificador).** A regra procurava "id" em qualquer parte do nome, então `paid_amount` e `payer_paid_amount` eram lidos como identificador (p**aid**) e sumiam das medidas.

Esse é um resultado do próprio método de avaliação: sem executar o projeto, esses erros não apareciam.

## Passo 6 · O que mudou na v0.2.0 (e por quê)

| # | mudança | motivo | onde |
|---|---|---|---|
| 1 | Data só é data se o tipo for data ou se o texto converter em data. Ano e período inteiros viram atributo de período, não medida | bug 1 | `dw_ai/profiling.py`, `dw_ai/modelling.py` |
| 2 | Identificador detectado por palavra inteira do nome | bug 2 | `dw_ai/profiling.py` |
| 3 | O gerador liga **todas** as datas na dimensão de data, um alias por papel (role-playing), em vez de só a primeira | na saúde, 7 de 11 papéis ficavam sem ligação | `dw_ai/dbt_generator.py` |
| 4 | O gerador descarta ligação repetida e dá um alias por papel quando a mesma dimensão aparece duas vezes. A `dim_date` posta pela IA como dimensão comum é ignorada (vira papel de data) | ligação duplicada da universidade na v1 | `dw_ai/dbt_generator.py` |
| 5 | Campo "se soma ou não" em cada medida (`measure_additivity`: aditiva, semiaditiva, não aditiva). O determinístico decide pelo nome (preço unitário, taxa, percentual, nota → não aditiva) e a IA pode corrigir | o gabarito marca a aditividade; Kimball cap. 2 | `dw_ai/models.py`, `dw_ai/modelling.py` |
| 6 | O gerador aceita dimensão tirada de colunas de outra tabela (promoção do cupom, período de ano + período, junk de flags). A chave é a combinação das colunas, e o vazio vira a linha "(none)" | o gabarito tem essas dimensões; antes a chave saía repetida | `dw_ai/dbt_generator.py` |
| 7 | O prompt da IA ganhou cinco regras do Kimball: dimensão derivada, aditividade, todos os papéis de data, uma ligação por coluna e tabela de planejamento não é fato | a v0.1.0 nunca pedia isso | `dw_ai/ai_agent.py` (`MODELLING_GUIDANCE`) |
| 8 | Trava: um plano da IA que gera projeto quebrado (coluna, tabela ou dimensão que não existe) é descartado, e o sistema volta pro determinístico | P4: a IA "introduziu inconsistência" na v1 | `dw_ai/validation.py`, `dw_ai/ai_agent.py` |

Testes: de 12 pra 18 (`uv run --frozen --extra dev python -m pytest -q`). Os dois testes que diziam "ano é data" foram trocados, porque afirmavam o bug 1.

**Atenção pra defesa (honestidade metodológica).** As regras do prompt (mudança 7) foram escritas depois de ver os erros nesses mesmos três cenários. Existe, portanto, o risco de a IA ir melhor aqui do que iria em dados novos. Mitigações:

1. As regras são genéricas, tiradas do livro do Kimball, sem nomes de colunas dos cenários.
2. Um exemplo que era quase cópia do gabarito da saúde foi trocado por uma descrição genérica.
3. Dois cenários novos (AdventureWorks e Olist), que as regras nunca viram, testam isso (Passo 1).

## Passo 7 · Determinístico v0.1.0 × v0.2.0

`evaluation/results/deterministico-v0.2.0/`:

| cenário | F1 médio (v0.1.0 → v0.2.0) | correções | modelos que rodam | testes dbt ok | aditividade |
|---|---|---|---|---|---|
| varejo | 0,78 → 0,78 | 21 → 21 | 8/8 → 8/8 | 26/26 → 31/31 | 100% |
| universidade | 0,84 → 0,90 | 13 → 9 | 4/6 → 6/6 | 7/18 → 20/20 | 100% |
| saúde | 0,83 → 0,85 | 56 → 49 | 6/11 → 11/11 | 12/46 → 55/55 | 100% |

O que ainda falta no determinístico (é onde a IA pode ajudar):

- **Varejo:** as 3 dimensões derivadas (promoção, perfil do pedido, perfil do item) e as ligações herdadas do pedido. O `orders` vira fato e também uma dimensão sobrando (`dim_order`), e o `created_at` e o `updated_at` entram como datas de negócio.
- **Universidade:** o período letivo. A grade (`program_courses`) vira uma dimensão que sobra.
- **Saúde:** a dimensão medicamento e as ligações com diagnóstico e procedimento. O perfilamento não acha `primary_diagnosis_code` → `diagnoses`, porque os nomes não batem. O atendimento vira uma dimensão que sobra, e as faixas de referência e a dose entram como medidas.
- **Degeneradas:** o determinístico só guarda identificadores no fato e descarta status, tipo e flags. Por isso as correções da saúde ficam altas (31 das 49 são degeneradas que faltam).

**Determinístico nos cenários públicos (2026-12-08):**

| cenário | F1 médio | correções | modelos que rodam | testes dbt ok | relacionamentos achados |
|---|---|---|---|---|---|
| AdventureWorks | 0,45 | 53 | todos | 41/41 | 5 de 16 |
| Olist | 0,64 | 21 | todos | todos | 0 de 7 |

Por que o perfilamento acha tão pouco (`dw_ai/profiling.py`, `is_candidate_key`): a chave de uma tabela só é reconhecida se, além de única e sem vazios, tiver o nome no formato `<tabela>_id`. Sem chave reconhecida, a ligação nem chega a ser testada pelos valores. Os dados reais quebram essa convenção: na Olist a tabela se chama `olist_products_dataset`, então nenhuma tabela tem chave reconhecida (mesmo com o `product_id` batendo 100%); no AdventureWorks, vendedor, loja e pessoa usam a mesma chave (`business_entity_id`) e o território usa `territory_id` numa tabela `sales_territory`. É o mesmo limite da saúde (`primary_diagnosis_code` → `diagnoses`). Não foi corrigido: mudar a regra agora seria ajustar o código depois de ver o resultado. Fica como limitação e melhoria da próxima versão (achar a chave pelos valores, não pelo nome).

**Limite do gerador: ligação herdada e de dois saltos.** O SQL de todo fato lê uma tabela só e liga cada dimensão por uma coluna dessa tabela (`dw_ai/dbt_generator.py`, `_fact_sql`); o formato do plano só tem `dimension` e `source_column`. Por isso o item do pedido nunca recebe o cliente e a data, que estão no cabeçalho, nem a moeda, que está a duas tabelas de distância (item → cabeçalho → câmbio → moeda). Sem isso, a pergunta mais básica de vendas ("quanto cada cliente comprou de cada produto por mês") não tem resposta em nenhum dos fatos. A IA sabe o que fazer (com o prompt base, o Luna e o Opus ligam o cliente direto no item), mas não tem como expressar: a coluna não existe no item, o projeto quebra e a trava volta pro determinístico. Correção (trabalho futuro): uma lista de junções de base por fato (`joins: [{table: orders, on: order_id}]`), com o gerador conferindo que a junção é muitos-para-um.

## Passo 8 · Execuções com IA (P4)

**Modelos (decidido em 2026-12-07):** `openai/gpt-6-luna` e `deepseek/deepseek-v4-flash-20260423`, os dois pelo Nous Portal (`https://inference-api.nousresearch.com/v1`, API compatível com a da OpenAI), **5 execuções por cenário** cada. Com 5 dá pra dar média e desvio.

**Por que esses dois (justificativa pro artigo e pra banca):**
1. **Um fechado e um aberto.** O GPT-6 Luna (OpenAI) tem pesos fechados. O DeepSeek V4 Flash tem pesos abertos, e uma empresa poderia hospedá-lo sem mandar os metadados pra fora, o que pesa em dados sensíveis, como os da saúde. A comparação responde se um modelo aberto basta.
2. **Custo compatível com uma ferramenta de apoio.** Os dois ficam na faixa barata de cada empresa (US$ 0,08 / 0,40 e US$ 0,09 / 0,18 por milhão de tokens de entrada / saída). Cada execução custou ~US$ 0,0025.
3. **Geração atual (2026), de dois laboratórios de ponta.** Não são os modelos de topo; são modelos atuais e acessíveis. O artigo não deve chamá-los de "estado da arte".
4. **Mesmas condições.** Mesmo prompt, saída em JSON, mesmo gateway. A versão do DeepSeek é fixa (23/04/2026), pra reprodutibilidade.
5. **Mudança em relação ao plano.** O plano previa o Llama 3.3 70B na Groq, mas o modelo saiu do catálogo da Groq, e o plano gratuito de lá barra pedidos acima de 7 a 8 mil tokens por minuto (a saúde pede ~13 mil). O upgrade de plano estava suspenso.

**Temperatura:** 0,1 no DeepSeek. O GPT-6 Luna só aceita a temperatura padrão, e isso fica declarado como diferença entre os dois.

**Teste no varejo (1 execução cada, 2026-12-07):** o Luna foi de F1 médio 0,78 → 0,93 e de 21 → 9 correções, com zero pioras: achou as três dimensões derivadas e tirou a `dim_order` e as datas de auditoria. O DeepSeek ficou em 0,78 e 22 correções, com mudanças pequenas e uma ligação errada.
**Teto: Claude Opus 5.5 (decidido em 2026-12-07).** Um modelo de topo serve pra separar o limite da IA do limite do método. Se o Opus erra o mesmo que os outros, o que resta é limitação do DW-AI (gerador e perfilamento), não do modelo. Roda pela assinatura do Claude, pelo Claude Code em linha de comando, sem custo de API, **isolado** (`evaluation/claude_cli.py`):
- pasta vazia, sem o repositório e sem os gabaritos;
- o prompt de sistema do DW-AI no lugar do prompt do Claude Code;
- nenhuma ferramenta e nenhum MCP, nenhuma configuração carregada, nenhuma sessão salva;
- teste de isolamento feito perguntando ao próprio modelo o que ele enxergava.

Resíduos declarados: uma frase fixa do Claude Code ("You are a Claude agent…") e o e-mail da conta, nenhum dos dois sobre a tarefa. Diferenças declaradas: temperatura padrão (como o Luna) e sem o modo JSON da API. A resposta vem num bloco de código e o leitor extrai o JSON.

**Teste do prompt (ablação, decidido em 2026-12-07).** Os mesmos modelos rodam também com o **prompt base** (o da v0.1.0, sem as cinco regras do Kimball). O resto é idêntico, e um teste garante que a única diferença é o bloco das regras (`tests/test_evaluation.py`). Os dados enviados são os da v0.2.0 nos dois braços. Isso separa o efeito do modelo do efeito das regras que escrevemos:

| | prompt base | prompt com regras do Kimball |
|---|---|---|
| GPT-6 Luna | 5 × 5 cenários | 5 × 5 cenários |
| DeepSeek V4 Flash | 5 × 5 cenários | 5 × 5 cenários |
| Claude Opus 5.5 (teto) | 5 × 5 cenários | 5 × 5 cenários |

**Achado no caminho: 4 de 30 respostas eram rejeitadas por um campo que não é usado.** O formato exigia `dimension_key` (a coluna de destino da ligação) preenchido, e algumas respostas vieram com ele vazio. O gerador nunca usa esse campo, porque liga sempre pela chave natural da dimensão. Isso vinha da v0.1.0. Na v0.2.0 o campo virou opcional, e as 4 respostas foram reavaliadas a partir dos arquivos salvos, sem chamada nova. Resultado: 0 falhas.

**Achado no caminho: o prompt nunca mostrava o formato da resposta (2026-12-08).** O prompt pedia "JSON com as chaves do esquema", mas a única referência de formato era o plano determinístico mandado como exemplo. Na Olist, o determinístico não acha nenhuma ligação, e o exemplo foi sem nenhuma. Os três modelos escreveram as ligações só com o nome (`"dim_product"` em vez de `{"dimension": ..., "source_column": ...}`), e quase todas as respostas foram descartadas (Luna 2/5 válidas com regras e 0/5 sem; DeepSeek 0/5; Opus 0/5). Isso vinha da v0.1.0 e só apareceu num cenário onde o determinístico falha. Correção: o pedido ganhou o campo `output_format`, com o formato exato e nenhuma orientação de modelagem, nos dois braços (prompt base e com regras), e um teste garante isso. Como o prompt mudou, as 150 execuções (3 modelos × 2 prompts × 5 cenários × 5) foram refeitas do zero; a rodada anterior está guardada em `evaluation/results/_prompt-sem-formato/`.

- Cada plano é salvo em JSON (`evaluation/results/<rodada>/planos/`), com o provedor, o modelo, os tokens e o id da resposta. As notas podem ser recalculadas sem chamar a IA de novo (`--rescore`).
- A IA roda **sem a trava** na avaliação, pra medir o que ela entrega de verdade. A trava é simulada depois: se o plano tem erro que quebra o projeto, conta o resultado do determinístico.
- Tabelas que saem prontas (`tabelas.md`):
  1. F1 por categoria: determinístico × IA (média ± desvio) e Δ (IA − determinístico);
  2. correções, erros que quebram, testes dbt, dimensão de data, grão;
  3. **o que a IA mudou**: cada item que ela pôs ou tirou em relação ao determinístico é **melhora** (aproxima do gabarito) ou **piora** (afasta). É a resposta direta ao "quando a IA realmente melhora";
  4. relacionamentos do perfilamento.

## Passo 9 · Resultados (rodada final de 2026-12-08)

Tabela completa em `evaluation/results/comparativo.md` (`python -m evaluation.combine`). Rodada refeita depois da correção do formato (Passo 8), com os gabaritos fechados dos 5 cenários. F1 médio (média de 5 execuções):

| cenário | determinístico | Luna base → regras | DeepSeek base → regras | Opus base → regras |
|---|---|---|---|---|
| varejo | 0,78 | 0,80 → 0,83 | 0,78 → 0,82 | 0,79 → **0,93** |
| universidade | 0,90 | 0,93 → 0,92 | 0,91 → 0,91 | 0,73 → 0,92 |
| saúde | 0,85 | **0,94** → 0,86 | 0,91 → 0,92 | 0,90 → 0,87 |
| AdventureWorks | 0,45 | 0,59 → 0,64 | 0,57 → 0,59 | **0,69** → 0,68 |
| Olist | 0,64 | 0,85 → **0,88** | 0,78 → 0,74 | 0,82 → 0,84 |

Correções necessárias (determinístico → melhor braço): varejo 21 → 8,4 (Opus regras); universidade 9 → 3,8 (DeepSeek base); saúde 49 → 23,8 (DeepSeek regras); AdventureWorks 53 → 35,8 (Luna regras); Olist 21 → 12,4 (Luna regras).

Planos que quebrariam o projeto (a trava troca pelo determinístico): Luna 1/25 (base) e 0/25 (regras); DeepSeek 2/23 e 7/24; Opus 0/25 e 0/25. Respostas descartadas por virem sem nenhum fato: 3, todas do DeepSeek (2 no prompt base, 1 com regras).

**Leitura:**
1. **A IA melhora o determinístico nos 5 cenários, e mais onde ele mais falha.** Nos dois cenários públicos, de nomes e estrutura que não foram feitos pra ferramenta, o ganho é o maior: Olist 0,64 → 0,88 e AdventureWorks 0,45 → 0,69. A regra fixa depende de nomes bem comportados; a IA lê o sentido das colunas. É o argumento da arquitetura híbrida com dado real.
2. **As regras do Kimball no prompt têm efeito pequeno e dependente do caso.** Nos cenários públicos, escritos depois das regras, o efeito vai de −0,04 a +0,05. Isso afasta a suspeita de que as regras dão vantagem escondida por terem sido escritas vendo os cenários sintéticos, mas também mostra que elas não são o motor do ganho.
3. **Onde as regras pesam:** o Opus no varejo (+0,14), porque com elas acha as dimensões derivadas (perfil do pedido, promoção), e o Opus na universidade (+0,19), porque sem a regra 5 ele faz da grade curricular um fato nas 5 execuções.
4. **As regras também empurram pra decisões que divergem do gabarito.** Na saúde, o Opus com regras criou `dim_payer` e `dim_lab_test` nas 5 execuções, onde o gabarito tem atributos degenerados; o prompt base vai melhor no Luna (0,94 contra 0,86) e no Opus.
5. **Revisão da leitura de 2026-12-07.** A rodada anterior concluía que "as regras tornam a melhora segura", porque sem elas a IA quebrava muito o projeto (Luna base 11/14). Com o formato no prompt, as quebras caíram nos dois braços (Luna base 1/25). Boa parte daquelas quebras vinha do defeito de formato, não da falta das regras. O que torna a ferramenta segura é **a trava somada a um formato explícito**; essa conclusão substitui a anterior.
6. **Modelo de topo não ganha sempre.** O Luna empata ou supera o Opus em 3 dos 5 cenários (universidade, saúde, Olist). O DeepSeek, de pesos abertos, fica um pouco atrás e é o único que quebra o projeto com alguma frequência (sobretudo no AdventureWorks, 4/5 com regras), mas fica sempre acima do determinístico na média.
7. **O que sobra em todos os modelos é limitação do DW-AI, não da IA:** as ligações herdadas (cliente e datas do cabeçalho do pedido, presentes nos gabaritos do varejo, do AdventureWorks e da Olist) que o gerador não junta; as ligações por nomes que o perfilamento não reconhece (AdventureWorks 5 de 16, Olist 0 de 7); medidas calculadas no DW e sem coluna na origem.

**Gabarito não muda depois dos resultados.** Pagador e exame como dimensões são defensáveis (Kimball usa pagador no capítulo de saúde), mas alterar o gabarito agora seria ajustar a régua ao competidor. Ficam como "divergência defensável" na discussão do artigo. A rodada de 2026-12-07 (prompt sem formato) está em `evaluation/results/_prompt-sem-formato/` e não entra no artigo como resultado, só como achado de método.

## Como reproduzir

```bash
# na raiz do repo dw-ai
uv run --frozen --extra dev python -m pytest -q                       # 20 testes
uv run --frozen python -m evaluation.run_eval --label deterministico  # só regras
GROQ_API_KEY=... uv run --frozen python -m evaluation.run_eval --ai-runs 5 --label groq-5x
uv run --frozen python -m evaluation.run_eval --rescore evaluation/results/groq-5x   # recalcula sem IA
```

A chave só é lida do ambiente e nunca vai pra arquivo.

## Roteiro curto pra defesa

1. **O parecer pediu medida de qualidade.** Fizemos gabaritos pelo Kimball e comparamos por tabela e coluna de origem, com precisão, revocação, F1 e "correções necessárias".
2. **Executar o projeto revelou bugs.** A v0.1.0 gerava projetos que não rodavam em 2 dos 3 cenários. A v0.2.0 roda tudo e passa em 100% dos testes que ela mesma declara.
3. **A IA, medida.** Três modelos (fechado, aberto e um teto), dois prompts, cinco cenários, cinco execuções: 150 planos comparados item por item com o determinístico. A IA melhora em todos os cenários, mais nos dados públicos (Olist 0,64 → 0,88; AdventureWorks 0,45 → 0,69).
4. **As regras do prompt, testadas.** A ablação mostra efeito pequeno e dependente do caso; achar isso, e corrigir a leitura anterior quando o defeito de formato apareceu, é parte do método.
5. **A trava.** Quando a IA quebra o projeto, o sistema volta pro determinístico. Mostramos os resultados com e sem a trava.
6. **Limites.** Gabarito feito pelo autor (dois deles com base pública: o AdventureWorksDW oficial e a Olist), três cenários sintéticos pequenos, ligações herdadas fora do alcance do gerador, dbt executado no DuckDB e não pelo `dbt build`.
