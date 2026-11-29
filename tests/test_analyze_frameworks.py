from typer.testing import CliRunner

from aetherflow.cli import app

runner = CliRunner()


def test_analyze_detects_frameworks(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi==0.110.0\ntorch\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert result.exit_code == 0
    assert "FastAPI (serving)" in result.output
    assert "PyTorch (ml)" in result.output
