from aetherflow.requirements import parse_requirement_names, read_requirement_names


def test_parse_requirement_names():
    lines = [
        "FastAPI==0.110.0",
        "uvicorn[standard]>=0.29  # the server",
        "# a comment",
        "",
        "-r other.txt",
        "-e .",
        "git+https://github.com/example/repo@v1",
        "Torch_Vision ; python_version >= '3.9'",
        "my-pkg @ https://example.com/my_pkg.whl",
    ]
    text = "\n".join(lines)
    assert parse_requirement_names(text) == ["fastapi", "uvicorn", "torch-vision", "my-pkg"]


def test_read_requirement_names(tmp_path):
    path = tmp_path / "requirements.txt"
    path.write_text("flask\nnumpy\n")
    assert read_requirement_names(path) == ["flask", "numpy"]


def test_read_missing_file(tmp_path):
    assert read_requirement_names(tmp_path / "requirements.txt") == []
