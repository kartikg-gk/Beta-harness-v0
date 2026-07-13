"""06 · persistence — JSONL session.

Appends each message/event to a JSONL file so a session can be inspected and
resumed later.
"""

from pathlib import Path
import json


class SessionStore:

    def __init__(self, session_file: str | Path) -> None:
        self.session_file = Path(session_file)

        self.session_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def save_event(self, event_data: dict) -> None:

        serialized_event = json.dumps(
            event_data,
            ensure_ascii=False,
            default=str,
        )

        with open(
            self.session_file,
            "a",
            encoding="utf-8",
        ) as session:

            session.write(serialized_event + "\n")
            session.flush()

    def load_events(self) -> list[dict]:

        if not self.session_file.exists():
            return []

        return [
            json.loads(event)
            for event in self.session_file
                .read_text(encoding="utf-8")
                .splitlines()
            if event.strip()
        ]
