from dataclasses import dataclass
from pathlib import Path

from aetherflow.dockerfile import CannotGenerateError, generate_dockerfile
from aetherflow.dockerignore import generate_dockerignore
from aetherflow.profile import ProjectProfile
from aetherflow.workflow import generate_workflow

WORKFLOW_PATH = ".github/workflows/ci.yml"


@dataclass(frozen=True)
class PlannedFile:
    name: str
    content: str
    exists: bool
    reason: str = "already exists"


def _refuse_symlinked_directories(root: Path, name: str) -> None:
    current = root
    for part in Path(name).parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise CannotGenerateError(f"refusing to write through a symlinked directory: {part}")


def plan_files(root: Path, profile: ProjectProfile) -> list[PlannedFile]:
    """Prepare the files to generate. Raises CannotGenerateError if unsupported."""
    contents = {
        "Dockerfile": generate_dockerfile(profile),
        ".dockerignore": generate_dockerignore(),
        WORKFLOW_PATH: generate_workflow(profile, with_docker=True),
    }
    planned = []
    for name, content in contents.items():
        _refuse_symlinked_directories(root, name)
        target = root / name
        exists = target.exists() or target.is_symlink()
        reason = "already exists"
        if name == WORKFLOW_PATH and not exists and profile.existing.ci_workflows:
            exists = True
            reason = "is not needed: a CI workflow already exists"
        planned.append(PlannedFile(name, content, exists, reason))
    return planned
