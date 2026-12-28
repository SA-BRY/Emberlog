from datetime import datetime, timezone

from emberlog.core.event import LogEvent
from emberlog.renderers.plain_renderer import PlainRenderer
from emberlog.renderers.rich_renderer import RichRenderer


def create_event():
    return LogEvent(
        level="INFO",
        message="Server started",
        logger_name="test_logger",
        timestamp=datetime.now(timezone.utc),
        filename="main.py",
        line_number=10,
        function_name="main",
    )


def test_plain_renderer():
    result = PlainRenderer().render(create_event())

    assert result.plain == "[INFO] Server started"


def test_rich_renderer():
    result = RichRenderer().render(create_event())

    assert result.plain == "[INFO] Server started"
    assert result.spans
