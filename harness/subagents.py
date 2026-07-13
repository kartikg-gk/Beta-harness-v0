"""04 · subagents — sub-agent archetypes.

Definitions for specialized sub-agents (e.g. explorer, planner, coder) that the
main loop can spawn with their own tools and prompts.
"""

from dataclasses import dataclass

from harness.permissions import AccessLevel


@dataclass
class AgentProfile:
    access_level: str
    available_tools: tuple[str, ...]
    system_instructions: str


class AgentProfileRegistry:

    DEFAULT_PROFILES = {

        "researcher": AgentProfile(
            access_level=AccessLevel.READ_ONLY,
            available_tools=(
                "read_file",
                "grep",
            ),
            system_instructions=(
                "You are RESEARCHER. Your job is to inspect and analyze code. "
                "You must not modify any files."
            ),
        ),

        "developer": AgentProfile(
            access_level=AccessLevel.PROJECT,
            available_tools=(
                "read_file",
                "write_file",
                "edit_file",
                "bash",
                "grep",
            ),
            system_instructions=(
                "You are DEVELOPER. Implement the requested changes."
            ),
        ),

        "tester": AgentProfile(
            access_level=AccessLevel.PROJECT,
            available_tools=(
                "read_file",
                "bash",
                "grep",
            ),
            system_instructions=(
                "You are TESTER. Validate changes by running tests."
            ),
        ),
    }
