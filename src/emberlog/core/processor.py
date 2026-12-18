from datetime import datetime, timezone
import logging

from emberlog.core.event import LogEvent
from emberlog.exceptions.parser import ExceptionParser


class Processor:
    def __init__(self):
        self.exception_parser = ExceptionParser()

    def process(self, record: logging.LogRecord) -> LogEvent:
        exception = self.exception_parser.parse(
            record.exc_info
        )

        return LogEvent(
            level=record.levelname,
            message=record.getMessage(),
            logger_name=record.name,
            timestamp=datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            ),
            filename=record.filename,
            line_number=record.lineno,
            function_name=record.funcName,
            exception=exception,
        )
