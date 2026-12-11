# DW-AI

> Versão acadêmica `0.2.0` (a primeira avaliação usou a `0.1.0`)

DW-AI é um protótipo local em Streamlit que transforma arquivos com dados operacionais em uma proposta inicial de modelo dimensional no estilo Kimball e em um projeto-base para dbt.

O aplicativo funciona sem IA por meio de regras determinísticas de perfilamento e modelagem. Opcionalmente, um modelo de linguagem (por qualquer provedor compatível com a API da OpenAI: Nous Portal, OpenAI, Groq ou DeepSeek) pode revisar semanticamente a proposta, mantendo o resultado determinístico como fallback. As propostas são pontos de partida e devem ser revisadas antes do uso em produção.

English version: [README.md](README.md)

## Requisitos

- Git;
- Python 3.10 ou superior;
- uv 0.11.30 ou uma versão compatível;
- acesso à internet para a instalação inicial das dependências;
- uma chave de API somente se o modo assistido por IA for chamado ao vivo (as respostas salvas da avaliação funcionam sem chave).

## Instalação

Clone o repositório e entre na pasta do projeto:

```powershell
git clone https://github.com/iagonmic/dw-ai.git
cd dw-ai
```

Se a versão `0.1.0` já estiver publicada como tag, selecione-a com:

```powershell
git checkout v0.1.0
```

Caso o uv ainda não esteja instalado, instale a versão utilizada para gerar o lock da versão acadêmica:

```powershell
python -m pip install "uv==0.11.30"
```

Crie o ambiente e instale exatamente as dependências registradas em `uv.lock`:

```powershell
uv sync --frozen --extra dev
```

O uv cria automaticamente o ambiente virtual `.venv`. A opção `--frozen` impede alterações silenciosas no lock durante a instalação.

Como alternativa, o projeto também pode ser instalado com `python -m pip install -e ".[dev]"`, mas esse caminho não utiliza as versões congeladas em `uv.lock`.

## Executando Uma Demonstração

Inicie o aplicativo:

```powershell
uv run --frozen streamlit run app.py
```

Depois que a interface for aberta:

1. **Fonte:** selecione um cenário de demonstração (varejo, universidade, saúde, AdventureWorks ou Olist) ou envie seus arquivos;
2. **Perfil:** examine tabelas, colunas, papéis e os relacionamentos encontrados;
3. **Modelo:** escolha na barra lateral o refinamento por IA (desligado, resposta salva da avaliação ou chamada ao vivo) e gere a proposta. O app mostra o que a IA mudou em relação às regras e se a trava estrutural descartou o plano;
4. **Validação:** execute o projeto dbt gerado no DuckDB, com os testes que ele declara;
5. **Projeto dbt:** veja os arquivos e baixe o ZIP.

O modo determinístico e as respostas salvas da avaliação não exigem chave de API.

## Executando Os Testes

Execute os testes no ambiente sincronizado pelo uv:

```powershell
uv run --frozen --extra dev python -m pytest -p no:cacheprovider -q
```

Na versão `0.2.0`, o resultado esperado é:

```text
25 passed
```

O tempo de execução pode variar conforme o computador.

## Configuração Opcional Da IA

A chave pode ser informada diretamente na interface do aplicativo. Para desenvolvimento local, também podem ser utilizadas variáveis de ambiente.

Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:DW_AI_OPENAI_MODEL = "gpt-4.1-mini"
$env:GROQ_API_KEY = "gsk_..."
$env:DW_AI_GROQ_MODEL = "llama-3.3-70b-versatile"
```

Linux ou macOS:

```bash
export OPENAI_API_KEY="sk-..."
export DW_AI_OPENAI_MODEL="gpt-4.1-mini"
export GROQ_API_KEY="gsk_..."
export DW_AI_GROQ_MODEL="llama-3.3-70b-versatile"
```

Não grave chaves reais no código, no README ou em arquivos versionados pelo Git.

## Fluxo Geral Do App

1. Escolher a entrada.
   O usuário envia arquivos ou carrega um conjunto de dados de exemplo.
2. Ingerir os dados no DuckDB.
   Os arquivos viram tabelas em um banco DuckDB em memória.
3. Criar o perfil do dataset.
   O app calcula contagem de linhas, tipos, nulos, distintos, amostras, chaves candidatas, identificadores, colunas temporais e relacionamentos prováveis.
4. Gerar o plano dimensional.
   As regras determinísticas propõem fatos, dimensões, medidas, grãos, datas, premissas e perguntas em aberto.
5. Refinar com IA, se estiver habilitada.
   O provedor recebe apenas metadados, amostras limitadas e o plano determinístico de fallback.
6. Exportar artefatos.
   O app gera arquivos SQL/YAML do dbt, diagramas Mermaid e um ZIP para download.

Arquivos personalizados e dados de exemplo aparecem juntos na interface, mas nunca são misturados na mesma execução. Quando o usuário envia arquivos, eles têm prioridade e o carregador de dados de exemplo é desativado.

## Entradas Suportadas

Entradas principais do MVP:

- CSV e TSV
- XLSX
- Parquet
- JSON e NDJSON

Famílias planejadas para o futuro:

- SQLite, MySQL, SQL Server, Oracle, ODBC/JDBC
- Avro, Delta Lake, Iceberg
- S3, GCS, Azure object storage
- Extratos de BI e catálogos governados

## Dados De Demonstração

Os cenários pequenos ficam em `test_data/`:

- Varejo: padrão claro de pedidos (`test_data/easy_retail`).
- Universidade: padrão de matrículas (`test_data/medium_university`).
- Saúde: padrão clínico e financeiro com vários fatos possíveis (`test_data/hard_healthcare`).

Cada tabela tem 20 linhas ou menos, mas há colunas suficientes para testar perfilamento, detecção de relacionamentos, datas e geração de dbt.

Dois cenários públicos ficam fora do git e são baixados à parte:

- AdventureWorks (fatia de vendas, 13 tabelas): `uv run --frozen python scripts/download_adventureworks.py`, que grava em `test_data/adventureworks_sales/`.
- Olist (comércio eletrônico real, 9 tabelas, Kaggle, CC BY-NC-SA 4.0): descompacte o zip de https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce em `test_data/olist/`.

## Avaliação

A avaliação contra modelos dimensionais de referência (gabaritos), com as 150 execuções com IA (3 modelos, 2 prompts, 5 cenários, 5 repetições), está em `evaluation/`. O passo a passo é `evaluation/METODO.md` e a tabela final, `evaluation/results/comparativo.md`.

## Modo Determinístico E Modo IA

O DW-AI sempre executa primeiro o caminho determinístico. Esse caminho:

- lê tabelas no DuckDB;
- calcula estatísticas e amostras limitadas;
- detecta chaves candidatas, identificadores, medidas numéricas, colunas temporais e relacionamentos prováveis;
- cria um modelo Kimball conservador com regras locais.

Se a IA estiver habilitada, o provedor recebe apenas metadados e amostras limitadas. O app informa explicitamente se o modelo exibido veio da IA ou do fallback determinístico, mostrando o provedor e o modelo usados ou o erro que causou o fallback.

### Cálculo da confiança

A confiança é calculada pelo aplicativo depois que o plano determinístico ou de IA é produzido. Ela não é uma probabilidade fornecida pelo modelo de linguagem e não utiliza mais valores fixos como `0.72` ou `0.8`.

A nota final é uma média ponderada de cinco componentes reproduzíveis:

- evidência dos relacionamentos (20%): confiança dos relacionamentos ajustada em direção a uma base conservadora quando a tabela de origem tem poucas linhas; datasets sem relacionamentos usam uma base conservadora;
- cobertura das fontes (20%): proporção das tabelas perfiladas representadas por fatos ou dimensões;
- qualidade da definição dos fatos (25%): validade da fonte, grão explícito, medidas, datas e vínculos esperados com dimensões;
- consistência das referências (25%): verifica se tabelas, colunas, medidas, datas, chaves naturais e dimensões referenciadas existem no perfil;
- controle de ambiguidades (10%): desconta perguntas não resolvidas, premissas adicionais, múltiplos candidatos a fato e grafos densos de relacionamentos que exigem mais revisão.

Cada componente e seu peso aparecem na interface Streamlit e são armazenados em `confidence_breakdown` no JSON gerado. A nota final é arredondada para três casas decimais.

Os planos determinístico e de IA usam exatamente a mesma fórmula. Se a IA validar o fallback sem mudanças semânticas relevantes, os dois planos podem corretamente ter a mesma confiança. Datasets ou planos diferentes também podem apresentar valores repetidos quando seus componentes forem iguais após o arredondamento; nesse caso, a repetição ocorre porque as evidências são equivalentes, e não porque o valor está fixo no código.

## Reprodutibilidade

Com a mesma versão do DW-AI, os mesmos arquivos de entrada e a mesma configuração, o modo determinístico deve produzir a mesma proposta. Para preservar uma execução, registre a versão ou o commit do DW-AI junto com o JSON e o ZIP gerados.

As respostas do modo assistido por IA podem variar mesmo quando provedor, modelo, temperatura e amostra são mantidos. Para documentar uma execução assistida, registre:

- versão ou commit do DW-AI;
- data e horário;
- provedor e modelo;
- temperatura e profundidade da amostra;
- JSON retornado;
- ZIP com os artefatos gerados.

A primeira avaliação usou a tag `v0.1.0`; a versão final do trabalho usa a tag `v0.2.0`, evitando que mudanças posteriores na branch principal alterem a versão utilizada como referência.

## Projeto dbt Gerado

O ZIP exportado inclui:

- `dbt_project.yml`
- `profiles.yml.example`
- `models/sources.yml`
- `models/staging/stg_*.sql`
- `models/marts/dim_*.sql`
- `models/marts/fct_*.sql`
- `models/marts/schema.yml`
- `diagram.mmd`
- `diagram_compact.mmd`
- `README.md`

O primeiro alvo dbt é DuckDB local. Adaptadores como PostgreSQL, BigQuery e Snowflake podem ser adicionados depois.

## Mapa Do Código

- `app.py`: entrada Streamlit. Controla sidebar, fontes de dados, prévia do perfil, geração do modelo, diagramas e download do ZIP.
- `dw_ai/models.py`: contratos Pydantic usados por todos os módulos. É o melhor arquivo para começar a entender as estruturas.
- `dw_ai/ingestion.py`: carrega arquivos no DuckDB.
- `dw_ai/profiling.py`: cria o perfil das tabelas e infere relacionamentos candidatos.
- `dw_ai/modelling.py`: gera o plano Kimball determinístico.
- `dw_ai/ai_agent.py`: camada opcional de refinamento com OpenAI ou Groq.
- `dw_ai/dbt_generator.py`: transforma o plano dimensional em arquivos dbt.
- `dw_ai/diagram.py`: gera diagramas Mermaid compactos e detalhados.
- `dw_ai/artifacts.py`: empacota os arquivos gerados em um ZIP em memória.
- `dw_ai/utils.py`: funções pequenas de nomes, quoting SQL e serialização.
- `tests/`: testes de regressão.
- `test_data/`: CSVs locais usados no demo e nos testes.
- `uv.lock`: versões exatas das dependências utilizadas na instalação reproduzível.

## Como O Código Executa

1. `app.py` chama `sidebar_config()` para coletar idioma, profundidade de amostra e configuração de IA.
2. `render_source_inputs()` mostra upload e dados de exemplo ao mesmo tempo.
3. `profile_selected_source()` escolhe upload ou dados de exemplo.
4. `dw_ai.ingestion` cria tabelas DuckDB e um `SourceRegistry`.
5. `dw_ai.profiling.profile_duckdb()` retorna um `DatasetProfile`.
6. `dw_ai.modelling.deterministic_model_plan()` cria o `ModelPlan` de fallback.
7. `dw_ai.ai_agent.generate_model_plan()` retorna um plano de IA ou o fallback.
8. `dw_ai.artifacts.build_artifact_zip()` gera dbt, diagramas e ZIP.
9. `app.py` guarda plano e ZIP no estado da sessão para exibição e download.

## Regras De Modelagem

- Fatos representam eventos mensuráveis e devem declarar o grão.
- Dimensões guardam contexto descritivo e usam chaves substitutas geradas.
- A dimensão de datas é criada quando colunas temporais aparecem em fatos.
- Colunas numéricas que não são identificadores viram candidatas a medidas.
- Números de pedido, nota, transação e códigos semelhantes podem virar dimensões degeneradas.
- Relacionamentos de baixa confiança viram premissas para revisão humana.

## Observações Sobre Português E Dados Acadêmicos

- `id_discente`, `id_disciplina`, `id_pessoa`, `codigo_disciplina` e `codigo_componente_curricular` são reconhecidos como padrões de identificadores.
- `ano`, `periodo`, `ano_ingresso`, `periodo_ingresso`, `ano_nascimento`, `ano_admissao` e `ano_desligamento` são sinais temporais.
- `matriculas` é tratado como nome transacional e pode virar candidato a fato.
- Sobreposição parcial de valores vira premissa com confiança em vez de relacionamento escondido.

## Meta Acadêmica

DW-AI investiga como perfilamento estrutural e assistência de IA podem reduzir o esforço manual de transformar dados operacionais em modelos dimensionais para data warehouses.

## Disponibilidade E Uso Acadêmico

O código-fonte e os conjuntos de demonstração estão disponíveis em [github.com/iagonmic/dw-ai](https://github.com/iagonmic/dw-ai). A versão correspondente à primeira avaliação acadêmica deve ser acessada pela tag `v0.1.0`.

Ao relatar resultados produzidos pelo aplicativo, informe a versão utilizada e considere as propostas como estruturas iniciais sujeitas à validação humana.
