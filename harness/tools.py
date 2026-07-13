"""03 · tools — skills & tools registry.

A registry that maps tool names to callables and exposes their JSON schemas
to the model.
"""


from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class Tool:
    tool_name: str
    access_level: str
    executor: Callable
    description: str = ""
    parameters: dict[str, Any] = field(default_factory=dict)


class Registry:

    def __init__(self) -> None:
        self.registered_tools: dict[str, Tool] = {}

    def register(
        self,
        tool_name: str,
        access_level: str,
        executor: Callable,
        description: str = "",
        parameters: dict[str, Any] | None = None,
    ):
        self.registered_tools[tool_name] = Tool(
            tool_name,
            access_level,
            executor,
            description,
            parameters or {"type": "object", "properties": {}},
        )

    def get_tool(self, tool_name: str):
        return self.registered_tools.get(tool_name)

    def list_tools(self):
        return [
            {
                "name": tool.tool_name,
                "permission": tool.access_level,
                "description": tool.description,
            }
            for tool in self.registered_tools.values()
        ]

    def openai_schemas(self):
        """Return tool definitions in OpenAI function-calling format."""
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.tool_name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in self.registered_tools.values()
        ]