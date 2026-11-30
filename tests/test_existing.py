from aetherflow.existing import detect_existing


def test_dockerfile_and_variants(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n")
    (tmp_path / "Dockerfile.dev").write_text("FROM python:3.12\n")
    assert detect_existing(tmp_path).dockerfiles == ["Dockerfile", "Dockerfile.dev"]


def test_compose_files(tmp_path):
    (tmp_path / "docker-compose.yml").write_text("services: {}\n")
    assert detect_existing(tmp_path).compose_files == ["docker-compose.yml"]


def test_dockerignore(tmp_path):
    (tmp_path / ".dockerignore").write_text("venv\n")
    assert detect_existing(tmp_path).dockerignore is True


def test_ci_workflows(tmp_path):
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text("name: x\n")
    (workflows / "notes.txt").write_text("not a workflow\n")
    assert detect_existing(tmp_path).ci_workflows == [".github/workflows/ci.yml"]


def test_nothing_found(tmp_path):
    existing = detect_existing(tmp_path)
    assert existing.dockerfiles == []
    assert existing.compose_files == []
    assert existing.dockerignore is False
    assert existing.ci_workflows == []


def test_directory_named_dockerfile_is_ignored(tmp_path):
    (tmp_path / "Dockerfile").mkdir()
    assert detect_existing(tmp_path).dockerfiles == []
