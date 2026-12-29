from rich.console import Console, RenderableType


class TerminalOutput:

    def __init__(self, console: Console | None = None):
        self.console = console or Console()

    def write(self, content: RenderableType) -> None:
        self.console.print(content)
