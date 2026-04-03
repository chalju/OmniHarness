"""Worker agent node for the OmniHarness workflow.

Executes the current sub-task using available tools.
Incorporates reviewer feedback when retrying.
"""

from __future__ import annotations

import logging

from langchain_core.messages import HumanMessage, SystemMessage

from omniharness.agents.factory import create_chat_model
from omniharness.config import AgentConfig
from omniharness.state import AgentState

logger = logging.getLogger(__name__)


def make_worker_node(config: AgentConfig):
    """Create a worker node function bound to the given config."""
    llm = create_chat_model(config)

    def worker_node(state: AgentState) -> dict:
        plan = state["plan"]
        step = state["current_step"]
        feedback = state.get("feedback", "")

        if step >= len(plan):
            return {
                "status": "done",
                "history": ["[Worker] No more tasks to execute."],
            }

        current_task = plan[step]

        # Build context with optional feedback
        context_parts = [f"Task: {current_task.description}"]
        if feedback:
            context_parts.append(f"\nPrevious attempt was rejected. Reviewer feedback:\n{feedback}")
            context_parts.append("\nPlease revise your work based on this feedback.")

        messages = [
            SystemMessage(content=config.system_prompt),
            HumanMessage(content="\n".join(context_parts)),
        ]

        response = llm.invoke(messages)
        draft = response.content

        # Update sub-task status
        current_task.status = "in_progress"

        logger.info(
            "Worker executed step %d/%d: %s",
            step + 1,
            len(plan),
            current_task.description[:50],
        )

        return {
            "draft": draft,
            "status": "reviewing",
            "history": [
                f"[Worker] Executed step {step + 1}/{len(plan)}: "
                f"{current_task.description[:50]}..."
            ],
        }

    return worker_node
