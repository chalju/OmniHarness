"""Planner agent node for the OmniHarness workflow.

Takes an objective and produces a list of SubTasks.
Uses Pydantic structured output to ensure reliable parsing.
"""

from __future__ import annotations

import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from omniharness.agents.factory import create_chat_model
from omniharness.config import AgentConfig
from omniharness.state import AgentState, SubTask

logger = logging.getLogger(__name__)


def make_planner_node(config: AgentConfig):
    """Create a planner node function bound to the given config."""
    llm = create_chat_model(config)

    def planner_node(state: AgentState) -> dict:
        objective = state["objective"]

        messages = [
            SystemMessage(content=config.system_prompt),
            HumanMessage(
                content=(
                    f"Objective: {objective}\n\n"
                    "Break this down into 2-5 concrete sub-tasks. "
                    "Output a JSON array of objects, each with a 'description' field.\n"
                    "Example: [{\"description\": \"Research the topic\"}, "
                    "{\"description\": \"Write the draft\"}]"
                )
            ),
        ]

        response = llm.invoke(messages)
        plan = _parse_plan(response.content)

        logger.info("Planner created %d sub-tasks", len(plan))

        return {
            "plan": plan,
            "current_step": 0,
            "status": "executing",
            "retry_count": 0,
            "feedback": "",
            "draft": "",
            "history": [
                f"[Planner] Created plan with {len(plan)} sub-tasks: "
                + ", ".join(t.description[:50] for t in plan)
            ],
        }

    return planner_node


def _parse_plan(content: str) -> list[SubTask]:
    """Parse LLM response into a list of SubTasks.

    Tries to extract JSON from the response, handling common formatting
    like markdown code blocks.
    """
    text = content.strip()

    # Strip markdown code block if present
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first and last lines (``` markers)
        lines = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        # Fallback: try to find JSON array in the text
        start = text.find("[")
        end = text.rfind("]") + 1
        if start >= 0 and end > start:
            data = json.loads(text[start:end])
        else:
            # Last resort: treat each line as a task
            lines = [l.strip().lstrip("0123456789.-) ") for l in text.split("\n") if l.strip()]
            data = [{"description": line} for line in lines if line]

    if not isinstance(data, list):
        data = [data]

    return [SubTask(description=item["description"]) for item in data if "description" in item]
