from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from rich.console import Console
from rich.prompt import Confirm

from kimi_cli.config import load_config, save_config

if TYPE_CHECKING:
    from pathlib import Path

console = Console()

def check_existing_config():
    """Check if config exists and ask user if they want to reconfigure."""
    config = load_config()
    
    has_providers = bool(config.providers)
    has_models = bool(config.models)
    has_default = bool(config.default_model)
    
    if has_providers and has_models and has_default:
        console.print("\n[bold yellow]Existing Configuration Found[/bold yellow]")
        console.print(f"  • {len(config.providers)} provider(s) configured")
        console.print(f"  • {len(config.models)} model(s) configured")
        console.print(f"  • Default model: {config.default_model}")
        
        if Confirm.ask("\nDo you want to reconfigure? This will not modify existing providers/models."):
            return True
        else:
            console.print("Setup cancelled.")
            sys.exit(0)
    return True

def interactive_setup_with_warnings():
    """Run interactive setup with proper checks."""
    from kimi_cli.cli_config import interactive_setup
    
    check_existing_config()
    interactive_setup()
