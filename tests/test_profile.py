import json

from typer.testing import CliRunner

from aetherflow.cli import app
from aetherflow.profile import SCHEMA_VERSION, build_profile

runner = CliRunner()


def test_build_profile(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\ntorch\n")
    profile = build_profile(tmp_path)
    assert profile.schema_version == SCHEMA_VERSION
    assert profile.repository == tmp_path.name
    assert profile.dependency_files == ["requirements.txt"]
    assert [f.name for f in profile.frameworks] == ["FastAPI", "PyTorch"]
    assert profile.project_type == "serving"


def test_json_output(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    result = runner.invoke(app, ["analyze", str(tmp_path), "--json"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["schema_version"] == SCHEMA_VERSION
    assert data["project_type"] == "serving"
    assert data["frameworks"] == [{"name": "FastAPI", "kind": "serving"}]
    assert "Repository:" not in result.output
