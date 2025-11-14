# Kimi CLI 自定义API版本 - 快速开始

## 步骤 1：安装

### 选项 A：下载预编译版本

1. 从发布页面下载 `kimi.exe` 和 `install.bat`
2. 右键点击 `install.bat`，选择"以管理员身份运行"
3. 完成！

### 选项 B：从源码构建

如果你在本目录下：

```bash
# 构建
uv run pyinstaller kimi.spec

# 安装到系统
install.bat
```

## 步骤 2：配置

### 快速配置 - 使用环境变量（推荐）

```bash
# 配置 OpenAI (在 CMD 中)
set OPENAI_API_KEY=sk-your-api-key-here

# 配置 Anthropic
set ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# 配置 Kimi/Moonshot
set KIMI_API_KEY=your-kimi-api-key
```

### 完整配置 - 使用配置文件

```bash
# 运行交互式配置向导
kimi config setup
```

或者手动配置：

```bash
# 1. 添加提供商（以 OpenAI 为例）
kimi config provider add --name my-openai --type openai_legacy --base-url https://api.openai.com/v1 --api-key sk-...

# 2. 添加模型
kimi config model add --name gpt-4 --provider my-openai --model-id gpt-4 --max-context 8192

# 3. 设为默认
kimi config model set-default --name gpt-4

# 4. 测试连接
kimi config model test --name gpt-4
```

## 步骤 3：使用

### 交互式使用

```bash
# 启动 kimi
kimi

# 在 kimi 提示符下
> 帮我写一个快速排序的 Python 函数
> 解释什么是依赖注入
```

### 非交互式使用

```bash
# 直接执行命令
kimi --print --command "用 Python 写一个装饰器示例"

# 使用特定模型
kimi --model gpt-4 --print --command "解释什么是机器学习"
```

## 配置示例

### OpenAI

```bash
# 设置环境变量快速开始
set OPENAI_API_KEY=sk-...
set LLM_PROVIDER_BASE_URL=https://api.openai.com/v1
set LLM_MODEL_NAME=gpt-4

# 然后直接使用
kimi
```

### Anthropic Claude

```bash
# 配置提供商
kimi config provider add --name anthropic --type anthropic --base-url https://api.anthropic.com --api-key sk-ant-...

# 配置 Sonnet 模型
kimi config model add --name sonnet --provider anthropic --model-id claude-3-5-sonnet-latest --max-context 200000 --capability thinking

# 使用
kimi --model sonnet
```

### 本地 Ollama

```bash
# 确保 Ollama 正在运行

# 配置本地提供商
kimi config provider add --name ollama --type openai_legacy --base-url http://localhost:11434/v1 --api-key ollama

# 配置模型
kimi config model add --name llama3 --provider ollama --model-id llama3 --max-context 4096

# 使用
kimi --model llama3
```

## 常用命令

```bash
# 查看配置
kimi config show

# 列出模型
kimi config model list

# 切换模型（不修改默认）
kimi --model gpt-4

# 修改默认模型
kimi config model set-default --name gpt-4
```

## 故障排查

### kimi 命令找不到

重启命令行或 PowerShell。

如果仍不行：
- 检查 `%USERPROFILE%\.local\bin` 是否在 PATH 中
- 重新运行 `install.bat`（以管理员身份）

### API 连接失败

```bash
# 测试连接
kimi config model test --name your-model-name

# 查看完整配置
kimi config show

# 重新配置
kimi config setup
```

### 其他问题

查看完整文档：`DISTRIBUTE.md`

## 开始使用吧！

```bash
kimi
```

享受你的 AI 助手吧！