from __future__ import annotations

import sys
import typer
from pathlib import Path
from typing import Annotated

from kimi_cli.config import (
    Config,
    LLMProvider,
    LLMModel,
    load_config,
    save_config,
    get_config_file,
)
from kimi_cli.llm import ProviderType
from pydantic import SecretStr


config_cli = typer.Typer(
    name="config",
    help="Manage Kimi CLI configuration.",
)


def _validate_provider_type(value: str) -> ProviderType:
    """Validate provider type."""
    valid_types = ["kimi", "openai_legacy", "openai_responses", "anthropic", "_chaos"]
    if value not in valid_types:
        raise typer.BadParameter(f"Provider type must be one of: {', '.join(valid_types)}")
    return value  # type: ignore


@config_cli.command("provider")
def manage_provider(
    action: Annotated[
        str,
        typer.Argument(
            help="Action to perform: add, remove, list",
        ),
    ],
    name: Annotated[
        str | None,
        typer.Option(
            "--name",
            "-n",
            help="Provider name (required for add, remove)",
        ),
    ] = None,
    type: Annotated[
        str | None,
        typer.Option(
            "--type",
            "-t",
            help=f"Provider type: kimi, openai_legacy, openai_responses, anthropic, _chaos",
        ),
    ] = None,
    base_url: Annotated[
        str | None,
        typer.Option(
            "--base-url",
            "-u",
            help="API base URL",
        ),
    ] = None,
    api_key: Annotated[
        str | None,
        typer.Option(
            "--api-key",
            "-k",
            help="API key",
        ),
    ] = None,
    header: Annotated[
        list[str] | None,
        typer.Option(
            "--header",
            "-h",
            help="Custom header in format 'Key: Value'. Can be used multiple times.",
        ),
    ] = None,
):
    """Manage LLM providers."""
    config_file = get_config_file()
    config = load_config(config_file)

    if action == "list":
        if not config.providers:
            typer.echo("No providers configured.")
            return
        
        typer.echo("Configured providers:\n")
        for provider_name, provider in config.providers.items():
            typer.echo(f"  {provider_name}:")
            typer.echo(f"    Type: {provider.type}")
            typer.echo(f"    Base URL: {provider.base_url}")
            typer.echo(f"    API Key: {'******' if provider.api_key else 'Not set'}")
            if provider.custom_headers:
                typer.echo(f"    Custom Headers:")
                for key, value in provider.custom_headers.items():
                    typer.echo(f"      {key}: {value}")
            typer.echo()
        return

    if action == "add":
        if not name:
            raise typer.BadParameter("--name is required for add action")
        if not type:
            raise typer.BadParameter("--type is required for add action")
        if not base_url:
            raise typer.BadParameter("--base-url is required for add action")
        if not api_key:
            raise typer.BadParameter("--api-key is required for add action")
        
        provider_type = _validate_provider_type(type)
        
        # Parse custom headers
        custom_headers = {}
        if header:
            for h in header:
                if ":" not in h:
                    raise typer.BadParameter(f"Header must be in format 'Key: Value', got '{h}'")
                key, value = h.split(":", 1)
                custom_headers[key.strip()] = value.strip()
        
        provider = LLMProvider(
            type=provider_type,
            base_url=base_url,
            api_key=SecretStr(api_key),
            custom_headers=custom_headers or None,
        )
        
        config.providers[name] = provider
        save_config(config, config_file)
        typer.echo(f"Provider '{name}' added successfully.")
        return

    if action == "remove":
        if not name:
            raise typer.BadParameter("--name is required for remove action")
        
        if name not in config.providers:
            raise typer.BadParameter(f"Provider '{name}' not found")
        
        # Check if provider is used by any models
        used_by = [model_name for model_name, model in config.models.items() if model.provider == name]
        if used_by:
            raise typer.BadParameter(
                f"Provider '{name}' is used by models: {', '.join(used_by)}. "
                "Remove or update these models first."
            )
        
        del config.providers[name]
        save_config(config, config_file)
        typer.echo(f"Provider '{name}' removed successfully.")
        return

    raise typer.BadParameter(f"Unknown action '{action}'. Available actions: add, remove, list")


@config_cli.command("model")
def manage_model(
    action: Annotated[
        str,
        typer.Argument(
            help="Action to perform: add, remove, list, set-default",
        ),
    ],
    name: Annotated[
        str | None,
        typer.Option(
            "--name",
            "-n",
            help="Model name (required for add, remove, set-default)",
        ),
    ] = None,
    provider: Annotated[
        str | None,
        typer.Option(
            "--provider",
            "-p",
            help="Provider name (required for add)",
        ),
    ] = None,
    model_id: Annotated[
        str | None,
        typer.Option(
            "--model-id",
            "-i",
            help="Model ID (required for add)",
        ),
    ] = None,
    max_context: Annotated[
        int | None,
        typer.Option(
            "--max-context",
            "-c",
            help="Maximum context size in tokens (default: 100000)",
        ),
    ] = 100000,
    capabilities: Annotated[
        list[str] | None,
        typer.Option(
            "--capability",
            help="Model capabilities: image_in, thinking. Can be used multiple times.",
        ),
    ] = None,
):
    """Manage LLM models."""
    config_file = get_config_file()
    config = load_config(config_file)

    if action == "list":
        if not config.models:
            typer.echo("No models configured.")
            return
        
        typer.echo("Configured models:\n")
        for model_name, model in config.models.items():
            is_default = " (default)" if config.default_model == model_name else ""
            typer.echo(f"  {model_name}{is_default}:")
            typer.echo(f"    Provider: {model.provider}")
            typer.echo(f"    Model ID: {model.model}")
            typer.echo(f"    Max Context: {model.max_context_size:,} tokens")
            if model.capabilities:
                typer.echo(f"    Capabilities: {', '.join(model.capabilities)}")
            typer.echo()
        return

    if action == "add":
        if not name:
            raise typer.BadParameter("--name is required for add action")
        if not provider:
            raise typer.BadParameter("--provider is required for add action")
        if not model_id:
            raise typer.BadParameter("--model-id is required for add action")
        
        if provider not in config.providers:
            raise typer.BadParameter(f"Provider '{provider}' not found. Add it first with 'kimi config provider add'")
        
        # Validate capabilities
        valid_capabilities = ["image_in", "thinking"]
        if capabilities:
            for cap in capabilities:
                if cap not in valid_capabilities:
                    raise typer.BadParameter(
                        f"Capability '{cap}' is not valid. Must be one of: {', '.join(valid_capabilities)}"
                    )
        
        model = LLMModel(
            provider=provider,
            model=model_id,
            max_context_size=max_context,
            capabilities=set(capabilities) if capabilities else None,
        )
        
        config.models[name] = model
        save_config(config, config_file)
        typer.echo(f"Model '{name}' added successfully.")
        return

    if action == "remove":
        if not name:
            raise typer.BadParameter("--name is required for remove action")
        
        if name not in config.models:
            raise typer.BadParameter(f"Model '{name}' not found")
        
        if config.default_model == name:
            raise typer.BadParameter(
                f"Model '{name}' is the default model. Set a different default first."
            )
        
        del config.models[name]
        save_config(config, config_file)
        typer.echo(f"Model '{name}' removed successfully.")
        return

    if action == "set-default":
        if not name:
            raise typer.BadParameter("--name is required for set-default action")
        
        if name not in config.models:
            raise typer.BadParameter(f"Model '{name}' not found")
        
        config.default_model = name
        save_config(config, config_file)
        typer.echo(f"Default model set to '{name}'.")
        return

    raise typer.BadParameter(
        f"Unknown action '{action}'. Available actions: add, remove, list, set-default"
    )


@config_cli.command("setup")
def interactive_setup():
    """Interactive setup wizard for providers and models."""
    typer.echo("Kimi CLI Configuration Setup Wizard\n")
    typer.echo("This wizard will help you configure API providers and models.\n")
    
    config_file = get_config_file()
    config = load_config(config_file)
    
    # Check if we have existing configuration
    if config.providers or config.models:
        typer.echo("Current configuration:")
        typer.echo(f"  * {len(config.providers)} provider(s)")
        typer.echo(f"  * {len(config.models)} model(s)")
        if config.default_model:
            typer.echo(f"  * Default model: {config.default_model}")
        typer.echo()
        
        action = typer.prompt(
            "What do you want to do? (add/reconfigure/cancel)",
            type=str,
            default="cancel"
        )
        
        if action not in ["add", "reconfigure", "cancel"]:
            typer.echo(f"Invalid choice: {action}")
            typer.echo("Setup cancelled.")
            return
        
        if action == "cancel":
            typer.echo("Setup cancelled.")
            return
        elif action == "reconfigure":
            if typer.confirm("Are you sure you want to clear existing configuration?", default=False):
                config = get_default_config()
                typer.echo("Configuration cleared. Starting fresh...\n")
            else:
                typer.echo("Setup cancelled.")
                return
        else:  # "add"
            typer.echo("Adding new configuration to existing setup...\n")
    
    # Provider setup - always show this option
    add_provider = True
    if config.providers:
        add_provider = typer.confirm("Do you want to add a new provider?", default=True)
    
    if add_provider:
        typer.echo("\nStep 1: Add an API Provider")
        typer.echo("-" * 40)
        
        provider_name = typer.prompt("Provider name (e.g., 'my-openai')")
        
        typer.echo("\nProvider types:")
        typer.echo("  - kimi: Moonshot AI (Kimi)")
        typer.echo("  - openai_legacy: OpenAI (Legacy Chat API)")
        typer.echo("  - openai_responses: OpenAI (Responses API)")
        typer.echo("  - anthropic: Anthropic (Claude)")
        typer.echo("  - _chaos: Chaos (for testing)")
        
        # Provider type selection with manual validation
        valid_provider_types = ["kimi", "openai_legacy", "openai_responses", "anthropic", "_chaos"]
        while True:
            provider_type = typer.prompt("Provider type")
            if provider_type in valid_provider_types:
                break
            typer.echo(f"Invalid provider type. Must be one of: {', '.join(valid_provider_types)}")
            typer.echo("Please try again.")
        
        # Default URLs for common providers
        default_urls = {
            "kimi": "https://api.moonshot.cn/v1",
            "openai_legacy": "https://api.openai.com/v1",
            "openai_responses": "https://api.openai.com/v1",
            "anthropic": "https://api.anthropic.com",
            "_chaos": "http://localhost:8000",
        }
        
        base_url = typer.prompt("API Base URL", default=default_urls.get(provider_type, ""))
        api_key = typer.prompt("API Key", hide_input=True)
        
        custom_headers = {}
        if typer.confirm("Add custom headers?", default=False):
            while True:
                header_key = typer.prompt("Header name (or press Enter to finish)", default="")
                if not header_key:
                    break
                header_value = typer.prompt("Header value")
                custom_headers[header_key] = header_value
        
        provider = LLMProvider(
            type=provider_type,
            base_url=base_url,
            api_key=SecretStr(api_key),
            custom_headers=custom_headers or None,
        )
        
        config.providers[provider_name] = provider
        typer.echo(f"\nProvider '{provider_name}' added successfully.\n")
    
    # Model setup - always show this option
    add_model = True
    if config.models:
        add_model = typer.confirm("Do you want to add a new model?", default=True)
    
    if add_model:
        typer.echo("\nStep 2: Add a Model")
        typer.echo("-" * 40)
        
        model_name = typer.prompt("Model name (e.g., 'kimi-coder')")
        
        # List available providers
        if not config.providers:
            typer.echo("[red]Error: No providers available. Add a provider first.[/red]")
            return
            
        typer.echo("\nAvailable providers:")
        for i, (name, provider) in enumerate(config.providers.items(), 1):
            typer.echo(f"  {i}. {name} ({provider.type})")
        
        provider_names = list(config.providers.keys())
        # Provider selection with manual validation
        while True:
            provider_choice = typer.prompt("Select provider", type=str)
            try:
                choice_num = int(provider_choice)
                if 1 <= choice_num <= len(provider_names):
                    provider_name = provider_names[choice_num - 1]
                    break
                else:
                    typer.echo(f"Invalid choice. Please enter a number between 1 and {len(provider_names)}")
            except ValueError:
                typer.echo("Invalid input. Please enter a number.")
        
        # Default model IDs
        provider_type = config.providers[provider_name].type
        default_models = {
            "kimi": "moonshot-v1-8k",
            "openai_legacy": "gpt-4o",
            "openai_responses": "gpt-4o",
            "anthropic": "claude-3-5-sonnet-latest",
            "_chaos": "chaos-model",
        }
        
        model_id = typer.prompt("Model ID", default=default_models.get(provider_type, ""))
        max_context = typer.prompt("Max context size (tokens)", default=100000, type=int)
        
        capabilities = []
        if typer.confirm("Support image input?", default=False):
            capabilities.append("image_in")
        if typer.confirm("Support thinking/reasoning?", default=False):
            capabilities.append("thinking")
        
        model = LLMModel(
            provider=provider_name,
            model=model_id,
            max_context_size=max_context,
            capabilities=set(capabilities) if capabilities else None,
        )
        
        config.models[model_name] = model
        typer.echo(f"\nModel '{model_name}' added successfully.\n")
    
    # Set default model
    if config.models:
        if not config.default_model:
            typer.echo("\nStep 3: Set Default Model")
            typer.echo("-" * 40)
            
            typer.echo("\nAvailable models:")
            model_names = list(config.models.keys())
            for i, name in enumerate(model_names, 1):
                typer.echo(f"  {i}. {name}")
            
            # Default model selection with manual validation
            while True:
                default_choice = typer.prompt("Select default model", type=str)
                try:
                    choice_num = int(default_choice)
                    if 1 <= choice_num <= len(model_names):
                        config.default_model = model_names[choice_num - 1]
                        break
                    else:
                        typer.echo(f"Invalid choice. Please enter a number between 1 and {len(model_names)}")
                except ValueError:
                    typer.echo("Invalid input. Please enter a number.")
            typer.echo(f"\nDefault model set to '{config.default_model}'.")
        else:
            # Ask if user wants to change default
            current_default = config.default_model
            typer.echo(f"\nCurrent default model: {current_default}")
            if typer.confirm("Do you want to change the default model?", default=False):
                typer.echo("\nAvailable models:")
                model_names = list(config.models.keys())
                for i, name in enumerate(model_names, 1):
                    is_current = " (current)" if name == current_default else ""
                    typer.echo(f"  {i}. {name}{is_current}")
                
                # Change default model selection with manual validation
                while True:
                    default_choice = typer.prompt("Select new default model", type=str)
                    try:
                        choice_num = int(default_choice)
                        if 1 <= choice_num <= len(model_names):
                            config.default_model = model_names[choice_num - 1]
                            break
                        else:
                            typer.echo(f"Invalid choice. Please enter a number between 1 and {len(model_names)}")
                    except ValueError:
                        typer.echo("Invalid input. Please enter a number.")
                typer.echo(f"\nDefault model changed to '{config.default_model}'.")
    
    # Save configuration
    save_config(config, config_file)
    typer.echo(f"\nConfiguration saved to {config_file}")
    typer.echo("\nYou can now run 'kimi' to start using your configured model!")


@config_cli.command("show")
def show_config():
    """Show current configuration."""
    config_file = get_config_file()
    config = load_config(config_file)
    
    typer.echo(f"Configuration file: {config_file}\n")
    
    typer.echo("Providers:")
    if config.providers:
        for name, provider in config.providers.items():
            typer.echo(f"  {name}: {provider.type} - {provider.base_url}")
    else:
        typer.echo("  (none)")
    
    typer.echo("\nModels:")
    if config.models:
        for name, model in config.models.items():
            is_default = " (default)" if config.default_model == name else ""
            typer.echo(f"  {name}{is_default}: {model.provider} - {model.model}")
    else:
        typer.echo("  (none)")
