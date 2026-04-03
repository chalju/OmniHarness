"""Workflow state models for OmniHarness.

Applies Claude Code's Task Lifecycle pattern: each sub-task gets a unique ID
with type prefix, and state transitions are explicitly tracked.
"""

from __future__ import annotations

import operator
import uuid
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, Field


class SubTask(BaseModel):
    """A single sub-task in the workflow plan.

    ID format follows Claude Code's convention: type prefix + 8-char random hex.
    """

    id: str = Field(default_factory=lambda: f"t_{uuid.uuid4().hex[:8]}")
    description: str
    status: Literal["pending", "in_progress", "passed", "failed"] = "pending"
    result: str = ""
    feedback: str = ""
    retry_count: int = 0


class ReviewResult(BaseModel):
    """Structured output from the Reviewer agent."""

    verdict: Literal["PASS", "FAIL"]
    feedback: str = ""


class AgentState(TypedDict):
    """Shared state across all agents in the workflow graph.

    Uses LangGraph's TypedDict convention so that each node returns
    a partial dict to update only the fields it modifies.
    """

    objective: str
    plan: list[SubTask]
    current_step: int
    draft: str
    feedback: str
    history: Annotated[list[str], operator.add]
    status: Literal[
        "planning",
        "executing",
        "reviewing",
        "awaiting_approval",
        "done",
        "failed",
    ]
    max_retries: int
    retry_count: int
