# Kimi CLI - AI Coding Agent

## Project Overview

Kimi CLI is an interactive command-line interface agent specializing in software engineering tasks. It's built with Python and provides a modular architecture for AI-powered development assistance. The project uses a sophisticated agent system with customizable tools, multiple UI modes, and extensive configuration options.

## Technology Stack

- **Language**: Python 3.13+
- **Package Management**: uv (modern Python package manager)
- **Build System**: uv_build
- **CLI Framework**: Typer 0.20.0
- **LLM Integration**: kosong 0.25.0 (custom LLM framework)
- **Async Runtime**: asyncio with aiohttp 3.13.2
- **Testing**: pytest with asyncio support
- **Code Quality**: ruff (linting/formatting), pyright (type checking)
- **Distribution**: PyInstaller for standalone executables
- **Data Validation**: Pydantic 2.12.4
- **Terminal UI**: rich 14.2.0, prompt-toolkit 3.0.52
- **Retry Logic**: tenacity 9.1.2
- **MCP Support**: fastmcp 2.12.5 (Model Context Protocol)
- **Web Scraping**: trafilatura 2.0.0

## Architecture

### Core Components

1. **Agent System** (`src/kimi_cli/agentspec.py`)
   - YAML-based agent specifications in `src/kimi_cli/agents/default/`
   - System prompt templating with builtin arguments
   - Tool loading and dependency injection
   - Subagent support for task delegation

2. **Soul Architecture** (`src/kimi_cli/soul/`)
   - `KimiSoul`: Main agent execution engine
   - `Context`: Session history management
   - `DenwaRenji`: Communication hub for tools (電話連絡 - "phone contact")
   - Event-driven architecture with retry mechanisms

3. **UI Modes** (`src/kimi_cli/ui/`)
   - **Shell**: Interactive terminal interface (default)
   - **Print**: Non-interactive mode for scripting
   - **ACP**: Agent Client Protocol server mode
   - **Wire**: Wire protocol for external integration

4. **Tool System** (`src/kimi_cli/tools/`)
   - Modular tool architecture with dependency injection
   - Built-in tools: bash, file operations, web search, task management
   - MCP (Model Context Protocol) integration for external tools
   - Custom tool development support

### Key Directories

```
src/kimi_cli/
├── agents/           # Default agent configurations
│   └── default/     # Default agent with YAML specs
├── soul/            # Core agent execution logic
│   ├── kimisoul.py  # Main agent execution logic
│   ├── context.py   # Session history management
│   ├── runtime.py   # Dependency injection runtime
│   └── denwarenji.py # Communication hub
├── tools/           # Tool implementations
│   ├── bash/       # Shell command execution (platform-aware)
│   ├── file/       # File operations (read, write, grep, etc.)
│   ├── web/        # Web search and URL fetching
│   ├── task/       # Subagent task delegation
│   ├── dmail/      # Time-travel messaging system
│   ├── think/      # Internal reasoning tool
│   └── todo/       # Task management
├── ui/              # User interface implementations
│   ├── shell/      # Interactive terminal (default)
│   ├── print/      # Non-interactive scripting
│   ├── acp/        # Agent Client Protocol server
│   └── wire/       # Wire protocol for IPC
└── utils/           # Utility functions
```

## Build and Development

### Installation

```bash
# Install with uv
uv sync

# Install development dependencies
uv sync --group dev

# Install from PyPI
uv tool install kimi-cli
```

### Build Commands

```bash
# Format code
make format
# or: uv run ruff check --fix && uv run ruff format

# Run linting and type checking
make check
# or: uv run ruff check && uv run ruff format --check && uv run pyright

# Run tests
make test
# or: uv run pytest tests -vv

# Build standalone executable
make build
# or: uv run pyinstaller kimi.spec

# Run AI-powered tests
make ai-test
```

### Configuration

Configuration file: `~/.kimi/config.json`

Default configuration includes:

- LLM provider settings (Kimi API by default)
- Model configurations with context size limits
- Loop control parameters (max steps, retries)
- Service configurations (Moonshot Search API)

Configuration management commands:
```bash
kimi config show          # Show current configuration
kimi config model list    # List available models
kimi config provider list # List providers
kimi config setup         # Interactive setup wizard
```

## Testing Strategy

- **Unit Tests**: Comprehensive test coverage for all tools and core components
- **Integration Tests**: End-to-end testing of agent workflows
- **Mock Providers**: LLM interactions mocked for consistent testing
- **Fixtures**: Extensive pytest fixtures for agent components and tools
- **Async Testing**: Full async/await testing support

Test files follow the pattern `test_*.py` and are organized by component:

- `test_load_agent.py`: Agent loading and configuration
- `test_bash.py`: Shell command execution
- `test_*_file.py`: File operation tools
- `test_task_subagents.py`: Subagent functionality
- `test_model_switching.py`: Model switching features

Key test fixtures in `tests/conftest.py`:
- `config`: Config instance with test settings
- `llm`: LLM instance with MockChatProvider
- `session`: Session instance for testing
- `runtime`: Runtime instance with all dependencies
- Individual tool fixtures for each tool

## Code Style Guidelines

- **Line Length**: 100 characters maximum
- **Formatter**: ruff with specific rule selection
- **Type Hints**: Enforced by pyright with strict mode for core modules
- **Import Organization**: isort rules applied
- **Error Handling**: Specific exception types with proper chaining
- **Logging**: Structured logging with loguru

Selected ruff rules:

- E: pycodestyle
- F: Pyflakes
- UP: pyupgrade
- B: flake8-bugbear
- SIM: flake8-simplify
- I: isort

## Security Considerations

- **File System Access**: Restricted to working directory by default
- **API Keys**: Handled as SecretStr with proper serialization
- **Shell Commands**: Executed with caution, user awareness emphasized
- **Network Requests**: Web tools with configurable endpoints
- **Session Management**: Persistent sessions with history tracking

## Agent Development

### Custom Agent Creation

1. Create agent specification file (YAML format) in `src/kimi_cli/agents/`
2. Define system prompt with template variables
3. Select and configure tools
4. Optionally extend existing agents

### Available Tools

- **Bash/CMD**: Execute shell commands (platform-aware)
- **ReadFile**: Read file contents with line limits
- **WriteFile**: Write content to files
- **Glob**: File pattern matching
- **Grep**: Content searching with regex
- **StrReplaceFile**: String replacement in files
- **PatchFile**: Apply patches to files
- **SearchWeb**: Web search functionality
- **FetchURL**: Download web content
- **Task**: Delegate to subagents
- **SendDMail**: Time-travel messaging
- **Think**: Internal reasoning tool
- **SetTodoList**: Task management

### System Prompt Arguments

Builtin variables available in system prompts:

- `${KIMI_NOW}`: Current timestamp
- `${KIMI_WORK_DIR}`: Working directory path
- `${KIMI_WORK_DIR_LS}`: Directory listing output
- `${KIMI_AGENTS_MD}`: Project AGENTS.md content

## Deployment

- **PyPI Package**: Distributed as `kimi-cli`
- **Standalone Binary**: Built with PyInstaller (~62MB)
- **Entry Point**: `kimi` command-line tool
- **Configuration**: User-specific config in `~/.kimi/`

### Recent Build Success (2025-11-14)

- Successfully built Windows executable with all features
- Verified configuration management, model switching, and CLI commands
- Complete tool integration including bash, file operations, web search
- Interactive model switching with `/model` meta-commands

## Key Dependencies

- `kosong==0.25.0` - Custom LLM framework
- `typer==0.20.0` - CLI framework
- `pydantic==2.12.4` - Data validation
- `rich==14.2.0` - Terminal formatting
- `aiohttp==3.13.2` - Async HTTP client
- `fastmcp==2.12.5` - MCP (Model Context Protocol) support
- `tenacity==9.1.2` - Retry mechanisms

## Version History

This project follows semantic versioning. For detailed version history, release notes, and changes across all versions, please refer to `CHANGELOG.md` in the project root.

Current version: 0.54

## Development Workflow

### Project Structure Analysis

The project is organized with a clear separation of concerns:

- **Configuration Management**: Centralized in `src/kimi_cli/config.py` with Pydantic models for type safety
- **Agent System**: YAML-based specifications allowing easy customization and extension
- **Tool Architecture**: Modular design with dependency injection and comprehensive error handling
- **UI Layer**: Multiple interface modes supporting different use cases (interactive, scripting, protocol-based)
- **Testing**: Comprehensive test suite with fixtures and mock providers for reliable testing

### Key Configuration Files

- `pyproject.toml`: Project metadata, dependencies, and tool configurations
- `kimi.spec`: PyInstaller configuration for standalone executable builds
- `Makefile`: Development automation with targets for formatting, testing, and building
- `src/kimi_cli/agents/default/agent.yaml`: Default agent configuration with tool selection

### Build Process

1. **Development Setup**: Uses `uv` for fast dependency management and virtual environments
2. **Code Quality**: Enforced through ruff (formatting/linting) and pyright (type checking)
3. **Testing**: pytest with asyncio support for comprehensive test coverage
4. **Distribution**: PyInstaller creates standalone executables for Windows, macOS, and Linux

### Runtime Architecture

- **Async Foundation**: Built on asyncio for concurrent operations and responsive UI
- **Event-Driven**: Message-based communication between components using DenwaRenji
- **Retry Mechanisms**: Tenacity-based retry logic for robust error handling
- **Session Management**: Persistent sessions with context compaction and history tracking
- **Tool Integration**: MCP support for external tools and custom tool development

### Platform Support

- **Cross-Platform**: Supports Windows, macOS, and Linux
- **Shell Integration**: Platform-aware command execution (CMD on Windows, Bash on Unix)
- **Path Handling**: Proper path resolution across different operating systems
- **Encoding**: UTF-8 support for international compatibility

## Build System Details

### External Dependencies
- **ripgrep**: Auto-downloaded (v15.0.0) for Windows/Unix platforms
- **Platform Detection**: Automatic target architecture detection
- **Cross-Platform Support**: Dedicated handling for different operating systems

### PyInstaller Configuration
- **Entry Point**: `src/kimi_cli/cli.py`
- **Compression**: UPX compression enabled
- **Console Application**: Built as console app with all dependencies bundled
- **Custom Utils**: Uses `kimi_cli.utils.pyinstaller` for datas and hiddenimports

### Type Checking Configuration
- **Mode**: Standard type checking with strict mode for core modules
- **Strict Modules**: prompts, soul, tools, ui components
- **Include Paths**: src, tests, tests_ai/scripts
- **Exclude**: __pycache__ directories

This comprehensive documentation serves as a complete reference for AI coding agents working with the Kimi CLI project, covering all aspects from development setup to deployment and maintenance.
