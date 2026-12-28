import logging
from io import StringIO

from rich.console import Console

from emberlog.core.handler import EmberlogHandler
from emberlog.outputs.terminal import TerminalOutput
from emberlog.renderers.rich_renderer import RichRenderer


def test_handler_processes_logging_record():
    stream = StringIO()
    console = Console(file=stream, force_terminal=False)

    handler = EmberlogHandler(
        renderer=RichRenderer(),
        outputs=[TerminalOutput(console=console)],
    )

    logger = logging.getLogger("emberlog.integration.test")
    logger.handlers.clear()
    logger.propagate = False
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)

    try:
        logger.info("Server started")

        result = stream.getvalue()

        assert "INFO" in result
        assert "Server started" in result
    finally:
        logger.removeHandler(handler)
        handler.close()
