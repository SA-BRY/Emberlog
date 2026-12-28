from pathlib import Path

from rich.text import Text


class FileOutput:
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def write(self, content: Text) -> None:
        with self.filepath.open(
            "a",
            encoding="utf-8",
        ) as file:
            file.write(content.plain + "\n")
