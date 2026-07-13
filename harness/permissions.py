"""09 · permissions — permissions & safety.

Decides whether a given tool call is allowed, denied, or needs confirmation.
"""

import shlex


class AccessLevel:
    READ_ONLY = "read"
    PROJECT = "workspace"
    ADMIN = "full"


ACCESS_PRIORITY = {
    AccessLevel.READ_ONLY: 1,
    AccessLevel.PROJECT: 2,
    AccessLevel.ADMIN: 3,
}


SAFE_COMMANDS = {
    "ls",
    "cat",
    "head",
    "grep",
    "find",
    "wc",
    "echo",
    # ...
}


RESTRICTED_COMMANDS = {
    "rm",
    "sudo",
    "mv",
    "kill",
    "shutdown",
    "dd",
    # ...
}


def determine_command_access(command: str) -> str:

    command_parts = shlex.split(command) if command else []

    if not command_parts:
        return AccessLevel.READ_ONLY

    executable = command_parts[0]

    if executable in SAFE_COMMANDS:
        return AccessLevel.READ_ONLY

    if executable in RESTRICTED_COMMANDS:
        return AccessLevel.ADMIN

    return AccessLevel.PROJECT


def has_required_access(
    required_access: str,
    current_access: str,
) -> bool:

    return (
        ACCESS_PRIORITY[current_access]
        >=
        ACCESS_PRIORITY[required_access]
    )
