from rich import box
from rich.panel import Panel
from rich.text import Text

from emberlog.core.event import LogEvent
from emberlog.renderers.base import BaseRenderer
from emberlog.themes.default import DEFAULT_THEME


class RichRenderer(BaseRenderer):

    def __init__(self, theme: dict[str, str] | None = None):
        self.theme = theme or DEFAULT_THEME

    def render(self, event: LogEvent) -> Panel:

        color = self.theme.get(
            event.level,
            self.theme.get("DEFAULT", "white"),
        )

        timestamp = event.timestamp.astimezone().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        content = Text()
        content.append(event.message)

        if event.exception:
            content.append("\n\n")
            content.append(event.exception, style="red")

        return Panel(
            content,
            title=Text(event.level, style=f"bold {color}"),
            title_align="left",
            subtitle=Text(timestamp, style=color),
            subtitle_align="right",
            border_style=color,
            box=box.ROUNDED,
            padding=(0, 1),
            expand=True,
        )
