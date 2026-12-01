from aetherflow.profile import build_profile


def test_tests_directory(tmp_path):
    (tmp_path / "tests").mkdir()
    assert build_profile(tmp_path).has_tests is True


def test_test_file_at_root(tmp_path):
    (tmp_path / "test_app.py").write_text("def test_x():\n    pass\n")
    assert build_profile(tmp_path).has_tests is True


def test_no_tests(tmp_path):
    assert build_profile(tmp_path).has_tests is False
