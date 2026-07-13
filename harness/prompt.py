"""07 · prompt — system prompt assembly.

Builds the system prompt from static instructions plus project context, e.g. a
CLAUDE.md file discovered in the target project.
"""

from pathlib import Path


BASE_SYSTEM_PROMPT = (
    "You are an AI coding assistant. Follow project conventions, "
    "write clean code, and explain your changes."
)

PROMPT_FILES = ("CLAUDE.md", ".claude/instructions.md")


def walk_parent_directories(start: Path):
    """Yield start and each parent up to the filesystem root."""
    current = start.resolve()
    while True:
        yield current
        if current.parent == current:
            break
        current = current.parent


def build_system_prompt(
    project_root: str | Path,
    max_chars_per_file: int = 4000,
    max_total_chars: int = 12000,
) -> str:

    prompt_sections: list[str] = [BASE_SYSTEM_PROMPT]
    total_chars_added = 0

    for folder in walk_parent_directories(Path(project_root)):

        for config_file in PROMPT_FILES:

            file_path = folder / config_file

            if not file_path.exists():
                continue

            file_contents = file_path.read_text()[:max_chars_per_file]

            remaining_budget = (
                max_total_chars - total_chars_added
            )

            file_contents = file_contents[:remaining_budget]

            prompt_sections.append(
                f"\n# {config_file} ({folder})\n{file_contents}"
            )

            total_chars_added += len(file_contents)

    return "\n".join(prompt_sections)