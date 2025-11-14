from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, NamedTuple

import aiohttp
from prompt_toolkit import PromptSession
from prompt_toolkit.shortcuts.choice_input import ChoiceInput
from pydantic import SecretStr

from kimi_cli.config import (
    LLMModel,
    LLMProvider,
    MoonshotSearchConfig,
    load_config,
    save_config,
)
from kimi_cli.ui.shell.console import console
from kimi_cli.ui.shell.metacmd import meta_command
from kimi_cli.utils.aiohttp import new_client_session

if TYPE_CHECKING:
    from kimi_cli.ui.shell import ShellApp


class _Platform(NamedTuple):
    id: str
    name: str
    base_url: str
    search_url: str | None = None
    allowed_prefixes: list[str] | None = None
    provider_type: ProviderType = "kimi"


_BUILTIN_PLATFORMS = [
    _Platform(
        id="kimi-for-coding",
        name="Kimi For Coding",
        base_url="https://api.kimi.com/coding/v1",
        search_url="https://api.kimi.com/coding/v1/search",
    ),
    _Platform(
        id="moonshot-cn",
        name="Moonshot AI 开放平台 (moonshot.cn)",
        base_url="https://api.moonshot.cn/v1",
        allowed_prefixes=["kimi-k2-"],
    ),
    _Platform(
        id="moonshot-ai",
        name="Moonshot AI Open Platform (moonshot.ai)",
        base_url="https://api.moonshot.ai/v1",
        allowed_prefixes=["kimi-k2-"],
    ),
]


@meta_command
async def setup(app: ShellApp, args: list[str]):
    """Setup Kimi CLI"""
    result = await _setup()
    if not result:
        # error message already printed
        return

    config = load_config()

    # For built-in platforms, add/update provider configuration
    if result.platform.id not in config.providers:
        config.providers[result.platform.id] = LLMProvider(
            type=result.platform.provider_type,
            base_url=result.platform.base_url,
            api_key=result.api_key,
        )

    # Add model configuration
    config.models[result.model_id] = LLMModel(
        provider=result.platform.id,
        model=result.model_id,
        max_context_size=result.max_context_size,
    )
    config.default_model = result.model_id

    # Set up search service for Kimi providers
    if result.platform.search_url:
        config.services.moonshot_search = MoonshotSearchConfig(
            base_url=result.platform.search_url,
            api_key=result.api_key,
        )

    save_config(config)
    console.print("[green]✓[/green] Kimi CLI has been setup! Reloading...")
    await asyncio.sleep(1)
    console.clear()

    from kimi_cli.cli import Reload

    raise Reload


class _SetupResult(NamedTuple):
    platform: _Platform
    api_key: SecretStr
    model_id: str
    max_context_size: int


def _get_user_configured_platforms(config) -> list[_Platform]:
    """Get platforms from user configuration."""
    platforms = []
    for provider_name, provider in config.providers.items():
        # Determine provider type and set appropriate name
        if provider.type == "kimi":
            name = f"{provider_name} (Kimi)"
        elif provider.type == "openai_legacy":
            name = f"{provider_name} (OpenAI Legacy)"
        elif provider.type == "openai_responses":
            name = f"{provider_name} (OpenAI Responses)"
        elif provider.type == "anthropic":
            name = f"{provider_name} (Anthropic)"
        else:
            name = f"{provider_name} ({provider.type})"

        platforms.append(
            _Platform(
                id=provider_name,
                name=name,
                base_url=provider.base_url,
                provider_type=provider.type,
            )
        )
    return platforms


async def _setup() -> _SetupResult | None:
    # Load current configuration to get user-configured providers
    config = load_config()

    # Get both built-in and user-configured platforms
    user_platforms = _get_user_configured_platforms(config)
    all_platforms = _BUILTIN_PLATFORMS + user_platforms

    # If there are user-configured providers, ask if they want to use existing or add new
    if user_platforms:
        use_existing = await _prompt_choice(
            header="Do you want to use an existing configured provider or add a new one?",
            choices=["Use existing provider", "Add new provider"],
        )
        if not use_existing:
            console.print("[red]No choice selected[/red]")
            return None

        if use_existing == "Use existing provider":
            # Only show user-configured platforms
            platforms_to_show = user_platforms
        else:
            # Show all platforms (built-in + user-configured)
            platforms_to_show = all_platforms
    else:
        # No user-configured providers, show built-in ones
        platforms_to_show = _BUILTIN_PLATFORMS

    # select the API platform
    platform_name = await _prompt_choice(
        header="Select the API platform",
        choices=[platform.name for platform in platforms_to_show],
    )
    if not platform_name:
        console.print("[red]No platform selected[/red]")
        return None

    platform = next(platform for platform in platforms_to_show if platform.name == platform_name)

    # For user-configured providers, use existing API key
    if platform.id in config.providers:
        api_key = config.providers[platform.id].api_key.get_secret_value()
        console.print(f"[green]Using existing API key for {platform.name}[/green]")
        console.print(f"[dim]Provider type: {config.providers[platform.id].type}[/dim]")
    else:
        # enter the API key for built-in platforms
        api_key = await _prompt_text("Enter your API key", is_password=True)
        if not api_key:
            return None

    # If using existing provider, show configured models first (hybrid mode)
    if use_existing == "Use existing provider" and platform.id in config.providers:
        # Get all configured models for this provider
        configured_models = [
            (model_id, model)
            for model_id, model in config.models.items()
            if model.provider == platform.id
        ]
        
        if configured_models:
            # Build hybrid choices: configured models + discover option
            choices_list = []
            model_display_map = {}
            
            # Add configured models
            for model_id, model in configured_models:
                display_name = f"✅ {model_id} ({model.max_context_size // 1000}K)"
                choices_list.append(display_name)
                model_display_map[display_name] = model_id
            
            # Add discover new models option
            discover_option = "🔍 Discover new models from API"
            choices_list.append(discover_option)
            model_display_map[discover_option] = "__DISCOVER__"
            
            # Prompt user to select
            selected_display = await _prompt_choice(
                header="Select existing model or discover new ones",
                choices=choices_list,
            )
            
            if not selected_display:
                console.print("[red]No model selected[/red]")
                return None
            
            selected_model_id = model_display_map[selected_display]
            
            # If user selected a configured model, return immediately
            if selected_model_id != "__DISCOVER__":
                model = config.models[selected_model_id]
                console.print(f"[green]✓[/green] Using configured model: {selected_model_id}")
                return _SetupResult(
                    platform=platform,
                    api_key=SecretStr(api_key),
                    model_id=selected_model_id,
                    max_context_size=model.max_context_size,
                )
            
            # Otherwise, fall through to API discovery
            console.print(f"[dim]Discovering models from {platform.name}...[/dim]")

    # list models
    # Remove trailing slash from base_url to avoid double slashes
    base_url = platform.base_url.rstrip('/')
    models_url = f"{base_url}/models"

    # Prepare headers based on provider type
    headers = {"Authorization": f"Bearer {api_key}"}

    # Add custom headers if using user-configured provider
    if platform.id in config.providers:
        provider = config.providers[platform.id]
        if provider.custom_headers:
            headers.update(provider.custom_headers)

    try:
        async with (
            new_client_session() as session,
            session.get(
                models_url,
                headers=headers,
                raise_for_status=True,
            ) as response,
        ):
            resp_json = await response.json()
    except aiohttp.ClientError as e:
        console.print(f"[red]Failed to get models: {e}[/red]")
        return None

    model_dict = {model["id"]: model for model in resp_json["data"]}

    # select the model
    model_ids: list[str] = [model["id"] for model in resp_json["data"]]
    if platform.allowed_prefixes is not None:
        model_ids = [
            model_id
            for model_id in model_ids
            if model_id.startswith(tuple(platform.allowed_prefixes))
        ]

    if not model_ids:
        console.print("[red]No models available for the selected platform[/red]")
        return None

    model_id = await _prompt_choice(
        header="Select the model from API",
        choices=model_ids,
    )
    if not model_id:
        console.print("[red]No model selected[/red]")
        return None

    model = model_dict[model_id]

    # Try to get context length from model info (Kimi API provides this)
    # For OpenAI-compatible APIs, we need to prompt the user
    max_context_size = model.get("context_length")
    if max_context_size is None:
        # For OpenAI-compatible APIs, prompt user for context length
        console.print(f"\n[yellow]Note:[/yellow] Model '{model_id}' does not provide context length information.")
        context_size_str = await _prompt_text(
            "Enter max context size (e.g., 128000 for 128K, 32768 for 32K)",
            is_password=False,
        )
        if not context_size_str:
            console.print("[red]Context size is required[/red]")
            return None
        try:
            max_context_size = int(context_size_str)
        except ValueError:
            console.print(f"[red]Invalid context size: {context_size_str}[/red]")
            return None

    return _SetupResult(
        platform=platform,
        api_key=SecretStr(api_key),
        model_id=model_id,
        max_context_size=max_context_size,
    )


async def _prompt_choice(*, header: str, choices: list[str]) -> str | None:
    if not choices:
        return None

    try:
        return await ChoiceInput(
            message=header,
            options=[(choice, choice) for choice in choices],
            default=choices[0],
        ).prompt_async()
    except (EOFError, KeyboardInterrupt):
        return None


async def _prompt_text(prompt: str, *, is_password: bool = False) -> str | None:
    session = PromptSession()
    try:
        return str(
            await session.prompt_async(
                f" {prompt}: ",
                is_password=is_password,
            )
        ).strip()
    except (EOFError, KeyboardInterrupt):
        return None


@meta_command
def reload(app: ShellApp, args: list[str]):
    """Reload configuration"""
    from kimi_cli.cli import Reload

    raise Reload
