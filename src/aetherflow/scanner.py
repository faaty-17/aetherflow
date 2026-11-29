from pathlib import Path

DEPENDENCY_FILES = [
    "requirements.txt",
    "pyproject.toml",
    "Pipfile",
    "environment.yml",
    "setup.py",
    "setup.cfg",
]


def find_dependency_files(root: Path) -> list[str]:
    """Return the known dependency files present directly in root.

    Only checks file names. Never reads or executes file contents.
    """
    found = []
    for name in DEPENDENCY_FILES:
        candidate = root / name
        if candidate.is_file() and not candidate.is_symlink():
            found.append(name)
    return found
