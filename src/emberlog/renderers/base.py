from abc import ABC, abstractmethod

from rich.console import RenderableType

from emberlog.core.event import LogEvent


class BaseRenderer(ABC):
    @abstractmethod
    def render(self, event: LogEvent) -> RenderableType:
        raise NotImplementedError
