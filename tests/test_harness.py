"""test_harness — validates every component.

One smoke test per harness component (01-09 + model).
"""

from harness import (
    builtins,
    context,
    hooks,
    loop,
    model,
    permissions,
    persistence,
    prompt,
    subagents,
    tools,
)


def test_imports():
    for mod in (
        loop,
        context,
        tools,
        subagents,
        builtins,
        persistence,
        prompt,
        hooks,
        permissions,
        model,
    ):
        assert mod is not None


def test_registry():
    reg = tools.Registry()
    reg.register("echo", "read", lambda x: x)
    tool = reg.get_tool("echo")
    assert tool.executor("hi") == "hi"


def test_mock_model():
    m = model.MockModel([{"text": "ok"}])
    r = m.complete([])
    assert r["text"] == "ok"
    assert r["stop_reason"] == "end_turn"


def test_permissions_safe_command():
    assert permissions.determine_command_access("ls") == permissions.AccessLevel.READ_ONLY


def test_permissions_restricted_command():
    assert permissions.determine_command_access("rm") == permissions.AccessLevel.ADMIN


def test_agent_loop_tool_call():
    """End-to-end: model calls a tool, gets result, then stops."""
    reg = tools.Registry()
    reg.register("greet", "read", lambda name: f"Hello, {name}!")

    mock = model.MockModel([
        # Turn 1: model asks to call the "greet" tool
        {"tool_call": {"name": "greet", "args": {"name": "world"}}},
        # Turn 2: model sees the tool result and stops
        {"stop_reason": "end_turn", "text": "Done! I greeted world."},
    ])

    agent = loop.AgentLoop(model=mock, tools=reg, cwd=".")
    result = agent.execute("Say hi to world")
    assert result == "Done! I greeted world."


def test_agent_loop_no_tool():
    """Model responds immediately without calling any tools."""
    mock = model.MockModel([
        {"stop_reason": "end_turn", "text": "Nothing to do."},
    ])

    agent = loop.AgentLoop(model=mock, tools=tools.Registry(), cwd=".")
    result = agent.execute("Do nothing")
    assert result == "Nothing to do."


def test_agent_loop_unknown_tool():
    """Model calls a tool that doesn't exist — loop handles it gracefully."""
    mock = model.MockModel([
        {"tool_call": {"name": "nonexistent", "args": {}}},
        {"stop_reason": "end_turn", "text": "ok"},
    ])

    agent = loop.AgentLoop(model=mock, tools=tools.Registry(), cwd=".")
    result = agent.execute("Try a bad tool")
    assert result == "ok"
