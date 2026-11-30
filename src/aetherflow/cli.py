from pathlib import Path
from typing import Annotated

import typer

from aetherflow import __version__
from aetherflow.frameworks import detect_frameworks
from aetherflow.project_type import detect_project_type
from aetherflow.pyproject import read_pyproject_names
from aetherflow.requirements import read_requirement_names
from aetherflow.scanner import find_dependency_files

app = typer.Typer(help="AetherFlow: analyze Python AI repos and generate DevOps configs.")

DEFAULT_PATH = Path(".")


def version_callback(value: bool) -> None:
    if value:
        typer.echo(f"aetherflow {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            callback=version_callback,
            is_eager=True,
            help="Show the version and exit.",
        ),
    ] = False,
) -> None:
    """AetherFlow command line interface."""


@app.command()
def analyze(
    path: Annotated[Path, typer.Argument(help="Path to the repository.")] = DEFAULT_PATH,
) -> None:
    """Analyze a repository."""
    root = path.resolve()
    if not root.is_dir():
        typer.echo(f"error: {path} is not a directory", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Repository: {root}")

    files = find_dependency_files(root)
    if files:
        typer.echo("Dependency files found:")
        for name in files:
            typer.echo(f"  - {name}")
    else:
        typer.echo("No dependency files found.")

    names: list[str] = []
    if "requirements.txt" in files:
        names.extend(read_requirement_names(root / "requirements.txt"))
    if "pyproject.toml" in files:
        names.extend(read_pyproject_names(root / "pyproject.toml"))
    frameworks = detect_frameworks(names)
    if frameworks:
        typer.echo("Frameworks detected:")
        for framework in frameworks:
            typer.echo(f"  - {framework.name} ({framework.kind})")
    else:
        typer.echo("No known frameworks detected.")

    typer.echo(f"Project type: {detect_project_type(frameworks)}")
