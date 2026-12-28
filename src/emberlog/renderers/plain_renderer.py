from rich.text import Text

from emberlog.core.event import LogEvent
from emberlog.renderers.base import BaseRenderer


class PlainRenderer(BaseRenderer):
    def render(self, event: LogEvent) -> Text:
        text = Text()

        text.append(f"[{event.level}] ")
        text.append(event.message)

        if event.exception:
            text.append("\n")
            text.append(event.exception)

        return text
