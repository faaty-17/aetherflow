import tomllib
from pathlib import Path

from aetherflow.requirements import MAX_BYTES, normalize, parse_requirement_names


def _table(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def _strings(value: object) -> list[str]:
    if isinstance(value, list):
        return [item for item in value if isinstance(item, str)]
    return []


def read_pyproject_names(path: Path) -> list[str]:
    """Read dependency names from a pyproject.toml (PEP 621 and Poetry).

    The file is parsed as data (size limited). Nothing is executed or imported.
    Invalid files return an empty list.
    """
    if path.is_symlink() or not path.is_file():
        return []
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES)
    try:
        doc = tomllib.loads(data.decode("utf-8", errors="replace"))
    except tomllib.TOMLDecodeError:
        return []

    names: list[str] = []
    project = _table(doc.get("project"))
    names.extend(parse_requirement_names("\n".join(_strings(project.get("dependencies")))))
    for group in _table(project.get("optional-dependencies")).values():
        names.extend(parse_requirement_names("\n".join(_strings(group))))

    poetry = _table(_table(_table(doc.get("tool")).get("poetry")).get("dependencies"))
    for key in poetry:
        if key.lower() != "python":
            names.append(normalize(key))
    return list(dict.fromkeys(names))
