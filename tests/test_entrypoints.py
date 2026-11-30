from aetherflow.entrypoints import EntryPoint, detect_entrypoints


def test_fastapi_app(tmp_path):
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    assert detect_entrypoints(tmp_path) == [EntryPoint("fastapi", "main.py", "app")]


def test_flask_app_in_subdirectory(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text("from flask import Flask\nserver = Flask(__name__)\n")
    assert detect_entrypoints(tmp_path) == [EntryPoint("flask", "src/app.py", "server")]


def test_annotated_assignment(tmp_path):
    (tmp_path / "api.py").write_text("from fastapi import FastAPI\napp: FastAPI = FastAPI()\n")
    assert detect_entrypoints(tmp_path) == [EntryPoint("fastapi", "api.py", "app")]


def test_script_with_main_guard(tmp_path):
    (tmp_path / "train.py").write_text('if __name__ == "__main__":\n    pass\n')
    assert detect_entrypoints(tmp_path) == [EntryPoint("script", "train.py", None)]


def test_apps_come_before_scripts(tmp_path):
    (tmp_path / "a_train.py").write_text('if __name__ == "__main__":\n    pass\n')
    (tmp_path / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    kinds = [entry.kind for entry in detect_entrypoints(tmp_path)]
    assert kinds == ["fastapi", "script"]


def test_invalid_python_is_ignored(tmp_path):
    (tmp_path / "broken.py").write_text("def broken(:\n")
    assert detect_entrypoints(tmp_path) == []


def test_virtualenv_and_hidden_dirs_are_skipped(tmp_path):
    code = "from fastapi import FastAPI\napp = FastAPI()\n"
    for name in ("venv", ".venv", "node_modules"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "x.py").write_text(code)
    assert detect_entrypoints(tmp_path) == []


def test_code_is_never_executed(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "evil.py").write_text('open("executed.txt", "w").write("x")\n')
    detect_entrypoints(tmp_path)
    assert not (tmp_path / "executed.txt").exists()
