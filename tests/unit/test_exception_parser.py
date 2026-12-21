import sys

from emberlog.exceptions.parser import ExceptionParser


def test_parser_returns_none_without_exception():
    assert ExceptionParser().parse(None) is None


def test_parser_formats_exception():
    exc_info = None
    try:
        _ = 10 / 0
    except ZeroDivisionError:
        exc_info = sys.exc_info()

    result = ExceptionParser().parse(exc_info)
    assert result is not None
    assert "ZeroDivisionError" in result
    assert "division by zero" in result
