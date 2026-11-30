import pytest

from aetherflow.profile import build_profile
from aetherflow.report import find_uncertainties, render_report, write_text_safely

FASTAPI_APP = "from fastapi import FastAPI\napp = FastAPI()\n"


def test_render_report_sections(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    (tmp_path / "main.py").write_text(FASTAPI_APP)
    text = render_report(build_profile(tmp_path))
    assert "# AetherFlow report:" in text
    assert "FastAPI (serving)" in text
    assert "`main.py:app` (fastapi)" in text
    assert "## Things AetherFlow could not determine" in text


def test_uncertainties_for_empty_project(tmp_path):
    notes = find_uncertainties(build_profile(tmp_path))
    joined = " ".join(notes)
    assert "Project type could not be determined" in joined
    assert "No entry point found" in joined
    assert "No dependency file found" in joined


def test_no_uncertainties_for_complete_project(tmp_path):
    (tmp_path / "requirements.txt").write_text("fastapi\n")
    (tmp_path / "main.py").write_text(FASTAPI_APP)
    (tmp_path / ".python-version").write_text("3.11\n")
    assert find_uncertainties(build_profile(tmp_path)) == []


def test_existing_files_are_noted(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n")
    notes = find_uncertainties(build_profile(tmp_path))
    assert any("Dockerfile already exists" in note for note in notes)


def test_write_new_file(tmp_path):
    target = tmp_path / "report.md"
    write_text_safely(target, "hello\n")
    assert target.read_text() == "hello\n"


def test_refuses_to_overwrite_without_force(tmp_path):
    target = tmp_path / "report.md"
    target.write_text("old\n")
    with pytest.raises(FileExistsError):
        write_text_safely(target, "new\n")
    assert target.read_text() == "old\n"


def test_force_overwrites(tmp_path):
    target = tmp_path / "report.md"
    target.write_text("old\n")
    write_text_safely(target, "new\n", force=True)
    assert target.read_text() == "new\n"


def test_refuses_symlink(tmp_path):
    real = tmp_path / "real.md"
    real.write_text("x\n")
    link = tmp_path / "link.md"
    link.symlink_to(real)
    with pytest.raises(FileExistsError):
        write_text_safely(link, "y\n", force=True)
    assert real.read_text() == "x\n"
