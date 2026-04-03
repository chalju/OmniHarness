"""Tool registry with risk classification.

Inspired by Claude Code's classifyYoloAction() pattern:
every tool is assigned a risk level (LOW/MEDIUM/HIGH) that determines
whether HITL approval is required before execution.
"""

from __future__ import annotations

from enum import Enum


class ToolRiskLevel(Enum):
    """Risk classification for tools.

    LOW: Read-only operations, always auto-approved.
    MEDIUM: Write operations, approval depends on HITL config.
    HIGH: Destructive or external operations, always requires approval.
    """

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Default risk map for built-in Deep Agents tools.
# Custom tools default to HIGH (fail-closed design).
TOOL_RISK_MAP: dict[str, ToolRiskLevel] = {
    # LOW: read-only, no side effects
    "read_file": ToolRiskLevel.LOW,
    "glob": ToolRiskLevel.LOW,
    "grep": ToolRiskLevel.LOW,
    "ls": ToolRiskLevel.LOW,
    "write_todos": ToolRiskLevel.LOW,
    # MEDIUM: file modifications
    "write_file": ToolRiskLevel.MEDIUM,
    "edit_file": ToolRiskLevel.MEDIUM,
    # HIGH: shell execution, sub-agents
    "execute": ToolRiskLevel.HIGH,
    "task": ToolRiskLevel.HIGH,
}


def get_tool_risk(tool_name: str) -> ToolRiskLevel:
    """Get the risk level for a tool.

    Unknown tools default to HIGH (fail-closed design,
    matching Claude Code's security model).
    """
    return TOOL_RISK_MAP.get(tool_name, ToolRiskLevel.HIGH)
