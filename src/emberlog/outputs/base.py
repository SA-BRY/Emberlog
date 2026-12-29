from typing import Protocol
from rich.console import RenderableType


class Output(Protocol):

    def write(self, content: RenderableType) -> None:
        ...
