from typer.testing import CliRunner

from aetherflow.cli import app

runner = CliRunner()


def _make_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "requirements.txt").write_text("fastapi\n")
    return repo


def test_report_is_written(tmp_path):
    repo = _make_repo(tmp_path)
    target = tmp_path / "report.md"
    result = runner.invoke(app, ["analyze", str(repo), "--report", str(target)])
    assert result.exit_code == 0
    assert "# AetherFlow report: repo" in target.read_text()


def test_report_refuses_to_overwrite(tmp_path):
    repo = _make_repo(tmp_path)
    target = tmp_path / "report.md"
    target.write_text("old\n")
    result = runner.invoke(app, ["analyze", str(repo), "--report", str(target)])
    assert result.exit_code == 1
    assert target.read_text() == "old\n"


def test_report_force_overwrites(tmp_path):
    repo = _make_repo(tmp_path)
    target = tmp_path / "report.md"
    target.write_text("old\n")
    result = runner.invoke(app, ["analyze", str(repo), "--report", str(target), "--force"])
    assert result.exit_code == 0
    assert "# AetherFlow report: repo" in target.read_text()
