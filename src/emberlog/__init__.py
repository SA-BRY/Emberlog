"""Emberlog: Beautiful logs. Clearer errors."""

import logging

from emberlog.core.config import EmberlogConfig
from emberlog.core.handler import EmberlogHandler
from emberlog.outputs.file import FileOutput
from emberlog.outputs.terminal import TerminalOutput
from emberlog.renderers.plain_renderer import PlainRenderer
from emberlog.renderers.rich_renderer import RichRenderer
from emberlog.themes.manager import ThemeManager


__version__ = "0.1.0"


def configure(
    level: str = "INFO",
    renderer: str = "rich",
    theme: str = "default",
    file: str | None = None,
    logger_name: str | None = None,
) -> logging.Logger:
    config = EmberlogConfig(
        level=level.upper(),
        renderer=renderer.lower(),
        theme=theme,
        file=file,
    )
    config.validate()

    if config.renderer == "rich":
        theme_manager = ThemeManager()
        selected_theme = theme_manager.get(config.theme)
        selected_renderer = RichRenderer(selected_theme)
    else:
        selected_renderer = PlainRenderer()

    outputs = [TerminalOutput()]

    if config.file:
        outputs.append(FileOutput(config.file))

    handler = EmberlogHandler(
        renderer=selected_renderer,
        outputs=outputs,
        level=logging.NOTSET,
    )

    logger = (
        logging.getLogger(logger_name)
        if logger_name
        else logging.getLogger()
    )

    logger.setLevel(getattr(logging, config.level))

    for existing_handler in logger.handlers[:]:
        if isinstance(existing_handler, EmberlogHandler):
            logger.removeHandler(existing_handler)
            existing_handler.close()

    logger.addHandler(handler)

    return logger
