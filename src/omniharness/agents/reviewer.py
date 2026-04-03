"""Reviewer agent node for the OmniHarness workflow.

Evaluates the Worker's draft and produces a PASS/FAIL verdict
with structured feedback.
"""

from __future__ import annotations

import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from omniharness.agents.factory import create_chat_model
from omniharness.config import AgentConfig
from omniharness.state import AgentState, ReviewResult

logger = logging.getLogger(__name__)


def make_reviewer_node(config: AgentConfig):
    """Create a reviewer node function bound to the given config."""
    llm = create_chat_model(config)

    def reviewer_node(state: AgentState) -> dict:
        plan = state["plan"]
        step = state["current_step"]
        draft = state["draft"]
        retry_count = state.get("retry_count", 0)

        if step >= len(plan):
            return {
                "status": "done",
                "feedback": "",
                "history": ["[Reviewer] No task to review."],
            }

        current_task = plan[step]

        messages = [
            SystemMessage(content=config.system_prompt),
            HumanMessage(
                content=(
                    f"Task: {current_task.description}\n\n"
                    f"Draft to evaluate:\n{draft}\n\n"
                    "Evaluate this draft. Reply with a JSON object: "
                    '{{"verdict": "PASS", "feedback": ""}} or '
                    '{{"verdict": "FAIL", "feedback": "<specific feedback>"}}'
                )
            ),
        ]

        response = llm.invoke(messages)
        result = _parse_review(response.content)

        if result.verdict == "PASS":
            current_task.status = "passed"
            current_task.result = draft
            logger.info("Reviewer PASSED step %d", step + 1)
            return {
                "feedback": "",
                "status": "executing",
                "history": [f"[Reviewer] PASSED step {step + 1}/{len(plan)}."],
            }
        else:
            current_task.status = "failed"
            current_task.feedback = result.feedback
            logger.info("Reviewer FAILED step %d: %s", step + 1, result.feedback[:80])
            return {
                "feedback": result.feedback,
                "retry_count": retry_count + 1,
                "status": "executing",
                "history": [
                    f"[Reviewer] FAILED step {step + 1}/{len(plan)}: "
                    f"{result.feedback[:80]}..."
                ],
            }

    return reviewer_node


def _parse_review(content: str) -> ReviewResult:
    """Parse the LLM response into a ReviewResult."""
    text = content.strip()

    # Strip markdown code block if present
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(lines).strip()

    try:
        data = json.loads(text)
        return ReviewResult(**data)
    except (json.JSONDecodeError, KeyError, TypeError):
        pass

    # Fallback: try to find JSON object in the text
    start = text.find("{")
    end = text.rfind("}") + 1
    if start >= 0 and end > start:
        try:
            data = json.loads(text[start:end])
            return ReviewResult(**data)
        except (json.JSONDecodeError, KeyError, TypeError):
            pass

    # Last resort: check for PASS/FAIL keywords
    upper = text.upper()
    if "PASS" in upper:
        return ReviewResult(verdict="PASS", feedback="")
    else:
        return ReviewResult(verdict="FAIL", feedback=text)
