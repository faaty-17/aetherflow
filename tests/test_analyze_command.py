from typer.testing import CliRunner

from aetherflow.cli import app

runner = CliRunner()


def test_analyze_lists_dependency_files(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert result.exit_code == 0
    assert "requirements.txt" in result.output


def test_analyze_missing_directory(tmp_path):
    result = runner.invoke(app, ["analyze", str(tmp_path / "nope")])
    assert result.exit_code == 1
