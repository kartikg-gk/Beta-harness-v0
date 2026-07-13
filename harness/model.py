"""model — mock adapter.

A thin adapter over the model backend. The mock backend returns scripted
responses for tests.

Internal response format:
    {
        "stop_reason": "end_turn" | "tool_use",
        "text": str,
        "tool_calls": [{"id": str, "name": str, "args": dict}, ...],
        "assistant_msg": dict | None,
    }
"""


class MockModel:
    """Deterministic model for tests."""

    def __init__(self, responses=None):
        self.responses = list(responses or [])

    def complete(self, messages, tools=None, system=None):
        if not self.responses:
            return {"stop_reason": "end_turn", "text": "", "tool_calls": [], "assistant_msg": None}
        r = self.responses.pop(0)
        # Normalize into internal format
        if "stop_reason" in r:
            r.setdefault("tool_calls", [])
            r.setdefault("assistant_msg", None)
            return r
        if "tool_call" in r:
            tc = r["tool_call"]
            return {
                "stop_reason": "tool_use",
                "text": "",
                "tool_calls": [{"id": "mock", "name": tc["name"], "args": tc.get("args", {})}],
                "assistant_msg": None,
            }
        return {"stop_reason": "end_turn", "text": r.get("text", ""), "tool_calls": [], "assistant_msg": None}
