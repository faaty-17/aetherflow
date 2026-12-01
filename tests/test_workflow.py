import pytest
import yaml

from aetherflow.dockerfile import CannotGenerateError
from aetherflow.profile import build_profile
from aetherflow.workflow import generate_workflow


def make_project(tmp_path, python="3.11", tests=False):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    if python:
        (tmp_path / ".python-version").write_text(python + "\n")
    if tests:
        (tmp_path / "tests").mkdir()
    return build_profile(tmp_path)


def step_names(text):
    steps = yaml.safe_load(text)["jobs"]["build"]["steps"]
    return [step.get("name") for step in steps]


def test_valid_yaml_with_expected_steps(tmp_path):
    text = generate_workflow(make_project(tmp_path))
    names = step_names(text)
    assert "Install dependencies" in names
    assert "Build Docker image" in names
    assert "Run tests" not in names


def test_python_version_is_a_quoted_string(tmp_path):
    text = generate_workflow(make_project(tmp_path, python="3.10"))
    steps = yaml.safe_load(text)["jobs"]["build"]["steps"]
    assert steps[1]["with"]["python-version"] == "3.10"


def test_tests_step_only_when_tests_exist(tmp_path):
    text = generate_workflow(make_project(tmp_path, tests=True))
    assert "Run tests" in step_names(text)


def test_docker_step_is_optional(tmp_path):
    text = generate_workflow(make_project(tmp_path), with_docker=False)
    assert "Build Docker image" not in step_names(text)


def test_default_python_with_a_note(tmp_path):
    text = generate_workflow(make_project(tmp_path, python=None))
    assert "defaulting to 3.12" in text
    steps = yaml.safe_load(text)["jobs"]["build"]["steps"]
    assert steps[1]["with"]["python-version"] == "3.12"


def test_pyproject_only_project(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\n')
    text = generate_workflow(build_profile(tmp_path))
    assert "run: pip install ." in text


def test_no_dependency_file(tmp_path):
    with pytest.raises(CannotGenerateError, match="no requirements.txt"):
        generate_workflow(build_profile(tmp_path))


def test_minimal_permissions(tmp_path):
    text = generate_workflow(make_project(tmp_path))
    assert yaml.safe_load(text)["permissions"] == {"contents": "read"}


def test_requires_python_text_cannot_inject_steps(tmp_path):
    make_project(tmp_path, python=None)
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "x"\nrequires-python = ">=3.10\\n      - run: evil"\n'
    )
    text = generate_workflow(build_profile(tmp_path))
    assert all(line.startswith("#") for line in text.splitlines() if "evil" in line)
    steps = yaml.safe_load(text)["jobs"]["build"]["steps"]
    assert all("evil" not in str(step) for step in steps)
