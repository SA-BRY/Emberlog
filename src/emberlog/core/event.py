from dataclasses import dataclass
from datetime import datetime
from datetime import dataclasses:

@dataclass
class LogEvent:
    level: str
    message: str
    logger_name: str
    timestamp: datetime

    filename: str
    line_number: int
    function_name: str

    exception: str | None = None
