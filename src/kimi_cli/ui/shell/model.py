from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rich.table import Table

from kimi_cli.cli import Reload
from kimi_cli.config import load_config, save_config
from kimi_cli.ui.shell.console import console
from kimi_cli.ui.shell.metacmd import meta_command

if TYPE_CHECKING:
    from kimi_cli.ui.shell import ShellApp


@meta_command
async def model(app: ShellApp, args: list[str]):
    """Manage or switch model (usage: /model [list|switch <name>])"""
    import sys
    from kimi_cli.ui.shell.visualize import auto_escape

    config = load_config()

    if not args or args[0] == "list":
        # List available models
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Provider", style="green")
        table.add_column("Model ID", style="blue")
        table.add_column("Context", style="yellow")
        table.add_column("Default", style="red")

        if not config.models:
            console.print("No models configured. Use '/setup' or 'kimi config setup' first.")
            return

        for name, model in config.models.items():
            is_default = "Yes" if config.default_model == name else ""
            table.add_row(
                name,
                model.provider,
                model.model,
                f"{model.max_context_size:,}",
                is_default,
            )

        console.print(table)

        if not config.default_model and config.models:
            console.print("\n[red]Warning: No default model is configured.[/]")
            console.print("Please use '/model switch <name>' or 'kimi config model set-default <name>' to set one.")
        return

    if args[0] == "switch":
        if len(args) < 2:
            console.print("[red]Error: Model name is required[/]")
            console.print("Usage: /model switch <model_name>")
            return

        model_name = args[1]
        if model_name not in config.models:
            console.print(f"[red]Error: Model '{model_name}' not found[/]")
            console.print("Use '/model list' to see available models.")
            return

        if model_name == config.default_model:
            console.print(f"[yellow]Model '{model_name}' is already the default model[/]")
            return

        # Switch model
        old_model = config.default_model
        config.default_model = model_name
        save_config(config)

        console.print(f"[green]✓[/] Switched model from '{old_model or 'None'}' to '{model_name}'")
        console.print("[green]✓[/] Configuration saved. Reloading...")

        await app._soul.before_reload()
        raise Reload()

    if args[0] == "current":
        if config.default_model:
            console.print(f"[green]✓[/] Current default model: {config.default_model}")
            model = config.models[config.default_model]
            console.print(f"  Provider: {model.provider}")
            console.print(f"  Model ID: {model.model}")
            console.print(f"  Max Context: {model.max_context_size:,} tokens")
            if model.capabilities:
                console.print(f"  Capabilities: {', '.join(sorted(model.capabilities))}")
        else:
            console.print("[yellow]No default model configured[/]")
            console.print("Use '/setup' or 'kimi config setup' to set up models.")
        return

    console.print(f"[red]Unknown command: {args[0]}[/]")
    console.print("Available commands: list, switch, current")
    console.print("Usage:")
    console.print("  /model list             - Show available models")
    console.print("  /model current          - Show current model")
    console.print("  /model switch <name>    - Switch to a different model")
    return
