# WHY THIS FILE EXISTS:
# Phase 6.1.2 — Versioned Jinja2 + YAML Prompt Template Registry.
# Treats prompts as version-controlled artifacts: stores prompts in external
# .yaml files with semantic versions, selects either an explicit version or the
# latest semver, renders with Jinja2 StrictUndefined (failing loud on missing vars),
# and invokes Gemini across v1.0.0 vs v2.0.0.

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv
from jinja2 import Environment, StrictUndefined, UndefinedError
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"
PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"


@dataclass(frozen=True)
class PromptSpec:
    """Versioned prompt definition loaded from YAML."""

    name: str
    version: str
    description: str
    system_template: str
    user_template: str


def _parse_semver(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.strip().split("."))


def load_prompt(name: str, version: str | None = None, prompts_dir: Path = PROMPTS_DIR) -> PromptSpec:
    """Load a named prompt by exact version or highest semantic version."""
    candidates: list[PromptSpec] = []
    for path in sorted(prompts_dir.glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if raw and raw.get("name") == name:
            candidates.append(
                PromptSpec(
                    name=str(raw["name"]),
                    version=str(raw["version"]),
                    description=str(raw.get("description", "")),
                    system_template=str(raw["system_template"]),
                    user_template=str(raw["user_template"]),
                )
            )
    if not candidates:
        raise FileNotFoundError(f"No YAML templates found for prompt '{name}' in {prompts_dir}")

    if version is not None:
        for spec in candidates:
            if spec.version == version:
                return spec
        raise KeyError(f"Prompt '{name}' version '{version}' not found.")

    return max(candidates, key=lambda spec: _parse_semver(spec.version))


def render_prompt(spec: PromptSpec, **variables) -> tuple[str, str]:
    """Render system and user prompts using Jinja2 StrictUndefined."""
    env = Environment(undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    system_text = env.from_string(spec.system_template).render(**variables).strip()
    user_text = env.from_string(spec.user_template).render(**variables).strip()
    return system_text, user_text


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    # 1. Verify StrictUndefined fails loudly when a required template variable is omitted.
    v2 = load_prompt("incident_triage")  # auto-picks latest (2.0.0)
    assert v2.version == "2.0.0"
    try:
        render_prompt(v2, team_name="PulseAPI", audience="Engineers")  # missing alert_text & include_owner
    except UndefinedError as exc:
        print(f"StrictUndefined guard OK: {exc}")

    # 2. Render v1.0.0 vs v2.0.0 on the same payload and compare outputs.
    v1 = load_prompt("incident_triage", version="1.0.0")
    vars_payload = {
        "team_name": "PulseAPI Core",
        "audience": "On-Call Engineering",
        "alert_text": "eu-west-1 webhook delivery latency jumped to 6.8s (>5s timeout), filling DLQ.",
        "max_bullets": 2,
        "include_owner": True,
    }

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)

    for spec in (v1, v2):
        sys_msg, usr_msg = render_prompt(spec, **vars_payload)
        resp = llm.invoke([SystemMessage(content=sys_msg), HumanMessage(content=usr_msg)])
        print(f"\n=== Prompt {spec.name} v{spec.version} ===")
        print(resp.content)


if __name__ == "__main__":
    main()
