"""Tests for the agent factory."""

from omniharness.agents.factory import BUILTIN_TOOL_NAMES, _resolve_tools


class TestResolveTools:
    def test_builtin_tools_passed_as_strings(self):
        tools = _resolve_tools(["read_file", "glob"], None)
        assert tools == ["read_file", "glob"]

    def test_unknown_tools_filtered_out(self):
        tools = _resolve_tools(["read_file", "nonexistent_tool"], None)
        # nonexistent_tool is not in BUILTIN_TOOL_NAMES, so it's skipped
        assert tools == ["read_file"]

    def test_extra_tools_appended(self):
        class MockTool:
            name = "my_tool"

        mock = MockTool()
        tools = _resolve_tools(["glob"], [mock])
        assert len(tools) == 2
        assert tools[0] == "glob"
        assert tools[1] is mock

    def test_empty_tools(self):
        tools = _resolve_tools([], None)
        assert tools == []

    def test_all_builtin_names_recognized(self):
        for name in BUILTIN_TOOL_NAMES:
            tools = _resolve_tools([name], None)
            assert name in tools
