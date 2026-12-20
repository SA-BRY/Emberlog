from typing import Protocol

from rich.text import Text


class Output(Protocol):
    def write(self, content: Text) -> None:
        ...