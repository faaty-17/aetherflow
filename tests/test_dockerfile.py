import pytest

from aetherflow.dockerfile import CannotGenerateError, generate_dockerfile
from aetherflow.profile import build_profile

FASTAPI_APP = "from fastapi import FastAPI\napp = FastAPI()\n"


def make_project(tmp_path, python="3.11"):
    (tmp_path / "requirements.txt").write_text("fastapi\nuvicorn\n")
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text(FASTAPI_APP)
    if python:
        (tmp_path / ".python-version").write_text(python + "\n")
    return build_profile(tmp_path)


def test_generates_dockerfile_for_fastapi(tmp_path):
    text = generate_dockerfile(make_project(tmp_path))
    assert "FROM python:3.11-slim" in text
    assert "COPY requirements.txt ." in text
    assert 'CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]' in text


def test_runs_as_non_root_and_has_healthcheck(tmp_path):
    text = generate_dockerfile(make_project(tmp_path))
    assert "USER appuser" in text
    assert "HEALTHCHECK" in text


def test_defaults_python_with_a_note(tmp_path):
    text = generate_dockerfile(make_project(tmp_path, python=None))
    assert "FROM python:3.12-slim" in text
    assert "defaulting to 3.12" in text


def test_requires_python_text_cannot_inject_instructions(tmp_path):
    make_project(tmp_path, python=None)
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "x"\nrequires-python = ">=3.10\\nRUN evil"\n'
    )
    text = generate_dockerfile(build_profile(tmp_path))
    assert not any(line.startswith("RUN evil") for line in text.splitlines())
    assert "FROM python:3.12-slim" in text


def test_no_entrypoint(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    with pytest.raises(CannotGenerateError, match="no FastAPI entry point"):
        generate_dockerfile(build_profile(tmp_path))


def test_no_requirements_file(tmp_path):
    (tmp_path / "main.py").write_text(FASTAPI_APP)
    with pytest.raises(CannotGenerateError, match="requirements.txt"):
        generate_dockerfile(build_profile(tmp_path))


def test_several_entrypoints(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    (tmp_path / "main.py").write_text(FASTAPI_APP)
    (tmp_path / "other.py").write_text(FASTAPI_APP)
    with pytest.raises(CannotGenerateError, match="several FastAPI entry points"):
        generate_dockerfile(build_profile(tmp_path))


def test_src_layout_is_not_supported(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    (tmp_path / "src" / "app").mkdir(parents=True)
    (tmp_path / "src" / "app" / "main.py").write_text(FASTAPI_APP)
    with pytest.raises(CannotGenerateError, match="src layout"):
        generate_dockerfile(build_profile(tmp_path))
