from typer.testing import CliRunner

from aetherflow.cli import app

runner = CliRunner()


def test_analyze_detects_frameworks_from_pyproject(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "x"\ndependencies = ["fastapi", "mlflow"]\n'
    )
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert result.exit_code == 0
    assert "FastAPI (serving)" in result.output
    assert "MLflow (tracking)" in result.output
