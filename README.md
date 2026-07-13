# Beta-harness-v0

A tiny, no-framework **coding-agent harness** in ~400 lines of pure Python: an
agentic loop that sends messages to a model, executes the tools the model asks
for, feeds the results back, and repeats until the model is done.

No dependencies, no framework — just the standard library. A mock model backend
lets you run and test the whole thing without an API key.

## How it works

The core is a single `while` loop ([`harness/loop.py`](harness/loop.py)):

1. Build a system prompt (base instructions + any `CLAUDE.md` found in the project).
2. Send the conversation + tool schemas to the model.
3. If the model returns text with `stop_reason == "end_turn"`, return it.
4. Otherwise, run each requested tool, append the results as `tool` messages, and loop.
5. Compact the message history when it grows too long; stop after `max_iterations`.

Tools are OpenAI function-calling schemas; results are dispatched by name
through a registry, with errors and unknown tools handled gracefully rather than
crashing the loop.

## Components

The harness is split into nine small modules, each one concern:

| # | Module | Responsibility |
|---|--------|----------------|
| 01 | [`loop.py`](harness/loop.py) | The agentic while loop: model → tools → repeat |
| 02 | [`context.py`](harness/context.py) | Message history + compaction to stay in the context window |
| 03 | [`tools.py`](harness/tools.py) | Tool registry; exposes JSON schemas to the model |
| 04 | [`subagents.py`](harness/subagents.py) | Sub-agent archetypes (researcher / developer / tester) |
| 05 | [`builtins.py`](harness/builtins.py) | Built-in tools: `read_file`, `write_file`, `edit_file`, `list_dir`, `bash` |
| 06 | [`persistence.py`](harness/persistence.py) | JSONL session log (append / load) |
| 07 | [`prompt.py`](harness/prompt.py) | System-prompt assembly; discovers `CLAUDE.md` up the tree |
| 08 | [`hooks.py`](harness/hooks.py) | Pre/post tool-call hooks that can observe or veto (`allow`/`deny`) |
| 09 | [`permissions.py`](harness/permissions.py) | Access levels (read / workspace / full) and safe/restricted command classification |
| — | [`model.py`](harness/model.py) | Model adapter; ships with a deterministic `MockModel` for tests |

## Layout

```
harness/            # the ~400-line harness (9 components + model adapter)
demo/               # a target "project" for the agent to work on
  main.py           #   the file the agent reads/edits
  run_demo.py       #   10 scripted MockModel scenarios exercising the harness
  CLAUDE.md         #   picked up by prompt.py and injected as project context
tests/
  test_harness.py   # one smoke test per component + end-to-end loop tests
```

## Requirements

- Python 3.10+ (uses `str | Path` union syntax)
- No third-party dependencies

## Quick start

```bash
git clone https://github.com/kartikg-gk/Beta-harness-v0.git
cd Beta-harness-v0

# Run the end-to-end demo (no API key needed — uses the mock model)
python demo/run_demo.py

# Run the test suite
python -m pytest tests/ -v
```

`run_demo.py` drives the harness through 10 scenarios — happy path, unknown
tool, tool errors, bash commands, multi-step chains, hitting max iterations, and
write→edit→read consistency — and prints a pass/fail summary.

## Using it in code

```python
from harness.builtins import register_all
from harness.loop import AgentLoop
from harness.model import MockModel
from harness.tools import Registry

# 1. Register the built-in tools
reg = Registry()
register_all(reg)

# 2. Script a model (swap MockModel for a real adapter to go live)
model = MockModel([
    {"tool_call": {"name": "read_file", "args": {"path": "demo/main.py"}}},
    {"stop_reason": "end_turn", "text": "Done."},
])

# 3. Run the loop
agent = AgentLoop(model=model, tools=reg, cwd=".", verbose=True)
print(agent.execute("Read demo/main.py"))
```

### Registering your own tool

```python
reg.register(
    tool_name="greet",
    access_level="read",
    executor=lambda name: f"Hello, {name}!",
    description="Greet someone by name",
    parameters={
        "type": "object",
        "properties": {"name": {"type": "string"}},
        "required": ["name"],
    },
)
```

## Status

`v0.0.0` — an educational scaffold. The included model backend is the
deterministic `MockModel`; wiring a real backend means implementing a
`.complete(messages, tools=...)` adapter that returns the same internal response
format (`stop_reason`, `text`, `tool_calls`, `assistant_msg`). The
`permissions`, `hooks`, and `subagents` modules define the machinery but are not
yet enforced inside the loop — they're the extension points for a fuller agent.
