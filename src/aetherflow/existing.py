from dataclasses import dataclass
from pathlib import Path

COMPOSE_NAMES = ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml")
MAX_WORKFLOWS = 50


@dataclass(frozen=True)
class ExistingFiles:
    dockerfiles: list[str]
    compose_files: list[str]
    dockerignore: bool
    ci_workflows: list[str]


def _is_regular_file(path: Path) -> bool:
    return path.is_file() and not path.is_symlink()


def detect_existing(root: Path) -> ExistingFiles:
    """List existing Docker and CI files by name. Contents are never read."""
    dockerfiles: list[str] = []
    if _is_regular_file(root / "Dockerfile"):
        dockerfiles.append("Dockerfile")
    for path in sorted(root.glob("Dockerfile.*")):
        if _is_regular_file(path):
            dockerfiles.append(path.name)

    compose = [name for name in COMPOSE_NAMES if _is_regular_file(root / name)]

    workflows: list[str] = []
    github_dir = root / ".github"
    workflows_dir = github_dir / "workflows"
    safe = not github_dir.is_symlink() and not workflows_dir.is_symlink()
    if safe and workflows_dir.is_dir():
        for path in sorted(workflows_dir.iterdir()):
            if path.suffix in (".yml", ".yaml") and _is_regular_file(path):
                workflows.append(f".github/workflows/{path.name}")
                if len(workflows) >= MAX_WORKFLOWS:
                    break

    return ExistingFiles(
        dockerfiles=dockerfiles,
        compose_files=compose,
        dockerignore=_is_regular_file(root / ".dockerignore"),
        ci_workflows=workflows,
    )
