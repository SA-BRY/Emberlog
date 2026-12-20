from dataclasses import dataclass


@dataclass
class EmberlogConfig:
    level: str = "INFO"
    renderer: str = "rich"
    theme: str = "default"
    file: str | None = None

    def validate(self) -> None:
        valid_levels = {
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        }

        if self.level not in valid_levels:
            raise ValueError(
                f"Invalid logging level: {self.level}"
            )

        if self.renderer not in {"rich", "plain"}:
            raise ValueError(
                f"Invalid renderer: {self.renderer}"
            )

        if self.theme != "default" and not self.theme:
            raise ValueError("Theme name cannot be empty")