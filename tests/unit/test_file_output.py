from rich.text import Text

from emberlog.outputs.file import FileOutput


def test_file_output_writes_content(tmp_path):
    filepath = tmp_path / "logs" / "test.log"
    output = FileOutput(str(filepath))

    output.write(Text("Server started"))
    output.write(Text("Database connected"))

    content = filepath.read_text(encoding="utf-8")

    assert "Server started" in content
    assert "Database connected" in content


def test_file_output_does_not_write_ansi_styles(tmp_path):
    filepath = tmp_path / "test.log"
    output = FileOutput(str(filepath))

    output.write(Text("Important", style="bold red"))

    content = filepath.read_text(encoding="utf-8")

    assert "Important" in content
    assert "\x1b[" not in content
