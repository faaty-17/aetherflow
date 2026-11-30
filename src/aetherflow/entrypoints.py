import ast
import os
from dataclasses import dataclass
from pathlib import Path

from aetherflow.requirements import MAX_BYTES

SKIP_DIRS = {
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    "tests",
    "test",
    "build",
    "dist",
    "site-packages",
    "docs",
}
MAX_DEPTH = 3
MAX_FILES = 200
MAX_ENTRYPOINTS = 10
APP_CLASSES = {"FastAPI": "fastapi", "Flask": "flask"}


@dataclass(frozen=True)
class EntryPoint:
    kind: str
    file: str
    variable: str | None


def _python_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for current, dirs, files in os.walk(root):
        depth = len(Path(current).relative_to(root).parts)
        allowed = depth < MAX_DEPTH
        dirs[:] = sorted(
            d for d in dirs if allowed and d not in SKIP_DIRS and not d.startswith(".")
        )
        for name in sorted(files):
            path = Path(current) / name
            if name.endswith(".py") and not path.is_symlink():
                found.append(path)
                if len(found) >= MAX_FILES:
                    return found
    return found


def _parse(path: Path) -> ast.Module | None:
    """Parse a file as text into a syntax tree. Nothing is executed or imported."""
    try:
        with path.open("rb") as handle:
            data = handle.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            return None
        return ast.parse(data.decode("utf-8", errors="replace"))
    except (OSError, SyntaxError, ValueError, RecursionError, MemoryError):
        return None


def _call_name(node: ast.expr) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _app_variables(tree: ast.Module) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for node in tree.body:
        if not isinstance(node, ast.Assign | ast.AnnAssign):
            continue
        if not isinstance(node.value, ast.Call):
            continue
        kind = APP_CLASSES.get(_call_name(node.value.func) or "")
        if kind is None:
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            if isinstance(target, ast.Name):
                found.append((kind, target.id))
    return found


def _has_main_guard(tree: ast.Module) -> bool:
    for node in tree.body:
        if isinstance(node, ast.If) and isinstance(node.test, ast.Compare):
            left = node.test.left
            if isinstance(left, ast.Name) and left.id == "__name__":
                return True
    return False


def detect_entrypoints(root: Path) -> list[EntryPoint]:
    """Find entry point candidates (app objects first, then scripts).

    Static analysis only: files are parsed as text, never executed.
    """
    apps: list[EntryPoint] = []
    scripts: list[EntryPoint] = []
    for path in _python_files(root):
        tree = _parse(path)
        if tree is None:
            continue
        relative = path.relative_to(root).as_posix()
        for kind, variable in _app_variables(tree):
            apps.append(EntryPoint(kind, relative, variable))
        if _has_main_guard(tree):
            scripts.append(EntryPoint("script", relative, None))
    return (apps + scripts)[:MAX_ENTRYPOINTS]
