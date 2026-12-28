from abc import ABC, abstractmethod

from rich.text import Text

from emberlog.core.event import LogEvent


class BaseRenderer(ABC):
    @abstractmethod
    def render(self, event: LogEvent) -> Text:
        raise NotImplementedError
