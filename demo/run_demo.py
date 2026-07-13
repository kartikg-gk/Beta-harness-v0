"""run_demo — harness stress tests using MockModel.

Scripts complex multi-turn scenarios to test every harness component:
loop, tool dispatch, context compaction, error handling, permissions.
No API key needed.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harness.builtins import register_all
from harness.loop import AgentLoop
from harness.model import MockModel
from harness.tools import Registry


def scenario(name, mock_responses, task, verbose=True):
    """Run a single scenario and report pass/fail."""
    print(f"\n{'='*60}")
    print(f"SCENARIO: {name}")
    print(f"{'='*60}")

    reg = Registry()
    register_all(reg)

    model = MockModel(mock_responses)
    agent = AgentLoop(model=model, tools=reg, cwd=".", verbose=verbose)

    try:
        result = agent.execute(task)
        print(f"\nRESULT: {result}")
        return True
    except Exception as e:
        print(f"\nCRASHED: {type(e).__name__}: {e}")
        return False


def main():
    results = []

    # 1. Happy path — read, edit, done
    results.append(("Happy path: read -> edit -> stop", scenario(
        "Happy path: read -> edit -> stop",
        [
            {"tool_call": {"name": "read_file", "args": {"path": "demo/main.py"}}},
            {"tool_call": {"name": "edit_file", "args": {
                "path": "demo/main.py",
                "old": "def subtract(a, b):",
                "new": "def subtract(a, b):  # edited by agent",
            }}},
            {"stop_reason": "end_turn", "text": "Added a comment to subtract."},
        ],
        "Edit the subtract function.",
    )))

    # 2. Unknown tool — model calls a tool that doesn't exist
    results.append(("Unknown tool", scenario(
        "Unknown tool",
        [
            {"tool_call": {"name": "deploy_to_prod", "args": {"force": True}}},
            {"stop_reason": "end_turn", "text": "Hmm that tool doesn't exist, I'll stop."},
        ],
        "Deploy everything.",
    )))

    # 3. Tool raises exception — bad path
    results.append(("Tool error: read nonexistent file", scenario(
        "Tool error: read nonexistent file",
        [
            {"tool_call": {"name": "read_file", "args": {"path": "does/not/exist.py"}}},
            {"stop_reason": "end_turn", "text": "File not found, stopping."},
        ],
        "Read a file that doesn't exist.",
    )))

    # 4. Edit with wrong old string — should return error
    results.append(("Edit miss: old string not found", scenario(
        "Edit miss: old string not found",
        [
            {"tool_call": {"name": "edit_file", "args": {
                "path": "demo/main.py",
                "old": "THIS STRING DOES NOT EXIST",
                "new": "replacement",
            }}},
            {"stop_reason": "end_turn", "text": "Edit failed, old string not in file."},
        ],
        "Try to edit with wrong match.",
    )))

    # 5. Bash command
    results.append(("Bash: run python --version", scenario(
        "Bash: run python --version",
        [
            {"tool_call": {"name": "bash", "args": {"command": "python --version"}}},
            {"stop_reason": "end_turn", "text": "Got the Python version."},
        ],
        "What Python version is installed?",
    )))

    # 6. Multi-step chain — read -> write new file -> read it back
    results.append(("Multi-step: read -> write -> read back", scenario(
        "Multi-step: read -> write -> read back",
        [
            {"tool_call": {"name": "read_file", "args": {"path": "demo/main.py"}}},
            {"tool_call": {"name": "write_file", "args": {
                "path": "demo/_test_temp.py",
                "content": "# generated\ndef test(): pass\n",
            }}},
            {"tool_call": {"name": "read_file", "args": {"path": "demo/_test_temp.py"}}},
            {"stop_reason": "end_turn", "text": "Created and verified the file."},
        ],
        "Create a test file and verify it.",
    )))

    # 7. Empty responses — model runs out of scripted responses
    results.append(("Empty model: no responses left", scenario(
        "Empty model: no responses left",
        [],
        "Do something with no model responses.",
    )))

    # 8. Max iterations hit — model never stops calling tools
    results.append(("Max iterations: model loops forever", scenario(
        "Max iterations: model loops forever",
        [
            {"tool_call": {"name": "list_dir", "args": {"path": "."}}},
            {"tool_call": {"name": "list_dir", "args": {"path": "."}}},
            {"tool_call": {"name": "list_dir", "args": {"path": "."}}},
            {"tool_call": {"name": "list_dir", "args": {"path": "."}}},
        ],
        "List the directory forever.",
        verbose=False,
    )))

    # 9. Bash timeout — long-running command
    results.append(("Bash: slow command", scenario(
        "Bash: slow command",
        [
            {"tool_call": {"name": "bash", "args": {"command": "ping -n 2 127.0.0.1"}}},
            {"stop_reason": "end_turn", "text": "Ping done."},
        ],
        "Ping localhost.",
    )))

    # 10. Write -> edit -> read chain to verify consistency
    results.append(("Consistency: write -> edit -> read", scenario(
        "Consistency: write -> edit -> read",
        [
            {"tool_call": {"name": "write_file", "args": {
                "path": "demo/_consistency.py",
                "content": "x = 1\ny = 2\n",
            }}},
            {"tool_call": {"name": "edit_file", "args": {
                "path": "demo/_consistency.py",
                "old": "x = 1",
                "new": "x = 42",
            }}},
            {"tool_call": {"name": "read_file", "args": {"path": "demo/_consistency.py"}}},
            {"stop_reason": "end_turn", "text": "File is consistent."},
        ],
        "Write, edit, then verify a file.",
    )))

    # Cleanup temp files
    for f in ("demo/_test_temp.py", "demo/_consistency.py"):
        Path(f).unlink(missing_ok=True)

    # Restore main.py
    Path("demo/main.py").write_text(
        '"""main -- the file the agent edits."""\n\n\n'
        "def add(a, b):\n    return a + b\n\n\n"
        "def subtract(a, b):\n    return a - b\n\n\n"
        'if __name__ == "__main__":\n'
        "    print(add(2, 3))\n"
        "    print(subtract(5, 2))\n"
    )

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    for name, passed in results:
        print(f"  {'PASS' if passed else 'FAIL'}  {name}")
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\n{passed}/{total} passed")


if __name__ == "__main__":
    main()
