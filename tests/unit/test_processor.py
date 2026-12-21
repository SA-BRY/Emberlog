import logging

from emberlog.core.processor import Processor


def test_processor_converts_log_record_to_event():
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="/app/main.py",
        lineno=15,
        msg="Server started",
        args=(),
        exc_info=None,
    )

    event = Processor().process(record)

    assert event.level == "INFO"
    assert event.message == "Server started"
    assert event.logger_name == "test_logger"
    assert event.filename == "main.py"
    assert event.line_number == 15
    assert event.exception is None


def test_processor_formats_message_arguments():
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="/app/main.py",
        lineno=20,
        msg="User %s logged in",
        args=("Mona",),
        exc_info=None,
    )

    event = Processor().process(record)

    assert event.message == "User Mona logged in"
