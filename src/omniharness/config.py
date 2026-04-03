"""YAML configuration loader for OmniHarness.

Supports dynamic persona injection: agent behavior is controlled via YAML
config files, not hardcoded prompts.
"""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class AgentConfig(BaseModel):
    """Configuration for a single agent (Planner, Worker, or Reviewer)."""

    system_prompt: str
    model: str = "openai:gpt-4o"
    temperature: float = 0.0
    tools: list[str] = Field(default_factory=list)


class HITLConfig(BaseModel):
    """Human-in-the-Loop configuration."""

    enabled: bool = True
    require_approval_for: list[str] = Field(
        default_factory=lambda: ["execute", "write_file"]
    )


class WorkflowConfig(BaseModel):
    """Top-level workflow configuration loaded from YAML."""

    planner: AgentConfig
    worker: AgentConfig
    reviewer: AgentConfig
    max_retries: int = 3
    hitl: HITLConfig = Field(default_factory=HITLConfig)


def load_config(path: str | Path) -> WorkflowConfig:
    """Load a WorkflowConfig from a YAML file.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        Parsed and validated WorkflowConfig.

    Raises:
        FileNotFoundError: If the config file does not exist.
        yaml.YAMLError: If the file is not valid YAML.
        pydantic.ValidationError: If the YAML content doesn't match the schema.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path) as f:
        raw = yaml.safe_load(f)

    return WorkflowConfig(**raw)
