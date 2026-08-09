# DW-AI

> Academic version `0.1.0`

DW-AI is a local Streamlit prototype that turns files containing operational data into an initial Kimball-style dimensional model proposal and a starter dbt project.

The application runs without AI through deterministic profiling and modelling rules. Optionally, an OpenAI or Groq integration can semantically review the proposal while keeping the deterministic result as a fallback. Generated proposals are starting points and must be reviewed before production use.

Portuguese version: [README.pt-BR.md](README.pt-BR.md)

## Requirements

- Git;
- Python 3.10 or newer;
- uv 0.11.30 or a compatible version;
- internet access for the initial dependency installation;
- an OpenAI or Groq API key only when using AI-assisted mode.

## Installation

Clone the repository and enter the project directory:

```powershell
git clone https://github.com/iagonmic/dw-ai.git
cd dw-ai
```

If version `0.1.0` has already been published as a tag, select it with:

```powershell
git checkout v0.1.0
```

If uv is not installed, install the version used to generate the academic release lock:

```powershell
python -m pip install "uv==0.11.30"
```

Create the environment and install the exact dependencies recorded in `uv.lock`:

```powershell
uv sync --frozen --extra dev
```

uv creates the `.venv` virtual environment automatically. The `--frozen` option prevents silent lock changes during installation.

Alternatively, the project can still be installed with `python -m pip install -e ".[dev]"`, but that path does not use the versions frozen in `uv.lock`.

## Running A Demonstration

Start the application:

```powershell
uv run --frozen streamlit run app.py
```

After the interface opens:

1. select the retail, university, or healthcare demonstration dataset;
2. keep AI disabled for the first run;
3. choose the sample depth;
4. generate the dimensional proposal;
5. inspect the profile, suggested relationships, facts, dimensions, and diagrams;
6. download the starter dbt project.

Deterministic mode does not require an API key and is the recommended way to verify the installation.

## Running Tests

Run the tests in the environment synchronized by uv:

```powershell
uv run --frozen --extra dev python -m pytest -p no:cacheprovider -q
```

For version `0.1.0`, the expected result is:

```text
12 passed
```

Execution time depends on the machine.

## Optional AI Configuration

An API key can be entered directly in the application interface. Environment variables can also be used for local development.

Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:DW_AI_OPENAI_MODEL = "gpt-4.1-mini"
$env:GROQ_API_KEY = "gsk_..."
$env:DW_AI_GROQ_MODEL = "llama-3.3-70b-versatile"
```

Linux or macOS:

```bash
export OPENAI_API_KEY="sk-..."
export DW_AI_OPENAI_MODEL="gpt-4.1-mini"
export GROQ_API_KEY="gsk_..."
export DW_AI_GROQ_MODEL="llama-3.3-70b-versatile"
```

Do not store real API keys in source code, README files, or Git-tracked files.

## App Workflow

1. Choose input data.
   Upload files or load one built-in demo dataset.
2. Ingest data into DuckDB.
   Files are normalized into an in-memory DuckDB database.
3. Profile the dataset.
   DW-AI calculates row counts, column types, null rates, distinct counts, samples, key candidates, identifier columns, temporal columns, and relationship candidates.
4. Generate a dimensional plan.
   Deterministic Kimball rules propose facts, dimensions, measures, grains, dates, assumptions, and unresolved questions.
5. Optionally refine with AI.
   If enabled and configured, the selected provider receives compact metadata, bounded samples, and the deterministic fallback plan.
6. Export artifacts.
   The app generates dbt SQL/YAML files, Mermaid diagrams, and a ZIP download.

Custom uploads and demo data are visible at the same time, but they are never mixed in one run. When files are uploaded, they take precedence and the demo-data loader is disabled.

## Supported Inputs

First-class MVP inputs:

- CSV and TSV
- XLSX
- Parquet
- JSON and NDJSON

Future-compatible input families:

- SQLite, MySQL, SQL Server, Oracle, ODBC/JDBC databases
- Avro, Delta Lake, Iceberg
- S3, GCS, Azure object storage
- BI extracts and governed catalog integrations

## Demo Data

Small sample scenarios live in `test_data/` so the app can be tested without private data:

- Retail: clear retail orders pattern (`test_data/easy_retail`).
- University: university enrollment pattern (`test_data/medium_university`).
- Healthcare: clinical and billing pattern with several plausible facts (`test_data/hard_healthcare`).

Each table has 20 rows or fewer, but the files include enough columns to exercise profiling, relationship detection, temporal detection, and dbt generation.

## Deterministic Mode And AI Mode

DW-AI always runs deterministic profiling and modelling first. That path:

- reads tables into DuckDB;
- calculates statistics and bounded samples;
- detects candidate keys, identifiers, numeric measures, temporal columns, and likely relationships;
- builds a conservative Kimball model from local rules.

If AI is enabled, the selected provider receives metadata and bounded samples only. The app explicitly shows whether the returned model came from AI or the deterministic fallback, including the provider and model used or the fallback error.

Practical tradeoff:

- Without AI: fast, reproducible, private by default, and good for smoke tests.
- With AI: better explanations and business-language interpretation, but dependent on provider access and still requiring human review.

### Confidence calculation

Confidence is calculated by the application after either the deterministic or AI plan is produced. It is not a probability supplied by the language model and it no longer uses fixed `0.72` or `0.8` defaults.

The final score is a weighted average of five reproducible components:

- relationship evidence (20%): detected relationship confidence adjusted toward a conservative prior when the supporting source table has few rows; datasets without relationships use a conservative baseline;
- source coverage (20%): proportion of profiled source tables represented by facts or dimensions;
- fact-definition quality (25%): source validity, explicit grain, measures, dates, and expected dimension links;
- reference consistency (25%): whether referenced tables, columns, measures, dates, natural keys, and dimensions exist in the profile;
- ambiguity control (10%): deductions for unresolved questions, additional assumptions, multiple fact candidates, and dense relationship graphs that require more review.

Each component and its weight are shown in the Streamlit interface and stored in `confidence_breakdown` in the generated JSON. The score is rounded to three decimal places.

Deterministic and AI plans use exactly the same formula. If AI validates the fallback without meaningful semantic changes, both plans may correctly have the same confidence. Different datasets or plans can also produce repeated values when their component scores are identical after rounding; in that case the value is repeated because the evidence is equivalent, not because it is hardcoded.

## Reproducibility

With the same DW-AI version, input files, and configuration, deterministic mode should produce the same proposal. To preserve a run, record the DW-AI version or commit together with the generated JSON and ZIP files.

AI-assisted responses may vary even when provider, model, temperature, and sample depth remain unchanged. To document an assisted run, record:

- DW-AI version or commit;
- date and time;
- provider and model;
- temperature and sample depth;
- returned JSON;
- ZIP containing the generated artifacts.

The source used in the academic evaluation should be identified by the `v0.1.0` tag so later changes to the main branch do not alter the referenced version.

## Generated dbt Project

The exported ZIP includes:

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

The first dbt target is local DuckDB. Other adapters such as PostgreSQL, BigQuery, and Snowflake can be added later.

## Architecture

```mermaid
flowchart TD
    A[Files or Demo Data] --> B[DuckDB ingestion]
    B --> C[Dataset profiler]
    C --> D[Deterministic Kimball rules]
    D --> E{AI enabled?}
    E -->|No| F[Model plan]
    E -->|Yes| G[OpenAI-compatible provider]
    G --> F
    F --> H[dbt project files]
    F --> I[Mermaid diagrams]
    H --> J[ZIP download]
    I --> J
```

## Code Map

- `app.py`: Streamlit entrypoint. It renders the sidebar, source selection, profiling preview, model generation button, diagrams, and ZIP download.
- `dw_ai/models.py`: Pydantic contracts shared by all stages. Read this first to understand the data structures.
- `dw_ai/ingestion.py`: Loads files into DuckDB and records source metadata.
- `dw_ai/profiling.py`: Profiles tables and infers relationship candidates.
- `dw_ai/modelling.py`: Builds the deterministic Kimball model plan.
- `dw_ai/ai_agent.py`: Optional OpenAI/Groq refinement layer with deterministic fallback.
- `dw_ai/dbt_generator.py`: Converts a model plan into dbt project files.
- `dw_ai/diagram.py`: Renders compact and detailed Mermaid diagrams.
- `dw_ai/artifacts.py`: Packages generated files into an in-memory ZIP.
- `dw_ai/utils.py`: Small naming, SQL quoting, and serialization helpers.
- `tests/`: Regression tests for ingestion, profiling, modelling, AI provider selection, demo data, and artifact generation.
- `test_data/`: Local CSV scenarios used by the demo-data workflow and tests.
- `uv.lock`: Exact dependency versions used by the reproducible installation workflow.

## How The Code Runs

The main runtime path is:

1. `app.py` calls `sidebar_config()` to collect language, sample depth, and AI settings.
2. `render_source_inputs()` shows custom upload and demo-data controls together.
3. `profile_selected_source()` routes to `profile_uploads()` or `profile_demo()`.
4. `dw_ai.ingestion` creates DuckDB tables and a `SourceRegistry`.
5. `dw_ai.profiling.profile_duckdb()` returns a `DatasetProfile`.
6. `dw_ai.modelling.deterministic_model_plan()` creates the fallback `ModelPlan`.
7. `dw_ai.ai_agent.generate_model_plan()` returns either an AI plan or the fallback plan.
8. `dw_ai.artifacts.build_artifact_zip()` calls the dbt and diagram generators and packages the result.
9. `app.py` stores the plan and ZIP bytes in Streamlit session state for display and download.

## Modelling Rules

- Facts represent measurable business events and must state their grain.
- Dimensions hold descriptive context and use generated surrogate keys.
- Date dimensions are generated when temporal fact columns are detected.
- Numeric non-identifier columns become measure candidates.
- Order numbers, invoice numbers, transaction codes, and similar identifiers may become degenerate dimensions.
- Low-confidence joins become assumptions instead of hidden fake relationships.

## Portuguese And Academic Data Notes

DW-AI includes explicit support for common Portuguese identifiers and academic terms:

- `id_discente`, `id_disciplina`, `id_pessoa`, `codigo_disciplina`, and `codigo_componente_curricular` are recognized as identifier patterns.
- `ano`, `periodo`, `ano_ingresso`, `periodo_ingresso`, `ano_nascimento`, `ano_admissao`, and `ano_desligamento` are treated as temporal signals.
- `matriculas` is treated as a transaction-like table name and can become a fact candidate.
- Partial value overlap is recorded as an assumption with confidence instead of being hidden.

## Development Notes

- Keep source selection deterministic: custom uploads override demo data.
- Keep AI optional: tests and demos should work without API keys.
- Keep generated artifacts plain text where possible so users can inspect and edit them.
- Add tests when changing ingestion, profiling, relationship inference, modelling rules, or generated dbt output.

## Academic Goal

DW-AI explores how structural profiling and AI assistance can reduce the manual effort of transforming operational data into dimensional data warehouse models.

## Availability And Academic Use

Source code and demonstration datasets are available at [github.com/iagonmic/dw-ai](https://github.com/iagonmic/dw-ai). The version associated with the first academic evaluation should be accessed through the `v0.1.0` tag.

When reporting results produced by the application, state the version used and treat the proposals as initial structures subject to human validation.
