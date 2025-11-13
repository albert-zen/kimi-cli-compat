# Kimi CLI Configuration Guide

Kimi CLI now supports flexible configuration of API providers and models through the `kimi config` command.

## Quick Start

### Interactive Setup
Run the interactive setup wizard to configure your first provider and model:

```bash
kimi config setup
```

This will guide you through:
1. Adding an API provider (e.g., OpenAI, Anthropic, Kimi)
2. Configuring a model
3. Setting a default model

### Manual Configuration

#### 1. Add an API Provider

```bash
# OpenAI example
kimi config provider add \
  --name my-openai \
  --type openai_legacy \
  --base-url https://api.openai.com/v1 \
  --api-key sk-...

# Anthropic example
kimi config provider add \
  --name my-anthropic \
  --type anthropic \
  --base-url https://api.anthropic.com \
  --api-key sk-ant-...

# With custom headers
kimi config provider add \
  --name custom-provider \
  --type openai_legacy \
  --base-url https://api.example.com/v1 \
  --api-key sk-... \
  --header "X-Custom: value" \
  --header "Authorization: Bearer token"
```

**Provider Types:**
- `kimi`: Moonshot AI (Kimi)
- `openai_legacy`: OpenAI Chat API
- `openai_responses`: OpenAI Responses API
- `anthropic`: Anthropic (Claude)
- `_chaos`: Chaos (for testing)

#### 2. Add a Model

```bash
kimi config model add \
  --name gpt-4-turbo \
  --provider my-openai \
  --model-id gpt-4-turbo-preview \
  --max-context 128000 \
  --capability thinking \
  --capability image_in
```

**Model Capabilities:**
- `image_in`: Model supports image input
- `thinking`: Model supports reasoning/thinking

#### 3. Set Default Model

```bash
kimi config model set-default --name gpt-4-turbo
```

#### 4. View Configuration

```bash
# Show all configuration
kimi config show

# List providers
kimi config provider list

# List models
kimi config model list
```

## Environment Variables

You can override configuration using environment variables:

### Provider-Specific Variables

**Kimi:**
- `KIMI_BASE_URL`: Override base URL
- `KIMI_API_KEY`: Override API key
- `KIMI_MODEL_NAME`: Override model name
- `KIMI_MODEL_MAX_CONTEXT_SIZE`: Override max context size
- `KIMI_MODEL_CAPABILITIES`: Override capabilities (comma-separated)

**OpenAI:**
- `OPENAI_BASE_URL`: Override base URL
- `OPENAI_API_KEY`: Override API key
- `OPENAI_MODEL_NAME`: Override model name
- `OPENAI_MODEL_MAX_CONTEXT_SIZE`: Override max context size

**Anthropic:**
- `ANTHROPIC_BASE_URL`: Override base URL
- `ANTHROPIC_API_KEY`: Override API key
- `ANTHROPIC_MODEL_NAME`: Override model name
- `ANTHROPIC_MODEL_MAX_CONTEXT_SIZE`: Override max context size

### Generic Variables (apply to all providers)

- `LLM_PROVIDER_BASE_URL`: Override provider base URL
- `LLM_PROVIDER_API_KEY`: Override provider API key
- `LLM_MODEL_NAME`: Override model name
- `LLM_MODEL_MAX_CONTEXT_SIZE`: Override max context size

**Priority:** Provider-specific variables > Generic variables > Config file

## Using Configured Models

Once configured, use your models with the `--model` flag:

```bash
# Use a specific model
kimi --model gpt-4-turbo

# Use the default model
kimi

# Use with print mode
kimi --model gpt-4-turbo --print --command "Explain this code"
```

## Configuration File Location

Configuration is stored in `~/.kimi/config.json`:

- **Windows**: `C:\Users\<Username>\.kimi\config.json`
- **Linux/macOS**: `~/.kimi/config.json`

## Examples

### OpenAI with GPT-4

```bash
# Add provider
kimi config provider add \
  --name openai \
  --type openai_legacy \
  --base-url https://api.openai.com/v1 \
  --api-key $OPENAI_API_KEY

# Add model
kimi config model add \
  --name gpt-4 \
  --provider openai \
  --model-id gpt-4 \
  --max-context 8192 \
  --capability thinking

# Set as default
kimi config model set-default --name gpt-4
```

### Anthropic with Claude

```bash
# Add provider
kimi config provider add \
  --name anthropic \
  --type anthropic \
  --base-url https://api.anthropic.com \
  --api-key $ANTHROPIC_API_KEY

# Add Claude model
kimi config model add \
  --name claude-sonnet \
  --provider anthropic \
  --model-id claude-3-5-sonnet-latest \
  --max-context 200000 \
  --capability thinking

# Set as default
kimi config model set-default --name claude-sonnet
```

### Local LLM (e.g., Ollama)

```bash
# Add provider
kimi config provider add \
  --name local-ollama \
  --type openai_legacy \
  --base-url http://localhost:11434/v1 \
  --api-key ollama

# Add model
kimi config model add \
  --name llama3 \
  --provider local-ollama \
  --model-id llama3 \
  --max-context 4096
```

## Managing Configuration

### Remove a Model

```bash
kimi config model remove --name old-model
```

### Remove a Provider

```bash
# First remove models that use the provider
kimi config model remove --name model-using-provider

# Then remove the provider
kimi config provider remove --name old-provider
```

### Reset Configuration

If you need to start over, simply delete the configuration file:

```bash
# Linux/macOS
rm ~/.kimi/config.json

# Windows
rm C:\Users\<Username>\.kimi\config.json
```

The next time you run `kimi`, a new default configuration will be created.

## Troubleshooting

### Provider Not Found
If you get an error that a provider is not found:
- Make sure the provider is added with `kimi config provider add`
- Check spelling of the provider name
- Verify the provider exists with `kimi config provider list`

### Model Not Found
If you get an error that a model is not found:
- Make sure the model is added with `kimi config model add`
- Check spelling of the model name
- Verify the model exists with `kimi config model list`

### API Key Errors
If you get authentication errors:
- Verify your API key is correct
- Check if the API key needs to be regenerated
- Ensure you're using the correct provider type for your API key

### Environment Variables Not Working
- Environment variables override config file settings
- Provider-specific variables take precedence over generic variables
- Check for typos in variable names
- Ensure variables are exported in your shell

## Configuration Schema

### Provider Configuration

```json
{
  "providers": {
    "provider-name": {
      "type": "kimi|openai_legacy|openai_responses|anthropic|_chaos",
      "base_url": "https://api.example.com/v1",
      "api_key": "sk-...",
      "custom_headers": {
        "X-Custom": "value"
      }
    }
  }
}
```

### Model Configuration

```json
{
  "models": {
    "model-name": {
      "provider": "provider-name",
      "model": "model-id-from-provider",
      "max_context_size": 128000,
      "capabilities": ["thinking", "image_in"]
    }
  }
}
```

## Getting Help

```bash
# General help
kimi --help

# Config help
kimi config --help

# Provider management help
kimi config provider --help

# Model management help
kimi config model --help

# Setup wizard help
kimi config setup --help
```