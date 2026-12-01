import json
from pathlib import Path
from typing import Annotated

import typer

from aetherflow import __version__
from aetherflow.dockerfile import CannotGenerateError, generate_dockerfile
from aetherflow.dockerignore import generate_dockerignore
from aetherflow.generate import plan_files
from aetherflow.profile import build_profile
from aetherflow.report import render_report, write_text_safely
from aetherflow.workflow import generate_workflow

app = typer.Typer(help="AetherFlow: analyze Python AI repos and generate DevOps configs.")
generate_app = typer.Typer(help="Generate configuration files from a repository analysis.")
app.add_typer(generate_app, name="generate")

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
    as_json: Annotated[
        bool, typer.Option("--json", help="Output the project profile as JSON.")
    ] = False,
    report: Annotated[
        Path | None, typer.Option("--report", help="Write a Markdown report to this file.")
    ] = None,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite the report file if it exists.")
    ] = False,
) -> None:
    """Analyze a repository."""
    root = path.resolve()
    if not root.is_dir():
        typer.echo(f"error: {path} is not a directory", err=True)
        raise typer.Exit(code=1)

    profile = build_profile(root)

    if report is not None:
        try:
            write_text_safely(report, render_report(profile), force=force)
        except OSError as error:
            typer.echo(f"error: could not write report: {error}", err=True)
            raise typer.Exit(code=1) from error
        typer.echo(f"Report written to {report}", err=True)

    if as_json:
        typer.echo(json.dumps(profile.to_dict(), indent=2))
        return

    typer.echo(f"Repository: {root}")
    if profile.dependency_files:
        typer.echo("Dependency files found:")
        for name in profile.dependency_files:
            typer.echo(f"  - {name}")
    else:
        typer.echo("No dependency files found.")

    python = profile.python
    if python.version:
        typer.echo(f"Python version: {python.version} (from {python.source})")
    elif python.requires:
        typer.echo(f"Python version: not pinned (requires-python {python.requires})")
    else:
        typer.echo("Python version: not determined")

    if profile.frameworks:
        typer.echo("Frameworks detected:")
        for framework in profile.frameworks:
            typer.echo(f"  - {framework.name} ({framework.kind})")
    else:
        typer.echo("No known frameworks detected.")

    if profile.entrypoints:
        typer.echo("Entry point candidates:")
        for entry in profile.entrypoints:
            target = f"{entry.file}:{entry.variable}" if entry.variable else entry.file
            typer.echo(f"  - {target} ({entry.kind})")
    else:
        typer.echo("No entry point detected.")

    existing = profile.existing
    found = [
        *existing.dockerfiles,
        *existing.compose_files,
        *([".dockerignore"] if existing.dockerignore else []),
        *existing.ci_workflows,
    ]
    if found:
        typer.echo("Existing Docker/CI files:")
        for name in found:
            typer.echo(f"  - {name}")
    else:
        typer.echo("No existing Docker/CI files.")

    typer.echo(f"Project type: {profile.project_type}")


@generate_app.command("dockerfile")
def generate_dockerfile_command(
    path: Annotated[Path, typer.Argument(help="Path to the repository.")] = DEFAULT_PATH,
    output: Annotated[
        Path | None,
        typer.Option("--output", help="Write the Dockerfile to this file instead of printing."),
    ] = None,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite the output file if it exists.")
    ] = False,
) -> None:
    """Generate a Dockerfile for a FastAPI project (printed, or written with --output)."""
    root = path.resolve()
    if not root.is_dir():
        typer.echo(f"error: {path} is not a directory", err=True)
        raise typer.Exit(code=1)

    try:
        text = generate_dockerfile(build_profile(root))
    except CannotGenerateError as error:
        typer.echo(f"error: cannot generate a Dockerfile: {error}", err=True)
        raise typer.Exit(code=1) from error

    if output is None:
        typer.echo(text, nl=False)
        return

    try:
        write_text_safely(output, text, force=force)
    except OSError as error:
        typer.echo(f"error: could not write Dockerfile: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Dockerfile written to {output}", err=True)


@generate_app.command("dockerignore")
def generate_dockerignore_command(
    output: Annotated[
        Path | None,
        typer.Option("--output", help="Write the .dockerignore to this file instead of printing."),
    ] = None,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite the output file if it exists.")
    ] = False,
) -> None:
    """Generate a .dockerignore for a Python project (printed, or written with --output)."""
    text = generate_dockerignore()
    if output is None:
        typer.echo(text, nl=False)
        return

    try:
        write_text_safely(output, text, force=force)
    except OSError as error:
        typer.echo(f"error: could not write .dockerignore: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f".dockerignore written to {output}", err=True)


@generate_app.command("all")
def generate_all_command(
    path: Annotated[Path, typer.Argument(help="Path to the repository.")] = DEFAULT_PATH,
    yes: Annotated[
        bool, typer.Option("--yes", help="Do not ask for confirmation.")
    ] = False,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite files that already exist.")
    ] = False,
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Show what would be written, write nothing.")
    ] = False,
) -> None:
    """Write a Dockerfile and a .dockerignore into the repository (with confirmation)."""
    root = path.resolve()
    if not root.is_dir():
        typer.echo(f"error: {path} is not a directory", err=True)
        raise typer.Exit(code=1)

    try:
        planned = plan_files(root, build_profile(root))
    except CannotGenerateError as error:
        typer.echo(f"error: cannot generate files: {error}", err=True)
        raise typer.Exit(code=1) from error

    to_write = [item for item in planned if force or not item.exists]
    for item in planned:
        if item.exists and not force:
            typer.echo(f"skip: {item.name} {item.reason} (use --force to overwrite)")
    if not to_write:
        typer.echo("Nothing to write.")
        return

    for item in to_write:
        action = "overwrite" if (root / item.name).exists() else "create"
        typer.echo(f"{action}: {item.name}")
    if dry_run:
        typer.echo("Dry run: no file was written.")
        return
    if not yes and not typer.confirm("Write these files?"):
        typer.echo("Aborted. No file was written.")
        raise typer.Exit(code=1)

    for item in to_write:
        try:
            target = root / item.name
            target.parent.mkdir(parents=True, exist_ok=True)
            write_text_safely(target, item.content, force=force)
        except OSError as error:
            typer.echo(f"error: could not write {item.name}: {error}", err=True)
            raise typer.Exit(code=1) from error
        typer.echo(f"written: {item.name}")


@generate_app.command("workflow")
def generate_workflow_command(
    path: Annotated[Path, typer.Argument(help="Path to the repository.")] = DEFAULT_PATH,
    output: Annotated[
        Path | None,
        typer.Option("--output", help="Write the workflow to this file instead of printing."),
    ] = None,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite the output file if it exists.")
    ] = False,
) -> None:
    """Generate a GitHub Actions CI workflow (printed, or written with --output)."""
    root = path.resolve()
    if not root.is_dir():
        typer.echo(f"error: {path} is not a directory", err=True)
        raise typer.Exit(code=1)

    profile = build_profile(root)
    with_docker = "Dockerfile" in profile.existing.dockerfiles
    try:
        text = generate_workflow(profile, with_docker=with_docker)
    except CannotGenerateError as error:
        typer.echo(f"error: cannot generate a workflow: {error}", err=True)
        raise typer.Exit(code=1) from error

    if output is None:
        typer.echo(text, nl=False)
        return

    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        write_text_safely(output, text, force=force)
    except OSError as error:
        typer.echo(f"error: could not write workflow: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Workflow written to {output}", err=True)
