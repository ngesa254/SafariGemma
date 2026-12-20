"""
SafariGemma CLI — `safari` entry point.

Commands:
  safari --help
  safari languages list
  safari models list
  safari doctor
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich import print as rprint

from safarigemma import __version__
from safarigemma.config import (
    get_configs_dir,
    get_model_dir,
    get_language_pack_dir,
    load_languages_config,
    load_models_config,
)

app = typer.Typer(
    name="safari",
    help="SafariGemma — Offline-first multilingual AI for African languages.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)

languages_app = typer.Typer(help="Commands for managing languages.", no_args_is_help=True)
models_app = typer.Typer(help="Commands for managing models.", no_args_is_help=True)

app.add_typer(languages_app, name="languages")
app.add_typer(models_app, name="models")

console = Console()
err_console = Console(stderr=True)


def version_callback(value: bool) -> None:
    if value:
        rprint(f"SafariGemma [bold]{__version__}[/bold]")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(  # noqa: UP007
        None,
        "--version",
        "-V",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    """
    [bold]SafariGemma[/bold] — Safari Njema

    Intelligence without language or connectivity barriers.

    Status: [yellow]Early research. No models released.[/yellow]
    """


@languages_app.command("list")
def languages_list(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show all language fields."),
) -> None:
    """List all languages in the SafariGemma language registry."""
    try:
        config = load_languages_config()
    except FileNotFoundError as e:
        err_console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from e

    languages = config.get("languages", [])
    if not languages:
        rprint("[yellow]No languages found in registry.[/yellow]")
        return

    table = Table(title="SafariGemma Language Registry", show_lines=True)
    table.add_column("Code (ISO 639-3)", style="cyan", no_wrap=True)
    table.add_column("Name", style="bold")
    table.add_column("Native Name")
    table.add_column("Script")
    table.add_column("Translation", style="yellow")
    table.add_column("ASR", style="yellow")
    table.add_column("TTS", style="yellow")

    for lang in languages:
        table.add_row(
            lang.get("iso_639_3", ""),
            lang.get("name", ""),
            lang.get("native_name", ""),
            lang.get("script", ""),
            lang.get("translation_status", "unknown"),
            lang.get("asr_status", "unknown"),
            lang.get("tts_status", "unknown"),
        )

    console.print(table)
    console.print(
        f"\n[dim]Total: {len(languages)} languages. "
        "All African language capabilities are [yellow]planned[/yellow] — not yet functional.[/dim]"
    )


@models_app.command("list")
def models_list(
    status: Optional[str] = typer.Option(None, "--status", help="Filter by status (e.g. identified, downloaded)."),  # noqa: UP007
) -> None:
    """List all models in the SafariGemma model registry."""
    try:
        config = load_models_config()
    except FileNotFoundError as e:
        err_console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from e

    models = config.get("models", [])
    if not models:
        rprint("[yellow]No models found in registry.[/yellow]")
        return

    if status:
        models = [m for m in models if m.get("status") == status]

    table = Table(title="SafariGemma Model Registry", show_lines=True)
    table.add_column("Model ID", style="cyan", no_wrap=True)
    table.add_column("Parameters", justify="right")
    table.add_column("Modalities")
    table.add_column("License")
    table.add_column("Status", style="yellow")

    for model in models:
        table.add_row(
            model.get("model_id", ""),
            model.get("parameters", ""),
            ", ".join(model.get("modalities", [])),
            model.get("license", ""),
            model.get("status", "unknown"),
        )

    console.print(table)
    console.print(
        f"\n[dim]Total: {len(models)} models. "
        "Status [yellow]'identified'[/yellow] = candidate only, not downloaded.[/dim]"
    )


@app.command()
def doctor() -> None:
    """
    Check the SafariGemma environment and report on what is installed and working.

    This command checks:
    - Python version
    - Package installation
    - Config directory presence
    - Model directory
    - Language pack directory
    - Optional dependency availability
    """
    console.print("\n[bold]SafariGemma Environment Check[/bold]")
    console.print(f"Version: [cyan]{__version__}[/cyan]\n")

    all_ok = True

    def check(label: str, ok: bool, detail: str = "") -> None:
        nonlocal all_ok
        status = "[green]OK[/green]" if ok else "[red]FAIL[/red]"
        line = f"  {status}  {label}"
        if detail:
            line += f" — {detail}"
        console.print(line)
        if not ok:
            all_ok = False

    # Python version
    major, minor = sys.version_info[:2]
    py_ok = (major, minor) >= (3, 11)
    check("Python version", py_ok, f"{major}.{minor} {'(>=3.11 required)' if not py_ok else ''}")

    # Configs directory
    configs_dir = get_configs_dir()
    configs_ok = configs_dir.exists()
    check("Configs directory", configs_ok, str(configs_dir))

    # languages.yaml
    lang_config_ok = (configs_dir / "languages.yaml").exists()
    check("languages.yaml", lang_config_ok)

    # models.yaml
    models_config_ok = (configs_dir / "models.yaml").exists()
    check("models.yaml", models_config_ok)

    # Model directory (not required to exist)
    model_dir = get_model_dir()
    models_dir_exists = model_dir.exists()
    check(
        "Model directory",
        True,  # not a hard failure
        f"{model_dir} ({'exists' if models_dir_exists else 'not yet created — create when downloading models'})",
    )

    # Language pack directory
    lp_dir = get_language_pack_dir()
    lp_exists = lp_dir.exists()
    check(
        "Language pack directory",
        True,
        f"{lp_dir} ({'exists' if lp_exists else 'not yet created'})",
    )

    # Optional deps
    for dep, extra in [
        ("torch", "training"),
        ("transformers", "training"),
        ("soundfile", "speech"),
        ("sacrebleu", "evaluation"),
    ]:
        try:
            __import__(dep)
            check(f"Optional: {dep}", True, f"({extra} extra)")
        except ImportError:
            console.print(
                f"  [dim]SKIP  Optional: {dep} — install with: uv sync --extra {extra}[/dim]"
            )

    console.print()
    if all_ok:
        console.print("[green]Environment looks good.[/green]")
    else:
        console.print("[yellow]Some checks failed. See above.[/yellow]")
        raise typer.Exit(1)
