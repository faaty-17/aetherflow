import typer

from aetherflow import __version__

app = typer.Typer(help="AetherFlow: analyze Python AI repos and generate DevOps configs.")


def version_callback(value: bool) -> None:
    if value:
        typer.echo(f"aetherflow {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=version_callback,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    """AetherFlow command line interface."""


@app.command()
def analyze(path: str = typer.Argument(".", help="Path to the repository.")) -> None:
    """Analyze a repository (coming soon)."""
    typer.echo(f"analyze: not implemented yet (path={path})")
