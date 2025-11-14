# Kimi CLI 配置迁移指南

如果您之前使用环境变量或其他方式配置 Kimi CLI，想要迁移到新的配置系统：

## 从环境变量迁移

旧方式（仍然支持，用于覆盖配置）：
```bash
export KIMI_BASE_URL=https://api.moonshot.cn/v1
export KIMI_API_KEY=sk-xxx
export KIMI_MODEL_NAME=kimi-latest
```

新方式（推荐使用）：
```bash
# 使用交互式向导
kimi config setup

# 或手动添加配置
kimi config provider add moonshot -t kimi -u https://api.moonshot.cn/v1 -k sk-xxx
kimi config model add kimi-pro -p moonshot -i kimi-latest --max-context 128000
kimi config model set-default kimi-pro
```

**优先级**：环境变量 > 配置的模型 > 默认行为

## 配置系统优势

1. **多提供商支持**：可以同时配置 Kimi、OpenAI、Anthropic 等多个提供商
2. **多模型管理**：为每个提供商配置多个模型，随时切换
3. **会话持久化**：配置保存在 `~/.kimi/config.json`，跨会话保持
4. **交互式管理**：通过 `/model` 命令在会话中快速切换
5. **更细粒度控制**：为每个模型指定 context size、capabilities 等

## 快速修复命令列表

```bash
# 检查当前配置
kimi config show

# 测试模型切换
kimi kimi -c "/version" --model your-model

# 在交互式会话中
kimi kimi
# 然后输入: /model list

# 如果配置有问题，重置为默认
kimi config setup  # 选择 "reconfigure"
```

## 常见问题

**Q: 为什么 `kimi config setup` 显示 "Configuration saved" 就结束了？**
A: 这在修复前是一个 bug。修复后，它会显示完整的交互式向导。

**Q: `/model` 命令说 "Unknown command"**
A: 这是修复前的 bug。修复后，/model 是可用的 meta-command。

**Q: 我已经有环境变量配置了，需要改吗？**
A: 不需要。环境变量仍然工作，且优先级更高。但建议迁移到配置文件以获得更好的管理体验。

**Q: 可以配置多个 API key 吗？**
A: 可以！为每个提供商创建一个 provider 配置，每个可以有独立的 API key。

**Q: 切换模型需要重启吗？**
A: 使用 `/model switch` 命令不需要，会自动重载。使用 `kimi config model set-default` 后需要重启。

## 典型配置示例

```json
{
  "default_model": "kimi-pro",
  "models": {
    "kimi-pro": {
      "provider": "moonshot",
      "model": "moonshot-v1-32k",
      "max_context_size": 32000,
      "capabilities": ["thinking"]
    },
    "claude-pro": {
      "provider": "anthropic",
      "model": "claude-3-5-sonnet-latest",
      "max_context_size": 200000,
      "capabilities": ["thinking", "image_in"]
    }
  },
  "providers": {
    "moonshot": {
      "type": "kimi",
      "base_url": "https://api.moonshot.cn/v1",
      "api_key": "sk-xxx"
    },
    "anthropic": {
      "type": "anthropic",
      "base_url": "https://api.anthropic.com",
      "api_key": "sk-ant-xxx"
    }
  }
}
```
