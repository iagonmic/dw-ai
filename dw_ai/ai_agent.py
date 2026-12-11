"""Optional AI refinement for deterministic model plans.

DW-AI always creates a deterministic fallback first. This module only asks an
OpenAI-compatible provider to refine that plan, and returns the fallback if the
provider is disabled, unavailable, or returns invalid JSON.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

from pydantic import ValidationError

from dw_ai.confidence import calibrate_plan_confidence
from dw_ai.models import DatasetProfile, ModelPlan
from dw_ai.utils import model_to_dict
from dw_ai.validation import blocking_plan_errors

OPENAI_DEFAULT_MODEL = os.getenv("DW_AI_OPENAI_MODEL", "gpt-4.1-mini")
GROQ_DEFAULT_MODEL = os.getenv("DW_AI_GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

# OpenAI-compatible providers: display name, environment variable for the key,
# base URL (None = OpenAI) and default model.
PROVIDERS = {
    "openai": ("OpenAI", "OPENAI_API_KEY", None, OPENAI_DEFAULT_MODEL),
    "groq": ("Groq", "GROQ_API_KEY", GROQ_BASE_URL, GROQ_DEFAULT_MODEL),
    "deepseek": ("DeepSeek", "DEEPSEEK_API_KEY", "https://api.deepseek.com", os.getenv("DW_AI_DEEPSEEK_MODEL", "deepseek-chat")),
    # Evaluation only: Claude through the Claude Code command line (subscription), see evaluation/claude_cli.py.
    "claude-cli": ("Claude (CLI)", "", None, "claude-opus-5-5"),
    "nous": (
        "Nous Portal",
        "NOUS_API_KEY",
        "https://inference-api.nousresearch.com/v1",
        os.getenv("DW_AI_NOUS_MODEL", "Hermes-4-405B"),
    ),
}

# v0.2.0: explicit Kimball guidance added after the evaluation against reference
# models showed what the v0.1.0 prompt never asked for.
MODELLING_GUIDANCE = (
    "Kimball rules to apply: "
    "(1) Dimensions may be derived from columns of another table when no table exists for them: "
    "a promotion dimension from a coupon or promotion code, an academic or fiscal period dimension "
    "from year and term columns, an entity whose code, name and category repeat inside a transaction "
    "table, or a junk dimension that groups low-cardinality flags "
    "and status codes. For a derived dimension set source_table to the table that holds the columns, "
    "natural_key to its identifying column (null for a junk dimension) and columns to all its columns; "
    "reference it from the fact through one of those columns. "
    "(2) For every measure fill facts[].measure_additivity with additive, semi_additive or "
    "non_additive: unit prices, rates, percentages, grades, scores and lab values are non_additive; "
    "balances and stock levels are semi_additive. "
    "(3) List every business date of a fact in date_columns (one date role each); the application "
    "joins each role to dim_date, so never put dim_date in facts[].dimensions. Audit timestamps such "
    "as created_at and updated_at are not business dates. Integer year or term columns are not dates. "
    "(4) Reference each dimension from a fact at most once per source column. "
    "(5) Do not turn tables that describe planning or configuration (not events) into facts."
)


@dataclass(frozen=True)
class AIProviderConfig:
    """Runtime-only configuration for the local AI provider selected in the UI."""

    provider: str = "openai"
    api_key: str | None = None
    model: str | None = None
    # None = provider default (some reasoning models, e.g. GPT-6 Luna, reject any other value).
    temperature: float | None = 0.1
    # v0.2.0 Kimball rules in the system prompt; False reproduces the v0.1.0 prompt (ablation).
    kimball_guidance: bool = True

    @property
    def normalized_provider(self) -> str:
        return self.provider.strip().lower()

    @property
    def _spec(self) -> tuple[str, str, str | None, str]:
        return PROVIDERS.get(self.normalized_provider, PROVIDERS["openai"])

    @property
    def display_name(self) -> str:
        return self._spec[0]

    @property
    def default_model(self) -> str:
        return self._spec[3]

    @property
    def resolved_api_key(self) -> str | None:
        if self.api_key:
            return self.api_key.strip()
        return os.getenv(self._spec[1])

    @property
    def resolved_model(self) -> str:
        return (self.model or self.default_model).strip()

    @property
    def base_url(self) -> str | None:
        return self._spec[2]


def list_provider_models(config: AIProviderConfig) -> list[str]:
    """Fetch available models from the selected provider when its API supports listing."""
    api_key = config.resolved_api_key
    if not api_key:
        return []

    from openai import OpenAI

    client = _build_client(config, api_key)
    models = client.models.list()
    model_ids = sorted(
        {
            model.id
            for model in getattr(models, "data", [])
            if getattr(model, "id", None)
        }
    )
    return model_ids


NO_KEY_ERROR = "No API key was provided."


SYSTEM_PROMPT_BASE = (
    "You are a senior analytics engineer. Generate a Kimball dimensional model plan. "
    "Return only JSON matching the provided schema keys. Prefer conservative joins and "
    "state assumptions when confidence is low. Preserve source table and column identifiers "
    "exactly, but write ALL generated explanatory text in English, regardless of the source "
    "language or user-interface language. Use dbt model prefixes like dim_ and fct_. "
    "Independently reassess the fallback instead of copying it. Identify actual ambiguities "
    "explicitly; the application will calculate confidence from objective evidence. Write a dataset-specific rationale that names concrete "
    "source tables or columns and explains your semantic decisions. Write rationale, "
    "descriptions, grains, assumptions, and unresolved questions in English. Do not make "
    "arbitrary structural changes merely to differ from a sound fallback plan."
)


OUTPUT_FORMAT = {
    "facts": [
        {
            "name": "fct_<name>",
            "source_table": "<source table>",
            "grain": "<one row per ...>",
            "measures": ["<numeric column of source_table>"],
            "measure_additivity": {"<measure column>": "additive | semi_additive | non_additive"},
            "degenerate_dimensions": ["<column of source_table>"],
            "dimensions": [{"dimension": "<name of a dimension listed below>", "source_column": "<column of source_table>"}],
            "date_columns": ["<date column of source_table>"],
            "description": "<text>",
        }
    ],
    "dimensions": [
        {
            "name": "dim_<name>",
            "source_table": "<source table>",
            "natural_key": "<column of source_table>",
            "surrogate_key": "<name>_key",
            "columns": ["<column of source_table>"],
            "description": "<text>",
        }
    ],
    "date_dimension": "true | false",
    "assumptions": ["<text>"],
    "unresolved_questions": ["<text>"],
    "rationale": "<text>",
}


def build_messages(profile: DatasetProfile, fallback: ModelPlan, kimball_guidance: bool = True) -> list[dict[str, str]]:
    """System and user messages sent to every provider (identical across models)."""
    system = SYSTEM_PROMPT_BASE + (" " + MODELLING_GUIDANCE if kimball_guidance else "")
    user = json.dumps(
        {
            "dataset_profile": _compact_profile(profile),
            "fallback_plan": _plan_payload(fallback),
            "output_language": "English",
            # v0.2.0: the exact answer shape. Before, the only example was the fallback plan,
            # and when it had no fact-to-dimension links (Olist) every model wrote the links
            # as plain strings and the answer was rejected. Format only, no modelling advice.
            "output_format": OUTPUT_FORMAT,
            "required_keys": [
                "facts",
                "dimensions",
                "date_dimension",
                "assumptions",
                "unresolved_questions",
                "rationale",
            ],
        },
        default=str,
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def plan_from_content(
    content: str,
    profile: DatasetProfile,
    fallback: ModelPlan,
    config: AIProviderConfig,
    meta: dict | None = None,
    guard: bool = True,
) -> ModelPlan:
    """Validate a provider answer and turn it into a plan, or fall back to the rules.

    Shared by every provider (API or command line) so all answers go through the
    same validation, and used to re-score saved answers without a new call.
    """
    meta = meta or {}
    try:
        ai_plan = ModelPlan.model_validate_json(_extract_json(content))
    except Exception as exc:  # noqa: BLE001
        _mark_deterministic(fallback, _safe_error(exc), config)
        return fallback
    if not ai_plan.facts:
        _mark_deterministic(fallback, "The AI response did not contain any fact tables.", config)
        return fallback
    ai_plan.generation_method = "ai"
    ai_plan.ai_provider = meta.get("provider") or config.display_name
    ai_plan.ai_model = meta.get("model") or config.resolved_model
    ai_plan.ai_response_id = meta.get("response_id")
    ai_plan.ai_prompt_tokens = meta.get("prompt_tokens")
    ai_plan.ai_completion_tokens = meta.get("completion_tokens")
    ai_plan.ai_error = None
    # v0.2.0 guard: an AI plan that would generate broken dbt models is discarded.
    errors = blocking_plan_errors(ai_plan, profile) if guard else []
    if errors:
        details = "; ".join(f"{e['modelo']}: {e['detalhe']}" for e in errors[:5])
        _mark_deterministic(fallback, f"AI plan rejected by structural validation ({details}).", config)
        return fallback
    return calibrate_plan_confidence(profile, ai_plan)


def _extract_json(content: str) -> str:
    """Accept a bare JSON object or one wrapped in a Markdown code fence."""
    text = content.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text
        text = text.rsplit("```", 1)[0]
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1] if start != -1 and end != -1 else text


def generate_model_plan(
    profile: DatasetProfile,
    fallback: ModelPlan,
    enabled: bool = True,
    provider_config: AIProviderConfig | None = None,
    output_language: str = "English",
    guard: bool = True,
    raw_sink: dict | None = None,
) -> ModelPlan:
    """Ask the selected AI provider for an English semantic refinement and record the call."""
    config = provider_config or AIProviderConfig()
    api_key = config.resolved_api_key
    if not enabled:
        _mark_deterministic(fallback)
        return fallback
    if not api_key:
        _mark_deterministic(fallback, NO_KEY_ERROR, config)
        return fallback

    try:
        client = _build_client(config, api_key)
        sampling = {} if config.temperature is None else {"temperature": config.temperature}
        response = client.chat.completions.create(
            model=config.resolved_model,
            **sampling,
            response_format={"type": "json_object"},
            messages=build_messages(profile, fallback, config.kimball_guidance),
        )
    except Exception as exc:
        _mark_deterministic(fallback, _safe_error(exc), config)
        return fallback

    content = response.choices[0].message.content or "{}"
    usage = getattr(response, "usage", None)
    meta = {
        "provider": config.display_name,
        "model": getattr(response, "model", None) or config.resolved_model,
        "response_id": getattr(response, "id", None),
        "prompt_tokens": getattr(usage, "prompt_tokens", None),
        "completion_tokens": getattr(usage, "completion_tokens", None),
    }
    if raw_sink is not None:
        # Keep the exact provider answer (even if it fails validation) so the
        # evaluation can be re-scored without paying for a new call.
        raw_sink.update(
            {
                **meta,
                "temperature": config.temperature,
                "kimball_guidance": config.kimball_guidance,
                "content": content,
            }
        )
    return plan_from_content(content, profile, fallback, config, meta, guard)


def _mark_deterministic(
    plan: ModelPlan,
    error: str | None = None,
    config: AIProviderConfig | None = None,
) -> None:
    plan.generation_method = "deterministic"
    plan.ai_provider = config.display_name if config else None
    plan.ai_model = config.resolved_model if config else None
    plan.ai_response_id = None
    plan.ai_prompt_tokens = None
    plan.ai_completion_tokens = None
    plan.ai_error = error


def _safe_error(exc: Exception) -> str:
    """Return a concise provider error without copying request data or credentials."""
    if isinstance(exc, ValidationError):
        return "The AI provider returned JSON that does not match the dimensional-model schema."
    message = str(exc).strip().replace("\n", " ")
    return message[:500] or exc.__class__.__name__


def _build_client(config: AIProviderConfig, api_key: str):
    from openai import OpenAI

    if config.base_url:
        return OpenAI(api_key=api_key, base_url=config.base_url)
    return OpenAI(api_key=api_key)


def _compact_profile(profile: DatasetProfile) -> dict:
    """Keep semantic signals while staying below provider request-token limits."""
    return {
        "tables": [
            {
                "name": table.name,
                "row_count": table.row_count,
                "columns": [
                    {
                        "name": column.name,
                        "data_type": column.data_type,
                        "null_rate": column.null_rate,
                        "distinct_count": column.distinct_count,
                        "is_numeric": column.is_numeric,
                        "is_temporal": column.is_temporal,
                        "is_identifier": column.is_identifier,
                        "is_candidate_key": column.is_candidate_key,
                        "sample_values": column.sample_values[:2],
                    }
                    for column in table.columns
                ],
            }
            for table in profile.tables
        ],
        "relationships": [model_to_dict(relationship) for relationship in profile.relationships],
    }


def _plan_payload(plan: ModelPlan) -> dict:
    data = model_to_dict(plan)
    return {
        key: data[key]
        for key in (
            "facts",
            "dimensions",
            "date_dimension",
            "assumptions",
            "unresolved_questions",
        )
    }
