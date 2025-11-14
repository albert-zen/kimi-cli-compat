# Kimi CLI 自定义API版本 - 分发和使用指南

## 概述

这个版本的 Kimi CLI 支持自定义 API 提供商和 API 密钥，你可以配置使用 OpenAI、Anthropic、Kimi 等任何支持的 LLM 提供商。

## 快速安装

### 方法 1：预编译版本

如果你下载的是预编译的 kimi.exe：

1. **下载 kimi.exe**
   - 从发布页面下载 `kimi.exe`

2. **放置到系统路径**（二选一）：
   
   **选项 A：使用安装脚本（推荐）**
   ```bash
   # 右键点击 install.bat，选择"以管理员身份运行"
   install.bat
   ```
   
   **选项 B：手动安装**
   - 创建目录：`%USERPROFILE%\.local\bin`
   - 将 `kimi.exe` 复制到该目录
   - 将该目录添加到系统 PATH 环境变量

3. **验证安装**
   ```bash
   kimi --help
   kimi config --help
   ```

### 方法 2：从源码构建

如果你下载的是源码：

1. **安装 Python 3.13+ 和 uv**
   ```bash
   # 安装 uv (如果还没安装)
   pip install uv
   ```

2. **构建 kimi.exe**
   ```bash
   cd D:\desktop\kimi-cli
   uv sync
   uv run pyinstaller kimi.spec
   ```

3. **安装到系统**
   ```bash
   install.bat
   ```

## 配置使用

### 首次使用 - 交互式配置

```bash
# 运行配置向导
kimi config setup
```

向导会引导你：
1. 添加 API 提供商（OpenAI、Anthropic 等）
2. 配置模型
3. 设置默认模型

### 常用配置命令

```bash
# 1. 查看当前配置
kimi config show

# 2. 添加 OpenAI 提供商
kimi config provider add \
  --name my-openai \
  --type openai_legacy \
  --base-url https://api.openai.com/v1 \
  --api-key sk-...

# 3. 添加 GPT-4 模型
kimi config model add \
  --name gpt-4 \
  --provider my-openai \
  --model-id gpt-4 \
  --max-context 128000 \
  --capability thinking

# 4. 设置为默认模型
kimi config model set-default --name gpt-4

# 5. 测试连接（推荐）
kimi config model test --name gpt-4
```

### 配置示例

#### 配置 OpenAI GPT-4

```bash
# 添加提供商
kimi config provider add --name openai --type openai_legacy --base-url https://api.openai.com/v1 --api-key sk-...

# 添加 GPT-4
kimi config model add --name gpt-4 --provider openai --model-id gpt-4 --max-context 8192 --capability thinking

# 添加 GPT-4 Turbo
kimi config model add --name gpt-4-turbo --provider openai --model-id gpt-4-turbo-preview --max-context 128000 --capability thinking --capability image_in

# 设为默认
kimi config model set-default --name gpt-4-turbo
```

#### 配置 Anthropic Claude

```bash
# 添加提供商
kimi config provider add --name anthropic --type anthropic --base-url https://api.anthropic.com --api-key sk-ant-...

# 添加 Claude Sonnet
kimi config model add --name claude-sonnet --provider anthropic --model-id claude-3-5-sonnet-latest --max-context 200000 --capability thinking --capability image_in

# 设为默认
kimi config model set-default --name claude-sonnet
```

#### 配置本地 Ollama

```bash
# 添加提供商
kimi config provider add --name ollama --type openai_legacy --base-url http://localhost:11434/v1 --api-key ollama

# 添加 LLaMA3
kimi config model add --name llama3 --provider ollama --model-id llama3 --max-context 4096

# 设为默认
kimi config model set-default --name llama3
```

## 环境变量配置

支持使用环境变量覆盖配置：

### OpenAI
```bash
set OPENAI_API_KEY=sk-...
set OPENAI_BASE_URL=https://api.openai.com/v1
set OPENAI_MODEL_NAME=gpt-4
```

### Anthropic
```bash
set ANTHROPIC_API_KEY=sk-ant-...
set ANTHROPIC_BASE_URL=https://api.anthropic.com
set ANTHROPIC_MODEL_NAME=claude-3-5-sonnet-latest
```

### 通用变量（适用于所有提供商）
```bash
set LLM_PROVIDER_API_KEY=sk-...
set LLM_PROVIDER_BASE_URL=https://api.example.com/v1
set LLM_MODEL_NAME=gpt-4
set LLM_MODEL_MAX_CONTEXT_SIZE=8192
```

## 日常使用

### 交互式模式

```bash
# 启动交互式 shell
kimi

# 在 kimi 提示符下
kimi> 帮我写一个快速排序的 Python 函数
kimi> /help  # 查看可用命令
```

### 非交互式模式

```bash
# 单次执行命令
kimi --print --command "解释什么是依赖注入"

# 使用特定模型
kimi --model gpt-4 --print --command "用 Python 写一个装饰器示例"

# 从管道输入
echo "解释什么是快速排序" | kimi --print
```

### 常用参数

```bash
--model MODEL         # 使用指定模型
--work-dir DIR        # 指定工作目录
--continue            # 继续上次的会话
--yolo                # 自动批准所有操作
--print               # 非交互模式
--verbose             # 显示详细信息
```

## 配置管理

```bash
# 列出所有提供商
kimi config provider list

# 列出所有模型
kimi config model list

# 删除模型
kimi config model remove --name old-model

# 删除提供商（先删除使用该提供商的模型）
kimi config provider remove --name old-provider

# 查看完整配置
kimi config show
```

## 故障排查

### 问题 1：kimi 命令找不到

```bash
# 检查安装
where kimi

# 如果找不到，重新运行安装脚本（以管理员身份）
install.bat

# 或者手动检查 PATH 是否包含 %USERPROFILE%\.local\bin
```

### 问题 2：API 密钥无效

```bash
# 测试连接
kimi config model test --name your-model

# 检查配置
kimi config show

# 重新配置
kimi config setup
```

### 问题 3：编码错误

```bash
# 在 CMD/PowerShell 中设置编码
chcp 65001

# 然后运行 kimi
kimi
```

### 问题 4：权限问题

```bash
# 如果提示权限不足，确保：
# 1. 创建目录的权限
# 2. 修改 PATH 的权限（需要管理员）

# 以管理员身份运行 CMD/PowerShell，然后：
install.bat
```

## 配置存储位置

配置文件存储在：
- **Windows**: `%USERPROFILE%\.kimi\config.json`
- **Linux/macOS**: `~/.kimi/config.json`

会话历史存储在：
- **Windows**: `%USERPROFILE%\.kimi\sessions\`

## 卸载

```bash
# 删除配置文件（可选）
rd /s /q %USERPROFILE%\.kimi

# 删除 kimi.exe
rd /s /q %USERPROFILE%\.local\bin

# 从 PATH 中移除 %USERPROFILE%\.local\bin
# 手动编辑系统环境变量
```

## 构建自己的版本

```bash
# 克隆仓库
git clone <repo-url>
cd kimi-cli

# 安装依赖
uv sync

# 构建
uv run pyinstaller kimi.spec

# 安装到系统
install.bat
```

## 获取帮助

```bash
# 查看帮助
kimi --help

# 配置帮助
kimi config --help

# 提供商管理帮助
kimi config provider --help

# 模型管理帮助
kimi config model --help
```

## 许可证

遵循原始项目的许可证。

## 更新日志

### v0.54+config
- 添加自定义 API 提供商支持
- 支持 OpenAI、Anthropic、Kimi 等多种提供商
- 添加配置管理命令（kimi config）
- 添加连接测试功能
- 支持环境变量覆盖配置
- 可打包为独立 exe 文件

---

**提示**：配置完成后，你可以在任意目录右键点击选择"在此处打开命令窗口"，然后直接输入 `kimi` 启动！