import json

from typer.testing import CliRunner

from aetherflow.cli import app
from aetherflow.profile import build_profile

runner = CliRunner()


def test_profile_contains_python(tmp_path):
    (tmp_path / ".python-version").write_text("3.12.1\n")
    assert build_profile(tmp_path).python.version == "3.12"


def test_text_output_shows_python_version(tmp_path):
    (tmp_path / ".python-version").write_text("3.11.4\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "Python version: 3.11 (from .python-version)" in result.output


def test_text_output_python_not_determined(tmp_path):
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "Python version: not determined" in result.output


def test_json_contains_python(tmp_path):
    (tmp_path / ".python-version").write_text("3.12.1\n")
    result = runner.invoke(app, ["analyze", str(tmp_path), "--json"])
    data = json.loads(result.output)
    assert data["python"] == {"version": "3.12", "source": ".python-version", "requires": None}
