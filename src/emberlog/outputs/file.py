from pathlib import Path

from emberlog.core.event import LogEvent


class FileOutput:

    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def write(self, event: LogEvent) -> None:

        timestamp = event.timestamp.astimezone().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        message = (
            f"[{timestamp}] "
            f"[{event.level}] "
            f"{event.message}"
        )

        if event.exception:
            message += f"\n{event.exception}"

        with self.filepath.open("a", encoding="utf-8") as file:
            file.write(message + "\n")
