import re
from pathlib import Path

MAX_BYTES = 1_000_000

_NAME_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def normalize(name: str) -> str:
    """Normalize a package name (PEP 503 style)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_requirement_names(text: str) -> list[str]:
    """Extract normalized package names from the text of a requirements file.

    Pure text parsing. Options (-r, -e ...) and direct URLs are skipped.
    """
    names = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        head = line.split("@", 1)[0]
        if "://" in head:
            continue
        match = _NAME_RE.match(line)
        if match:
            names.append(normalize(match.group(1)))
    return names


def read_requirement_names(path: Path) -> list[str]:
    """Read a requirements file as text (size limited) and return package names."""
    if path.is_symlink() or not path.is_file():
        return []
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES)
    return parse_requirement_names(data.decode("utf-8", errors="replace"))
