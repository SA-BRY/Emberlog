import logging
from collections.abc import Sequence
from emberlog.outputs.file import FileOutput
from emberlog.core.processor import Processor
from emberlog.outputs.base import Output
from emberlog.renderers.base import BaseRenderer


class EmberlogHandler(logging.Handler):
    def __init__(
        self,
        renderer: BaseRenderer,
        outputs: Sequence[Output],
        level: int = logging.NOTSET,
    ):
        super().__init__(level)

        self.processor = Processor()
        self.renderer = renderer
        self.outputs = list(outputs)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            event = self.processor.process(record)
            content = self.renderer.render(event)

            for output in self.outputs:
                if isinstance(output, FileOutput):
                     output.write(event)
                else:
                     output.write(content)

        except Exception:  # noqa: BLE001
            self.handleError(record)
