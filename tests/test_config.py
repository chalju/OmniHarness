"""Tests for YAML configuration loading."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from omniharness.config import (
    AgentConfig,
    HITLConfig,
    WorkflowConfig,
    load_config,
)


class TestAgentConfig:
    def test_defaults(self):
        config = AgentConfig(system_prompt="Test prompt")
        assert config.model == "openai:gpt-4o"
        assert config.temperature == 0.0
        assert config.tools == []

    def test_custom_values(self):
        config = AgentConfig(
            system_prompt="Custom",
            model="anthropic:claude-sonnet-4-20250514",
            temperature=0.5,
            tools=["read_file", "execute"],
        )
        assert config.model == "anthropic:claude-sonnet-4-20250514"
        assert config.temperature == 0.5
        assert len(config.tools) == 2


class TestHITLConfig:
    def test_defaults(self):
        config = HITLConfig()
        assert config.enabled is True
        assert "execute" in config.require_approval_for
        assert "write_file" in config.require_approval_for

    def test_disabled(self):
        config = HITLConfig(enabled=False, require_approval_for=[])
        assert config.enabled is False


class TestWorkflowConfig:
    def test_defaults(self):
        config = WorkflowConfig(
            planner=AgentConfig(system_prompt="Plan"),
            worker=AgentConfig(system_prompt="Work"),
            reviewer=AgentConfig(system_prompt="Review"),
        )
        assert config.max_retries == 3
        assert config.hitl.enabled is True


class TestLoadConfig:
    def test_load_default_config(self, configs_dir: Path):
        config_path = configs_dir / "default.yaml"
        if config_path.exists():
            config = load_config(config_path)
            assert config.planner.system_prompt
            assert config.worker.system_prompt
            assert config.reviewer.system_prompt
            assert config.max_retries == 3

    def test_load_persona_configs(self, configs_dir: Path):
        personas_dir = configs_dir / "personas"
        if personas_dir.exists():
            for yaml_file in personas_dir.glob("*.yaml"):
                config = load_config(yaml_file)
                assert config.planner.system_prompt
                assert config.worker.system_prompt
                assert config.reviewer.system_prompt

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_config("nonexistent.yaml")

    def test_load_from_string(self):
        yaml_content = """
planner:
  system_prompt: "Plan things"
  model: "openai:gpt-4o"
worker:
  system_prompt: "Do things"
  model: "openai:gpt-4o"
reviewer:
  system_prompt: "Review things"
  model: "openai:gpt-4o"
max_retries: 5
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(yaml_content)
            f.flush()
            config = load_config(f.name)

        assert config.planner.system_prompt == "Plan things"
        assert config.max_retries == 5
