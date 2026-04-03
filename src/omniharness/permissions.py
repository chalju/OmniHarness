"""Permission gate for tool execution.

Implements Claude Code's classifyYoloAction() pattern with fail-closed design:
unknown tools are blocked by default, and HIGH-risk tools always require
explicit user approval when HITL is enabled.
"""

from __future__ import annotations

from omniharness.config import HITLConfig
from omniharness.tools.registry import ToolRiskLevel, get_tool_risk


def classify_action(tool_name: str, config: HITLConfig) -> bool:
    """Determine if a tool can be auto-executed without user approval.

    Args:
        tool_name: Name of the tool to classify.
        config: HITL configuration.

    Returns:
        True if the tool can be auto-executed, False if approval is required.
    """
    # HITL disabled: all tools auto-approved
    if not config.enabled:
        return True

    risk = get_tool_risk(tool_name)

    # LOW risk: always auto-approved (read-only operations)
    if risk == ToolRiskLevel.LOW:
        return True

    # Explicitly listed in require_approval_for: needs approval
    if tool_name in config.require_approval_for:
        return False

    # HIGH risk: always needs approval (fail-closed)
    if risk == ToolRiskLevel.HIGH:
        return False

    # MEDIUM risk not in explicit list: auto-approved
    return True


def request_approval(tool_name: str, args: dict) -> bool:
    """Request user approval for a tool invocation via CLI.

    Args:
        tool_name: Name of the tool requiring approval.
        args: Arguments that will be passed to the tool.

    Returns:
        True if user approves, False if denied.
    """
    risk = get_tool_risk(tool_name)
    print(f"\n--- Approval Required ---")
    print(f"Tool: {tool_name} (risk: {risk.value})")
    print(f"Args: {args}")

    while True:
        response = input("Allow this action? [y/n]: ").strip().lower()
        if response in ("y", "yes"):
            return True
        if response in ("n", "no"):
            return False
        print("Please enter 'y' or 'n'.")
