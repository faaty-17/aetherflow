import json

from typer.testing import CliRunner

from aetherflow.cli import app
from aetherflow.profile import build_profile

runner = CliRunner()


def test_profile_contains_existing(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n")
    assert build_profile(tmp_path).existing.dockerfiles == ["Dockerfile"]


def test_text_output_lists_existing_files(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "Existing Docker/CI files:" in result.output
    assert "  - Dockerfile" in result.output


def test_text_output_without_existing_files(tmp_path):
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "No existing Docker/CI files." in result.output


def test_json_contains_existing(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n")
    result = runner.invoke(app, ["analyze", str(tmp_path), "--json"])
    data = json.loads(result.output)
    assert data["existing"] == {
        "dockerfiles": ["Dockerfile"],
        "compose_files": [],
        "dockerignore": False,
        "ci_workflows": [],
    }
