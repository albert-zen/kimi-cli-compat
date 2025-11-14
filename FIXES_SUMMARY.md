# Kimi CLI 配置文件修复总结

## 已修复的问题

### 1. 修复 `/model` meta-command 缺失
- **问题**: 用户无法通过 `/model` 命令在交互式会话中查看或切换模型
- **原因**: `src/kimi_cli/ui/shell/model.py` 文件未创建，且在 `metacmd.py` 中未导入
- **修复**:
  - 创建 `src/kimi_cli/ui/shell/model.py`，实现了以下功能：
    - `/model list` - 列出所有配置好的模型
    - `/model current` - 显示当前使用的模型
    - `/model switch <name>` - 切换默认模型并自动重载配置
  - 在 `src/kimi_cli/ui/shell/metacmd.py` 中添加导入 `from . import model`

### 2. 修复 `kimi config setup` 非交互问题
- **问题**: `kimi config setup` 只输出固定文字就退出，没有交互式引导
- **原因**: 原实现逻辑简单，没有正确检查现有配置并提供交互选项
- **修复**:
  - 重写 `cli_config.py` 中的 `interactive_setup()` 函数
  - 添加对现有配置的检查，并提供选项：
    - `add` - 在现有配置上添加新的 provider/model
    - `reconfigure` - 清除现有配置从头开始
    - `cancel` - 取消设置
  - 修复 Windows 编码问题，将 Unicode 符号 `•` 替换为 `*` 避免 GBK 编码错误
  - 增加完整的交互流程，包括 provider 添加、model 添加、default model 设置等

### 3. 相关的命令和配置改进

#### CLI 命令可用性
- `kimi -h` / `kimi --help` - 显示主帮助
- `kimi config --help` - 显示配置管理帮助
- `kimi config provider [add|list|remove]` - 管理 LLM provider
- `kimi config model [add|list|remove|set-default]` - 管理 LLM 模型
- `kimi config setup` - 完整的交互式配置向导
- `kimi config show` - 显示当前配置

#### 交互式 Session 中的 Meta Commands
- `/help` - 显示帮助
- `/model list` - 列出模型
- `/model current` - 显示当前模型
- `/model switch <name>` - 切换模型
- `/setup` - 交互式设置（不同于此处的 `kimi config setup`）

## 配置文件结构

配置文件位于 `~/.kimi/config.json`，包含：
- `providers` - API 提供商配置（API key、base URL 等）
- `models` - 模型配置（使用的 provider、model ID、context size、capabilities 等）
- `default_model` - 默认使用的模型名称
- `loop_control` - Agent 循环控制参数
- `services` - 附加服务配置（如搜索服务）

## 使用流程

1. **首次使用**:
   ```bash
   kimi config setup
   ```
   按照向导添加 provider 和 model

2. **查看配置**:
   ```bash
   kimi config show
   ```

3. **交互式会话中切换模型**:
   ```
   /model list
   /model switch my-model
   ```

4. **手动添加配置**:
   ```bash
   kimi config provider add my-openai -t openai_legacy -u https://api.openai.com/v1 -k sk-xxxx
   kimi config model add gpt-4o -p my-openai -i gpt-4o --max-context 128000
   kimi config model set-default gpt-4o
   ```
