from aetherflow.pyproject import read_pyproject_names


def test_pep621_dependencies(tmp_path):
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[project]\nname = "x"\ndependencies = ["FastAPI>=0.100", "torch"]\n'
        '[project.optional-dependencies]\ndev = ["pytest", "torch"]\n'
    )
    assert read_pyproject_names(path) == ["fastapi", "torch", "pytest"]


def test_poetry_dependencies(tmp_path):
    path = tmp_path / "pyproject.toml"
    path.write_text('[tool.poetry.dependencies]\npython = "^3.11"\nFlask = "^3.0"\n')
    assert read_pyproject_names(path) == ["flask"]


def test_invalid_toml(tmp_path):
    path = tmp_path / "pyproject.toml"
    path.write_text("[project\n")
    assert read_pyproject_names(path) == []


def test_missing_file(tmp_path):
    assert read_pyproject_names(tmp_path / "pyproject.toml") == []
