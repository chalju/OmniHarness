# OmniHarness

General-purpose AI agentic harness system that processes any task through a **Plan → Execute → Evaluate → Iterate** loop.

Built on [LangChain Deep Agents](https://github.com/langchain-ai/deepagents) and [LangGraph](https://github.com/langchain-ai/langgraph).

## Architecture

```
Planner Agent → Worker Agent → Reviewer Agent
                    ↑               │
                    └── FAIL ───────┘
                    ┌── PASS ───────┘
                    ↓
              Next SubTask / Done
```

- **Planner**: Breaks objectives into actionable sub-tasks
- **Worker**: Executes tasks using Deep Agents tools (file I/O, shell, web search)
- **Reviewer**: Evaluates results — PASS or FAIL with feedback
- **Orchestrator**: LangGraph StateGraph managing the loop

## Quick Start

```bash
# Install
pip install -e ".[dev]"

# Configure API keys
cp .env.example .env
# Edit .env with your keys

# Run
omniharness "Write a 3-paragraph blog post about AI agents"

# With custom config
omniharness "Refactor this Python module" --config configs/personas/code_refactor.yaml
```

## Configuration

Agent personas, models, and tools are configured via YAML:

```yaml
planner:
  model: "openai:gpt-4o"
  system_prompt: "You are an expert Planner..."
worker:
  model: "anthropic:claude-sonnet-4-20250514"
  tools: ["read_file", "write_file", "execute"]
reviewer:
  model: "openai:gpt-4o"
```

See `configs/` for examples.

## Testing

```bash
pytest tests/ -v
```
