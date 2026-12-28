import pytest

from emberlog.themes.manager import ThemeManager


def test_default_theme_exists():
    theme = ThemeManager().get("default")

    assert theme["INFO"] == "bold green"


def test_register_custom_theme():
    manager = ThemeManager()

    manager.register(
        "custom",
        {
            "INFO": "bold blue",
            "DEFAULT": "white",
        },
    )

    assert manager.get("custom")["INFO"] == "bold blue"


def test_unknown_theme_raises_error():
    with pytest.raises(ValueError):
        ThemeManager().get("unknown")
