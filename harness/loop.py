"""01 · loop — the while loop.

The agentic core: send messages to the model, execute any tool calls it
requests, append the results, and repeat until the model stops calling tools.
"""

from harness.context import Context
from harness.prompt import build_system_prompt
from harness.tools import Registry


class AgentLoop:

    def __init__(self, model, tools: Registry, cwd: str, max_iterations: int = 50, verbose: bool = False):
        self.model = model
        self.tools = tools
        self.context = Context()
        self.cwd = cwd
        self.max_iterations = max_iterations
        self.verbose = verbose

    def execute(self, task: str) -> str:
        system_prompt = build_system_prompt(self.cwd)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": task},
        ]

        schemas = self.tools.openai_schemas()

        for iteration in range(1, self.max_iterations + 1):
            messages = self.context.compact(messages)

            if self.verbose:
                print(f"\n--- Turn {iteration} ---")

            response = self.model.complete(messages, tools=schemas)

            # Append assistant message to conversation
            if response["assistant_msg"]:
                messages.append(response["assistant_msg"])

            if response["stop_reason"] == "end_turn":
                if self.verbose:
                    print(f"Agent finished: {response['text'][:200]}")
                return response["text"]

            # Dispatch each tool call and append results
            for tc in response["tool_calls"]:
                result = self._dispatch_tool(tc["name"], tc["args"])

                if self.verbose:
                    print(f"  tool: {tc['name']}({tc['args']}) -> {result[:200]}")

                # OpenAI format: tool result message
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result,
                })

        return f"Execution stopped after {self.max_iterations} iterations."

    def _dispatch_tool(self, name: str, args: dict) -> str:
        tool = self.tools.get_tool(name)
        if tool is None:
            return f"Error: unknown tool '{name}'"
        try:
            return str(tool.executor(**args))
        except Exception as e:
            return f"Error running '{name}': {e}"