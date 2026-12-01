from dataclasses import dataclass
from pathlib import Path

from aetherflow.dockerfile import generate_dockerfile
from aetherflow.dockerignore import generate_dockerignore
from aetherflow.profile import ProjectProfile


@dataclass(frozen=True)
class PlannedFile:
    name: str
    content: str
    exists: bool


def plan_files(root: Path, profile: ProjectProfile) -> list[PlannedFile]:
    """Prepare the files to generate. Raises CannotGenerateError if unsupported."""
    contents = {
        "Dockerfile": generate_dockerfile(profile),
        ".dockerignore": generate_dockerignore(),
    }
    planned = []
    for name, content in contents.items():
        target = root / name
        planned.append(PlannedFile(name, content, target.exists() or target.is_symlink()))
    return planned
