from aetherflow.python_version import detect_python


def test_python_version_file(tmp_path):
    (tmp_path / ".python-version").write_text("3.11.4\n")
    info = detect_python(tmp_path)
    assert (info.version, info.source, info.requires) == ("3.11", ".python-version", None)


def test_runtime_txt(tmp_path):
    (tmp_path / "runtime.txt").write_text("python-3.10.12\n")
    info = detect_python(tmp_path)
    assert (info.version, info.source) == ("3.10", "runtime.txt")


def test_python_version_file_wins_over_runtime(tmp_path):
    (tmp_path / ".python-version").write_text("3.12\n")
    (tmp_path / "runtime.txt").write_text("python-3.9.1\n")
    assert detect_python(tmp_path).version == "3.12"


def test_requires_python_is_not_a_pinned_version(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "x"\nrequires-python = ">=3.10"\n'
    )
    info = detect_python(tmp_path)
    assert info.version is None
    assert info.requires == ">=3.10"


def test_unrecognized_interpreter_is_ignored(tmp_path):
    (tmp_path / ".python-version").write_text("pypy3.9-7.3.9\n")
    assert detect_python(tmp_path).version is None


def test_nothing_found(tmp_path):
    info = detect_python(tmp_path)
    assert (info.version, info.source, info.requires) == (None, None, None)
