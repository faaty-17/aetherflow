import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from aetherflow.requirements import MAX_BYTES

_VERSION_RE = re.compile(r"\s*(?:python-)?(\d+)\.(\d+)")


@dataclass(frozen=True)
class PythonInfo:
    version: str | None
    source: str | None
    requires: str | None


def _read_text(path: Path) -> str | None:
    if path.is_symlink() or not path.is_file():
        return None
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES)
    return data.decode("utf-8", errors="replace")


def _major_minor(text: str) -> str | None:
    match = _VERSION_RE.match(text)
    if match is None:
        return None
    return f"{match.group(1)}.{match.group(2)}"


def _requires_python(path: Path) -> str | None:
    text = _read_text(path)
    if text is None:
        return None
    try:
        doc = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return None
    project = doc.get("project")
    if isinstance(project, dict):
        value = project.get("requires-python")
        if isinstance(value, str):
            return value
    return None


def detect_python(root: Path) -> PythonInfo:
    """Find the Python version of a project. Files are read as text only."""
    requires = _requires_python(root / "pyproject.toml")
    for name in (".python-version", "runtime.txt"):
        text = _read_text(root / name)
        if text is not None:
            version = _major_minor(text)
            if version is not None:
                return PythonInfo(version, name, requires)
    return PythonInfo(None, None, requires)
