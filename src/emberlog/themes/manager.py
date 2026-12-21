from emberlog.themes.default import DEFAULT_THEME


class ThemeManager:
    def __init__(self):
        self.themes = {
            "default": DEFAULT_THEME.copy(),
        }

    def register(
        self,
        name: str,
        styles: dict[str, str],
    ) -> None:
        if not name:
            raise ValueError("Theme name cannot be empty")

        self.themes[name] = styles.copy()

    def get(self, name: str) -> dict[str, str]:
        if name not in self.themes:
            raise ValueError(f"Unknown theme: {name}")

        return self.themes[name].copy()
