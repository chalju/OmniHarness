"""Agent factory: wraps Deep Agents' create_deep_agent with YAML config injection.

Each agent gets its own model, system prompt, and tool set based on the
WorkflowConfig. This is the core of OmniHarness's persona-driven design.
"""

from __future__ import annotations

from typing import Any

from deepagents import create_deep_agent
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool

from omniharness.config import AgentConfig

# Registry of built-in Deep Agents tool names.
# Tools not in this set are treated as custom tools.
BUILTIN_TOOL_NAMES = frozenset({
    "read_file",
    "write_file",
    "edit_file",
    "execute",
    "glob",
    "grep",
    "ls",
    "write_todos",
    "task",
})


def create_agent(
    config: AgentConfig,
    extra_tools: list[BaseTool] | None = None,
) -> Any:
    """Create a Deep Agent from a YAML-driven AgentConfig.

    Args:
        config: Agent configuration (system prompt, model, temperature, tools).
        extra_tools: Additional custom LangChain tools to inject.

    Returns:
        A compiled LangGraph agent (Deep Agent) ready to invoke.
    """
    model = init_chat_model(config.model, temperature=config.temperature)
    tools = _resolve_tools(config.tools, extra_tools)

    return create_deep_agent(
        model=model,
        tools=tools,
        system_prompt=config.system_prompt,
    )


def create_chat_model(config: AgentConfig) -> BaseChatModel:
    """Create a chat model from agent config (for agents that don't need tools)."""
    return init_chat_model(config.model, temperature=config.temperature)


def _resolve_tools(
    tool_names: list[str],
    extra_tools: list[BaseTool] | None,
) -> list[BaseTool | str]:
    """Resolve tool names to tool objects.

    Built-in Deep Agents tools are passed as strings (Deep Agents resolves them).
    Custom tools are passed as BaseTool objects.
    """
    resolved: list[BaseTool | str] = []

    for name in tool_names:
        if name in BUILTIN_TOOL_NAMES:
            resolved.append(name)
        # else: custom tool — must be in extra_tools

    if extra_tools:
        resolved.extend(extra_tools)

    return resolved
