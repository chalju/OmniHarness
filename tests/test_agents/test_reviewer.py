"""Tests for the Reviewer agent node."""

from omniharness.agents.reviewer import _parse_review
from omniharness.state import ReviewResult


class TestParseReview:
    def test_parse_pass_json(self):
        content = '{"verdict": "PASS", "feedback": ""}'
        result = _parse_review(content)
        assert result.verdict == "PASS"
        assert result.feedback == ""

    def test_parse_fail_json(self):
        content = '{"verdict": "FAIL", "feedback": "Missing introduction paragraph"}'
        result = _parse_review(content)
        assert result.verdict == "FAIL"
        assert "Missing introduction" in result.feedback

    def test_parse_json_in_markdown(self):
        content = """```json
{"verdict": "PASS", "feedback": ""}
```"""
        result = _parse_review(content)
        assert result.verdict == "PASS"

    def test_parse_json_embedded_in_text(self):
        content = 'After review, my verdict is: {"verdict": "FAIL", "feedback": "Too short"}'
        result = _parse_review(content)
        assert result.verdict == "FAIL"
        assert "Too short" in result.feedback

    def test_fallback_pass_keyword(self):
        content = "The draft looks good. PASS."
        result = _parse_review(content)
        assert result.verdict == "PASS"

    def test_fallback_fail_keyword(self):
        content = "This needs more work. The structure is poor."
        result = _parse_review(content)
        assert result.verdict == "FAIL"
        assert result.feedback == content
