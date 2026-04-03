"""Shared test fixtures for OmniHarness."""

from __future__ import annotations

from pathlib import Path

import pytest

from omniharness.config import AgentConfig, HITLConfig, WorkflowConfig


@pytest.fixture
def sample_agent_config() -> AgentConfig:
    return AgentConfig(
        system_prompt="You are a test agent.",
        model="openai:gpt-4o",
        temperature=0,
        tools=["read_file", "write_file"],
    )


@pytest.fixture
def sample_workflow_config() -> WorkflowConfig:
    return WorkflowConfig(
        planner=AgentConfig(
            system_prompt="You are a Planner.",
            model="openai:gpt-4o",
            temperature=0,
            tools=["write_todos"],
        ),
        worker=AgentConfig(
            system_prompt="You are a Worker.",
            model="openai:gpt-4o",
            temperature=0.3,
            tools=["read_file", "write_file"],
        ),
        reviewer=AgentConfig(
            system_prompt="You are a Reviewer.",
            model="openai:gpt-4o",
            temperature=0,
            tools=[],
        ),
        max_retries=3,
        hitl=HITLConfig(enabled=True, require_approval_for=["execute"]),
    )


@pytest.fixture
def configs_dir() -> Path:
    return Path(__file__).parent.parent / "configs"
