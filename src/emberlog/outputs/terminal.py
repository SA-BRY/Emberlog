from rich.console import Console
from rich.text import Text


class TerminalOutput:
    def __init__(self, console: Console | None = None):
        self.console = console or Console()

    def write(self, content: Text) -> None:
        self.console.print(content)
