from emberlog import configure
from emberlog.core.handler import EmberlogHandler


def test_configure_returns_logger():
    logger = configure(
        level="DEBUG",
        renderer="plain",
        logger_name="emberlog.api.test",
    )

    try:
        assert logger.level == 10
        assert any(
            isinstance(handler, EmberlogHandler)
            for handler in logger.handlers
        )
    finally:
        for handler in logger.handlers[:]:
            if isinstance(handler, EmberlogHandler):
                logger.removeHandler(handler)
                handler.close()


def test_configure_writes_to_file(tmp_path):
    filepath = tmp_path / "app.log"

    logger = configure(
        renderer="plain",
        file=str(filepath),
        logger_name="emberlog.api.file.test",
    )
    logger.propagate = False

    try:
        logger.info("Public API works")

        content = filepath.read_text(encoding="utf-8")
        assert "Public API works" in content
    finally:
        for handler in logger.handlers[:]:
            if isinstance(handler, EmberlogHandler):
                logger.removeHandler(handler)
                handler.close()