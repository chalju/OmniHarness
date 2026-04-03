"""Tests for state models."""

from omniharness.state import AgentState, ReviewResult, SubTask


class TestSubTask:
    def test_default_values(self):
        task = SubTask(description="Do something")
        assert task.description == "Do something"
        assert task.status == "pending"
        assert task.result == ""
        assert task.feedback == ""
        assert task.retry_count == 0

    def test_id_generation(self):
        t1 = SubTask(description="Task 1")
        t2 = SubTask(description="Task 2")
        assert t1.id != t2.id
        assert t1.id.startswith("t_")
        assert len(t1.id) == 10  # "t_" + 8 hex chars

    def test_status_transitions(self):
        task = SubTask(description="Test")
        assert task.status == "pending"

        task.status = "in_progress"
        assert task.status == "in_progress"

        task.status = "passed"
        assert task.status == "passed"

    def test_with_result_and_feedback(self):
        task = SubTask(
            description="Write code",
            status="failed",
            result="def hello(): pass",
            feedback="Missing docstring",
            retry_count=1,
        )
        assert task.status == "failed"
        assert task.feedback == "Missing docstring"
        assert task.retry_count == 1


class TestReviewResult:
    def test_pass(self):
        result = ReviewResult(verdict="PASS")
        assert result.verdict == "PASS"
        assert result.feedback == ""

    def test_fail_with_feedback(self):
        result = ReviewResult(verdict="FAIL", feedback="Needs more detail")
        assert result.verdict == "FAIL"
        assert result.feedback == "Needs more detail"
