from typer.testing import CliRunner

from aetherflow.cli import app

runner = CliRunner()


def test_analyze_reports_serving(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\ntorch\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "Project type: serving" in result.output


def test_analyze_reports_script(tmp_path):
    (tmp_path / "requirements.txt").write_text("scikit-learn\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "Project type: script" in result.output


def test_analyze_reports_unknown(tmp_path):
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "Project type: unknown" in result.output
