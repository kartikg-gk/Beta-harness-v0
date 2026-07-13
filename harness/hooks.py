"""08 · hooks — pre/post hooks.

Callbacks fired before and after each tool call, letting callers observe,
mutate, or veto tool execution.
"""

from dataclasses import dataclass
from typing import Any, Callable, Literal

HookResult = Literal["allow", "deny"]


@dataclass
class ExecutionContext:
    tool_name: str
    args: dict[str, Any]
    result: Any = None


class LifecycleManager:

    def __init__(self) -> None:
        self.before_execution_hooks: list[
            Callable[[ExecutionContext], HookResult]
        ] = []
        self.after_execution_hooks: list[
            Callable[[ExecutionContext], None]
        ] = []

    def register_before_hook(
        self,
        callback: Callable[[ExecutionContext], HookResult],
    ) -> None:
        self.before_execution_hooks.append(callback)

    def register_after_hook(
        self,
        callback: Callable[[ExecutionContext], None],
    ) -> None:
        self.after_execution_hooks.append(callback)

    def execute_before_hooks(
        self,
        context: ExecutionContext,
    ) -> HookResult:
        for callback in self.before_execution_hooks:
            if callback(context) == "deny":
                return "deny"
        return "allow"

    def execute_after_hooks(
        self,
        context: ExecutionContext,
    ) -> None:
        for callback in self.after_execution_hooks:
            callback(context)