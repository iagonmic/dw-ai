"""Run Claude models through the Claude Code command line (subscription), isolated.

Used only by the evaluation, to add Claude Opus as a ceiling without API cost.
The model receives exactly the same two messages as every other provider
(``dw_ai.ai_agent.build_messages``) and its answer goes through the same
validation (``plan_from_content``). Isolation:

* runs in an empty working directory (no repository, no reference models);
* ``--system-prompt`` replaces the Claude Code system prompt with the DW-AI one;
* ``--tools ""`` and ``--strict-mcp-config``: no tools and no MCP servers;
* ``--setting-sources ""``: no user, project or local settings;
* ``--no-session-persistence``: nothing is kept between calls;
* ``ANTHROPIC_API_KEY`` is removed from the environment so the call uses the
  subscription and never the paid API.

Known residue (declared in the method): Claude Code still prepends one fixed line
("You are a Claude agent, built on Anthropic's Claude Agent SDK.") and attaches the
account e-mail; neither carries information about the modelling task. The
temperature cannot be set from the command line (provider default, as GPT-6 Luna).
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from dw_ai.ai_agent import AIProviderConfig, _mark_deterministic, build_messages, plan_from_content
from dw_ai.models import DatasetProfile, ModelPlan

TIMEOUT_SECONDS = 15 * 60
FLAGS = [
    "--tools",
    "",
    "--strict-mcp-config",
    "--setting-sources",
    "",
    "--no-session-persistence",
    "--exclude-dynamic-system-prompt-sections",
    "--output-format",
    "json",
]


def generate(
    profile: DatasetProfile, fallback: ModelPlan, config: AIProviderConfig, raw_sink: dict, workdir: Path
) -> ModelPlan:
    system, user = (message["content"] for message in build_messages(profile, fallback, config.kimball_guidance))
    workdir.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items() if key not in {"ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"}}
    command = ["claude", "-p", "--model", config.resolved_model, "--system-prompt", system, *FLAGS]
    try:
        completed = subprocess.run(
            command, input=user, capture_output=True, text=True, cwd=workdir, env=env, timeout=TIMEOUT_SECONDS
        )
        envelope = json.loads(completed.stdout)
    except subprocess.TimeoutExpired:
        _mark_deterministic(fallback, "timeout: Claude CLI did not answer in time.", config)
        return fallback
    except json.JSONDecodeError:
        detail = (completed.stderr or completed.stdout).strip().splitlines()
        _mark_deterministic(fallback, f"connection: Claude CLI failed ({detail[-1][:200] if detail else 'no output'}).", config)
        return fallback
    if envelope.get("is_error"):
        _mark_deterministic(fallback, f"connection: Claude CLI error ({str(envelope.get('result'))[:200]}).", config)
        return fallback

    usage = envelope.get("usage") or {}
    content = envelope.get("result") or ""
    meta = {
        "provider": "Claude (assinatura, Claude Code CLI isolado)",
        "model": config.resolved_model,
        "response_id": envelope.get("session_id"),
        "prompt_tokens": (usage.get("input_tokens") or 0)
        + (usage.get("cache_read_input_tokens") or 0)
        + (usage.get("cache_creation_input_tokens") or 0),
        "completion_tokens": usage.get("output_tokens"),
    }
    raw_sink.update(
        {
            **meta,
            "temperature": None,
            "kimball_guidance": config.kimball_guidance,
            "cli_flags": FLAGS,
            "custo_referencia_api_usd": envelope.get("total_cost_usd"),
            "content": content,
        }
    )
    return plan_from_content(content, profile, fallback, config, meta, guard=False)
