"""Tests for the Worker agent node (parsing/state logic only)."""

from omniharness.state import SubTask


class TestWorkerState:
    def test_subtask_feedback_tracking(self):
        """Worker should use feedback from previous review."""
        task = SubTask(description="Write intro")
        task.feedback = "Too generic, be more specific"
        task.retry_count = 1

        assert task.feedback == "Too generic, be more specific"
        assert task.retry_count == 1

    def test_subtask_status_update(self):
        task = SubTask(description="Do work")
        assert task.status == "pending"

        task.status = "in_progress"
        assert task.status == "in_progress"
