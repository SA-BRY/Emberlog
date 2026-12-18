import traceback
from types import TracebackType


class ExceptionParser:
    def parse(
        self,
        exc_info: tuple[
            type[BaseException],
            BaseException,
            TracebackType | None,
        ] | None,
    ) -> str | None:
        if exc_info is None:
            return None

        return "".join(
            traceback.format_exception(*exc_info)
        )
