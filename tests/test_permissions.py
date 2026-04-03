"""Tests for the permission gate system."""

from omniharness.config import HITLConfig
from omniharness.permissions import classify_action
from omniharness.tools.registry import ToolRiskLevel, get_tool_risk


class TestToolRiskClassification:
    def test_low_risk_tools(self):
        assert get_tool_risk("read_file") == ToolRiskLevel.LOW
        assert get_tool_risk("glob") == ToolRiskLevel.LOW
        assert get_tool_risk("grep") == ToolRiskLevel.LOW
        assert get_tool_risk("ls") == ToolRiskLevel.LOW
        assert get_tool_risk("write_todos") == ToolRiskLevel.LOW

    def test_medium_risk_tools(self):
        assert get_tool_risk("write_file") == ToolRiskLevel.MEDIUM
        assert get_tool_risk("edit_file") == ToolRiskLevel.MEDIUM

    def test_high_risk_tools(self):
        assert get_tool_risk("execute") == ToolRiskLevel.HIGH
        assert get_tool_risk("task") == ToolRiskLevel.HIGH

    def test_unknown_tool_defaults_to_high(self):
        """Fail-closed: unknown tools are treated as HIGH risk."""
        assert get_tool_risk("unknown_tool") == ToolRiskLevel.HIGH
        assert get_tool_risk("rm_rf") == ToolRiskLevel.HIGH


class TestClassifyAction:
    def test_hitl_disabled_allows_everything(self):
        config = HITLConfig(enabled=False, require_approval_for=[])
        assert classify_action("execute", config) is True
        assert classify_action("write_file", config) is True
        assert classify_action("unknown", config) is True

    def test_low_risk_always_allowed(self):
        config = HITLConfig(enabled=True, require_approval_for=["execute"])
        assert classify_action("read_file", config) is True
        assert classify_action("glob", config) is True
        assert classify_action("grep", config) is True

    def test_high_risk_always_blocked(self):
        config = HITLConfig(enabled=True, require_approval_for=[])
        assert classify_action("execute", config) is False
        assert classify_action("task", config) is False

    def test_medium_risk_explicit_approval(self):
        config = HITLConfig(
            enabled=True,
            require_approval_for=["write_file"],
        )
        assert classify_action("write_file", config) is False

    def test_medium_risk_not_in_list_allowed(self):
        config = HITLConfig(
            enabled=True,
            require_approval_for=["execute"],
        )
        # write_file is MEDIUM risk but not in the explicit list
        assert classify_action("write_file", config) is True

    def test_unknown_tool_blocked(self):
        """Fail-closed: unknown tools require approval."""
        config = HITLConfig(enabled=True, require_approval_for=[])
        assert classify_action("my_custom_tool", config) is False
