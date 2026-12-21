from rich.text import Text

from emberlog.core.event import LogEvent
from emberlog.renderers.base import BaseRenderer
from emberlog.themes.default import DEFAULT_THEME


class RichRenderer(BaseRenderer):
    def __init__(self, theme: dict[str, str] | None = None):
        self.theme = theme or DEFAULT_THEME

    def render(self, event: LogEvent) -> Text:
        text = Text()

        style = self.theme.get(
            event.level,
            self.theme.get("DEFAULT", "white"),
        )

        text.append(f"[{event.level}] ", style=style)
        text.append(event.message)

        if event.exception:
            text.append("\n")
            text.append(event.exception, style="red")

        return text
