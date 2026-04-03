"""Orchestrator: assembles the LangGraph StateGraph workflow.

Implements the Plan → Execute → Evaluate → Iterate loop with conditional
routing based on reviewer verdict and retry limits.
"""

from __future__ import annotations

import logging

from langgraph.graph import END, StateGraph

from omniharness.agents.planner import make_planner_node
from omniharness.agents.reviewer import make_reviewer_node
from omniharness.agents.worker import make_worker_node
from omniharness.config import WorkflowConfig
from omniharness.state import AgentState

logger = logging.getLogger(__name__)


def build_workflow(config: WorkflowConfig) -> StateGraph:
    """Build and compile the OmniHarness workflow graph.

    Graph structure:
        planner → worker → reviewer → (route) → worker/advance/END

    Args:
        config: Workflow configuration with agent settings.

    Returns:
        Compiled LangGraph StateGraph.
    """
    planner_node = make_planner_node(config.planner)
    worker_node = make_worker_node(config.worker)
    reviewer_node = make_reviewer_node(config.reviewer)

    def advance_node(state: AgentState) -> dict:
        """Move to the next sub-task after a PASS verdict."""
        next_step = state["current_step"] + 1
        logger.info("Advancing to step %d", next_step + 1)
        return {
            "current_step": next_step,
            "retry_count": 0,
            "feedback": "",
            "draft": "",
            "status": "executing",
            "history": [f"[Orchestrator] Advanced to step {next_step + 1}."],
        }

    def route_after_review(state: AgentState) -> str:
        """Route based on reviewer verdict and retry limits."""
        feedback = state.get("feedback", "")
        retry_count = state.get("retry_count", 0)
        max_retries = state.get("max_retries", config.max_retries)
        current_step = state["current_step"]
        plan = state["plan"]

        if feedback:
            # FAIL verdict
            if retry_count >= max_retries:
                logger.warning(
                    "Max retries (%d) exceeded at step %d. Failing.",
                    max_retries,
                    current_step + 1,
                )
                return "failed"
            return "retry"

        # PASS verdict
        if current_step + 1 < len(plan):
            return "next"
        return "done"

    def fail_node(state: AgentState) -> dict:
        """Terminal node for failed workflows."""
        return {
            "status": "failed",
            "history": [
                f"[Orchestrator] Workflow FAILED at step "
                f"{state['current_step'] + 1}/{len(state['plan'])} "
                f"after {state.get('retry_count', 0)} retries."
            ],
        }

    def done_node(state: AgentState) -> dict:
        """Terminal node for successful workflows."""
        plan = state["plan"]
        passed = sum(1 for t in plan if t.status == "passed")
        return {
            "status": "done",
            "history": [
                f"[Orchestrator] Workflow COMPLETE. "
                f"{passed}/{len(plan)} sub-tasks passed."
            ],
        }

    # Build graph
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("worker", worker_node)
    workflow.add_node("reviewer", reviewer_node)
    workflow.add_node("advance", advance_node)
    workflow.add_node("fail", fail_node)
    workflow.add_node("done", done_node)

    # Edges
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "worker")
    workflow.add_edge("worker", "reviewer")

    # Conditional routing after review
    workflow.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "retry": "worker",
            "next": "advance",
            "done": "done",
            "failed": "fail",
        },
    )
    workflow.add_edge("advance", "worker")
    workflow.add_edge("fail", END)
    workflow.add_edge("done", END)

    return workflow.compile()


def run_workflow(
    objective: str,
    config: WorkflowConfig,
    verbose: bool = False,
) -> AgentState:
    """Run the full OmniHarness workflow for an objective.

    Args:
        objective: The user's goal/task description.
        config: Workflow configuration.
        verbose: If True, print step-by-step progress.

    Returns:
        Final AgentState after workflow completion.
    """
    app = build_workflow(config)

    initial_state: AgentState = {
        "objective": objective,
        "plan": [],
        "current_step": 0,
        "draft": "",
        "feedback": "",
        "history": [],
        "status": "planning",
        "max_retries": config.max_retries,
        "retry_count": 0,
    }

    final_state = None
    for step_output in app.stream(initial_state):
        if verbose:
            for node_name, node_state in step_output.items():
                if "history" in node_state:
                    for entry in node_state["history"]:
                        print(f"  {entry}")
        final_state = step_output

    # Extract the last node's output
    if final_state:
        last_key = list(final_state.keys())[-1]
        return final_state[last_key]

    return initial_state
