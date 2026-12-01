from dataclasses import asdict, dataclass
from pathlib import Path

from aetherflow.entrypoints import EntryPoint, detect_entrypoints
from aetherflow.existing import ExistingFiles, detect_existing
from aetherflow.frameworks import Framework, detect_frameworks
from aetherflow.project_type import detect_project_type
from aetherflow.pyproject import read_pyproject_names
from aetherflow.python_version import PythonInfo, detect_python
from aetherflow.requirements import read_requirement_names
from aetherflow.scanner import find_dependency_files

SCHEMA_VERSION = "0.1"


@dataclass(frozen=True)
class ProjectProfile:
    """Structured result of analyzing a repository. Contract for later stages."""

    schema_version: str
    repository: str
    dependency_files: list[str]
    python: PythonInfo
    frameworks: list[Framework]
    entrypoints: list[EntryPoint]
    existing: ExistingFiles
    has_tests: bool
    project_type: str

    def to_dict(self) -> dict:
        return asdict(self)


def _has_tests(root: Path) -> bool:
    for name in ("tests", "test"):
        candidate = root / name
        if candidate.is_dir() and not candidate.is_symlink():
            return True
    return any(path.is_file() and not path.is_symlink() for path in root.glob("test_*.py"))


def build_profile(root: Path) -> ProjectProfile:
    """Analyze a repository directory statically and return its profile."""
    files = find_dependency_files(root)
    names: list[str] = []
    if "requirements.txt" in files:
        names.extend(read_requirement_names(root / "requirements.txt"))
    if "pyproject.toml" in files:
        names.extend(read_pyproject_names(root / "pyproject.toml"))
    frameworks = detect_frameworks(names)
    return ProjectProfile(
        schema_version=SCHEMA_VERSION,
        repository=root.name,
        dependency_files=files,
        python=detect_python(root),
        frameworks=frameworks,
        entrypoints=detect_entrypoints(root),
        existing=detect_existing(root),
        has_tests=_has_tests(root),
        project_type=detect_project_type(frameworks),
    )
