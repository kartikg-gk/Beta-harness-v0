"""harness — a ~400-line, no-framework coding-agent harness.
Nine components, assembled into a single agentic loop:

    01 loop.py         while loop
    02 context.py      context management
    03 tools.py        skills & tools registry
    04 subagents.py    sub-agent archetypes
    05 builtins.py     built-in primitives
    06 persistence.py  JSONL session
    07 prompt.py       system prompt assembly
    08 hooks.py        pre/post hooks
    09 permissions.py  permissions & safety
       model.py        mock + anthropic adapter
"""

__version__ = "0.0.0"
