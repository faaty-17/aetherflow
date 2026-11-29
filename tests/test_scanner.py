from aetherflow.scanner import find_dependency_files


def test_finds_known_files(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    (tmp_path / "README.md").write_text("hello\n")
    assert find_dependency_files(tmp_path) == ["requirements.txt"]


def test_empty_directory(tmp_path):
    assert find_dependency_files(tmp_path) == []


def test_ignores_directory_with_same_name(tmp_path):
    (tmp_path / "requirements.txt").mkdir()
    assert find_dependency_files(tmp_path) == []
