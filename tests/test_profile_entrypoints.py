import json

from typer.testing import CliRunner

from aetherflow.cli import app
from aetherflow.profile import build_profile

runner = CliRunner()


def test_profile_contains_entrypoints(tmp_path):
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    profile = build_profile(tmp_path)
    assert [(e.kind, e.file, e.variable) for e in profile.entrypoints] == [
        ("fastapi", "main.py", "app")
    ]


def test_text_output_lists_entrypoints(tmp_path):
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "main.py:app (fastapi)" in result.output


def test_text_output_without_entrypoint(tmp_path):
    result = runner.invoke(app, ["analyze", str(tmp_path)])
    assert "No entry point detected." in result.output


def test_json_contains_entrypoints(tmp_path):
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    result = runner.invoke(app, ["analyze", str(tmp_path), "--json"])
    data = json.loads(result.output)
    assert data["entrypoints"] == [{"kind": "fastapi", "file": "main.py", "variable": "app"}]
