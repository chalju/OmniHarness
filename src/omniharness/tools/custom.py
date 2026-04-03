"""Custom tools for OmniHarness.

These extend the built-in Deep Agents tools with OmniHarness-specific
functionality. Add new tools here using the LangChain @tool decorator.
"""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def format_as_markdown(content: str, title: str = "") -> str:
    """Format content as a structured Markdown document.

    Args:
        content: The raw content to format.
        title: Optional title for the document.

    Returns:
        Formatted Markdown string.
    """
    parts = []
    if title:
        parts.append(f"# {title}\n")
    parts.append(content)
    return "\n".join(parts)


@tool
def summarize_results(results: list[str]) -> str:
    """Combine multiple sub-task results into a single summary document.

    Args:
        results: List of result strings from completed sub-tasks.

    Returns:
        Combined summary as a single string.
    """
    parts = ["# Workflow Results\n"]
    for i, result in enumerate(results, 1):
        parts.append(f"## Step {i}\n")
        parts.append(result)
        parts.append("")
    return "\n".join(parts)
