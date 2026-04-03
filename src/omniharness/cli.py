"""CLI entrypoint for OmniHarness.

Usage:
    omniharness "Write a blog post about AI agents"
    omniharness "Refactor this module" --config configs/personas/code_refactor.yaml
    omniharness "Research market trends" -c configs/personas/researcher.yaml -v
"""

from __future__ import annotations

import logging
import sys

import click
from dotenv import load_dotenv

from omniharness.config import load_config
from omniharness.orchestrator import run_workflow


@click.command()
@click.argument("objective")
@click.option(
    "--config",
    "-c",
    default="configs/default.yaml",
    help="Path to YAML workflow config file.",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Print step-by-step progress.",
)
def main(objective: str, config: str, verbose: bool) -> None:
    """OmniHarness: Run any task through Plan -> Execute -> Evaluate -> Iterate."""
    load_dotenv()

    if verbose:
        logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")

    click.echo(f"Objective: {objective}")
    click.echo(f"Config: {config}")
    click.echo("---")

    try:
        wf_config = load_config(config)
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    click.echo("Starting workflow...\n")
    result = run_workflow(objective, wf_config, verbose=verbose)

    click.echo("\n--- Result ---")

    status = result.get("status", "unknown")
    click.echo(f"Status: {status}")

    if status == "done":
        plan = result.get("plan", [])
        for i, task in enumerate(plan, 1):
            marker = "PASS" if task.status == "passed" else task.status.upper()
            click.echo(f"  [{marker}] Step {i}: {task.description}")
            if task.result:
                click.echo(f"    Result: {task.result[:200]}...")
    elif status == "failed":
        click.echo(f"Feedback: {result.get('feedback', 'N/A')}")

    # Print history summary
    history = result.get("history", [])
    if history and verbose:
        click.echo("\n--- History ---")
        for entry in history:
            click.echo(f"  {entry}")


if __name__ == "__main__":
    main()
