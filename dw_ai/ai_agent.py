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

OPENAI_DEFAULT_MODEL = os.getenv("DW_AI_OPENAI_MODEL", "gpt-4.1-mini")
GROQ_DEFAULT_MODEL = os.getenv("DW_AI_GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"


@dataclass(frozen=True)
class AIProviderConfig:
    """Runtime-only configuration for the local AI provider selected in the UI."""

    provider: str = "openai"
    api_key: str | None = None
    model: str | None = None

    @property
    def normalized_provider(self) -> str:
        return self.provider.strip().lower()

    @property
    def display_name(self) -> str:
        return "Groq" if self.normalized_provider == "groq" else "OpenAI"

    @property
    def default_model(self) -> str:
        return GROQ_DEFAULT_MODEL if self.normalized_provider == "groq" else OPENAI_DEFAULT_MODEL

    @property
    def resolved_api_key(self) -> str | None:
        if self.api_key:
            return self.api_key.strip()
        env_name = "GROQ_API_KEY" if self.normalized_provider == "groq" else "OPENAI_API_KEY"
        return os.getenv(env_name)

    @property
    def resolved_model(self) -> str:
        return (self.model or self.default_model).strip()

    @property
    def base_url(self) -> str | None:
        return GROQ_BASE_URL if self.normalized_provider == "groq" else None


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


def generate_model_plan(
    profile: DatasetProfile,
    fallback: ModelPlan,
    enabled: bool = True,
    provider_config: AIProviderConfig | None = None,
    output_language: str = "English",
) -> ModelPlan:
    """Ask the selected AI provider for an English semantic refinement and record the call."""
    config = provider_config or AIProviderConfig()
    api_key = config.resolved_api_key
    if not enabled:
        _mark_deterministic(fallback)
        return fallback
    if not api_key:
        _mark_deterministic(fallback, "No API key was provided.", config)
        return fallback

    try:
        client = _build_client(config, api_key)
        response = client.chat.completions.create(
            model=config.resolved_model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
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
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "dataset_profile": _compact_profile(profile),
                            "fallback_plan": _plan_payload(fallback),
                            "output_language": "English",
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
                    ),
                },
            ],
        )
        content = response.choices[0].message.content or "{}"
        ai_plan = ModelPlan.model_validate_json(content)
        if not ai_plan.facts:
            _mark_deterministic(fallback, "The AI response did not contain any fact tables.", config)
            return fallback
        ai_plan.generation_method = "ai"
        ai_plan.ai_provider = config.display_name
        ai_plan.ai_model = getattr(response, "model", None) or config.resolved_model
        ai_plan.ai_response_id = getattr(response, "id", None)
        usage = getattr(response, "usage", None)
        ai_plan.ai_prompt_tokens = getattr(usage, "prompt_tokens", None)
        ai_plan.ai_completion_tokens = getattr(usage, "completion_tokens", None)
        ai_plan.ai_error = None
        return calibrate_plan_confidence(profile, ai_plan)
    except Exception as exc:
        _mark_deterministic(fallback, _safe_error(exc), config)
        return fallback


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
