from __future__ import annotations

from pathlib import Path

import typer
import subprocess

import sys
from business_pipeline.config import load_config
from business_pipeline.pipeline import main


app = typer.Typer(help="Business Data Automation Pipeline CLI.")


def _verbosity(verbose: int, debug: bool) -> int:
    if debug:
        return 2
    return verbose


@app.callback(invoke_without_command=True)
def callback(
    version: bool = typer.Option(False, "--version", help="Show package version."),
) -> None:
    """CLI entrypoint."""

    if version:
        config = load_config()
        typer.echo(f"business-pipeline {config.version}")
        raise typer.Exit()


@app.command()
def run(
    stage: str = typer.Option(
        "all",
        "--stage",
        "-s",
        help="Stage to run: all, validate, clean, kpi, plot, report.",
    ),
    config: Path = typer.Option(
        Path("config.yaml"), "--config", "-c", help="Path to config.yaml."
    ),
    verbose: int = typer.Option(0, "-v", count=True, help="Increase verbosity."),
    debug: bool = typer.Option(False, "--debug", help="Enable debug logs."),
) -> None:
    """Run the full pipeline or a selected stage."""

    main(stage=stage, config_path=config, verbose=_verbosity(verbose, debug))


@app.command()
def validate(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c"),
    verbose: int = typer.Option(0, "-v", count=True),
) -> None:
    """Run validation only."""

    main(stage="validate", config_path=config, verbose=verbose)


@app.command()
def clean(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c"),
    verbose: int = typer.Option(0, "-v", count=True),
) -> None:
    """Run cleaning only."""

    main(stage="clean", config_path=config, verbose=verbose)


@app.command()
def kpi(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c"),
    verbose: int = typer.Option(0, "-v", count=True),
) -> None:
    """Run KPI computation and exports."""

    main(stage="kpi", config_path=config, verbose=verbose)


@app.command()
def plot(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c"),
    verbose: int = typer.Option(0, "-v", count=True),
) -> None:
    """Generate KPI plots."""

    main(stage="plot", config_path=config, verbose=verbose)


@app.command()
def report(
    config: Path = typer.Option(Path("config.yaml"), "--config", "-c"),
    verbose: int = typer.Option(0, "-v", count=True),
) -> None:
    """Generate the business Markdown report."""

    main(stage="report", config_path=config, verbose=verbose)


@app.command()
def dashboard() -> None:
    """Launch the Streamlit dashboard locally."""

    viewer_path = Path(__file__).resolve().parents[2] / "app" / "viewer.py"

    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(viewer_path)],
        check=True,
    )

if __name__ == "__main__":
    app()
