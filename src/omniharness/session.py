"""Session state management.

Inspired by Claude Code's global session state pattern:
tracks session ID, cumulative cost, API usage, and model-level metrics.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SessionState(BaseModel):
    """Global session metadata tracked across the entire workflow execution."""

    session_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    total_tokens: int = 0
    total_cost: float = 0.0
    api_calls: int = 0
    model_usage: dict[str, int] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)

    def record_usage(self, model: str, tokens: int, cost: float = 0.0) -> None:
        """Record API usage for a single call."""
        self.api_calls += 1
        self.total_tokens += tokens
        self.total_cost += cost
        self.model_usage[model] = self.model_usage.get(model, 0) + tokens

    def summary(self) -> str:
        """Return a human-readable summary of session usage."""
        lines = [
            f"Session: {self.session_id[:8]}...",
            f"API calls: {self.api_calls}",
            f"Total tokens: {self.total_tokens:,}",
            f"Total cost: ${self.total_cost:.4f}",
        ]
        if self.model_usage:
            lines.append("Model usage:")
            for model, tokens in sorted(self.model_usage.items()):
                lines.append(f"  {model}: {tokens:,} tokens")
        return "\n".join(lines)
