from io import StringIO

from rich.console import Console
from rich.text import Text

from emberlog.outputs.terminal import TerminalOutput


def test_terminal_output_writes_content():
    stream = StringIO()
    console = Console(file=stream, force_terminal=False)

    output = TerminalOutput(console=console)
    output.write(Text("Server started"))

    assert "Server started" in stream.getvalue()
