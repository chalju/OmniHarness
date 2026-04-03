"""Tests for the Planner agent node."""

from omniharness.agents.planner import _parse_plan
from omniharness.state import SubTask


class TestParsePlan:
    def test_parse_json_array(self):
        content = '[{"description": "Research topic"}, {"description": "Write draft"}]'
        plan = _parse_plan(content)
        assert len(plan) == 2
        assert plan[0].description == "Research topic"
        assert plan[1].description == "Write draft"
        assert all(isinstance(t, SubTask) for t in plan)

    def test_parse_with_markdown_code_block(self):
        content = """```json
[{"description": "Step 1"}, {"description": "Step 2"}]
```"""
        plan = _parse_plan(content)
        assert len(plan) == 2
        assert plan[0].description == "Step 1"

    def test_parse_embedded_json(self):
        content = """Here's my plan:
[{"description": "First task"}, {"description": "Second task"}]
That's it."""
        plan = _parse_plan(content)
        assert len(plan) == 2

    def test_parse_fallback_lines(self):
        content = """1. Research the topic
2. Write the outline
3. Draft the content"""
        plan = _parse_plan(content)
        assert len(plan) == 3
        assert "Research the topic" in plan[0].description

    def test_subtask_ids_are_unique(self):
        content = '[{"description": "A"}, {"description": "B"}, {"description": "C"}]'
        plan = _parse_plan(content)
        ids = [t.id for t in plan]
        assert len(set(ids)) == 3  # All unique

    def test_subtask_default_status(self):
        content = '[{"description": "A task"}]'
        plan = _parse_plan(content)
        assert plan[0].status == "pending"
