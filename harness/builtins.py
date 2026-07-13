"""05 · builtins — built-in primitives.

The core tools every agent ships with: read, write, edit, list, and run a
shell command.
"""

from pathlib import Path
import subprocess


def read_text_file(file_path: str) -> str:
    return Path(file_path).read_text()


def update_file(
    file_path: str,
    target_text: str,
    replacement_text: str,
) -> str:

    file = Path(file_path)
    file_contents = file.read_text()

    if file_contents.count(target_text) != 1:
        raise ValueError(
            f"Expected exactly one occurrence in '{file_path}'."
        )

    updated_contents = file_contents.replace(
        target_text,
        replacement_text,
        1,
    )

    file.write_text(updated_contents)

    return f"Updated '{file_path}' successfully."


def execute_shell_command(
    command: str,
    timeout_seconds: int = 30,
) -> str:

    process = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
    )

    stdout = (process.stdout or "")[:8192]
    stderr = (process.stderr or "")[:8192]

    return (
        f"Exit Code: {process.returncode}\n"
        f"{stdout}"
        f"{stderr}"
    )