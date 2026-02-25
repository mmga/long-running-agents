# Long-Running Autonomous Coding Agent — Copilot 指南

本项目是一个**长期运行自主编码代理**，基于 Anthropic 文章 "Effective harnesses for long-running agents" 的核心模式。

## 项目架构

采用**双代理模式**：
1. **初始化代理** (Session 1) — 读取 `app_spec.txt`，生成 `feature_list.json` (200+ 测试用例)，创建启动脚本，搭建项目骨架
2. **编码代理** (Session 2+) — 循环读取进度 → 回归测试 → 选功能 → 实现 → 验证 → 提交

## 关键文件

| 文件 | 用途 |
|------|------|
| `main.py` | 主入口，命令行参数解析和代理循环 |
| `agent.py` | 代理会话逻辑 (Claude SDK 交互) |
| `client.py` | Claude SDK 客户端配置 (权限、安全钩子、MCP) |
| `security.py` | Bash 命令白名单验证 (纵深防御) |
| `progress.py` | 进度跟踪和显示工具 |
| `prompts.py` | Prompt 加载与管理 |
| `prompts/app_spec.txt` | 应用规格 (可自定义) |
| `prompts/initializer_prompt.md` | 初始化代理 Prompt |
| `prompts/coding_prompt.md` | 编码代理 Prompt |

## 编码规范

- **语言**: Python 3.10+，使用 type hints
- **异步**: 所有代理交互使用 `asyncio`
- **SDK**: 使用 `claude_code_sdk` (ClaudeSDKClient, ClaudeCodeOptions)
- **安全**: 严格白名单安全模型——在 `security.py` 的 `ALLOWED_COMMANDS` 中管理允许的命令
- **进度**: `feature_list.json` 是核心单一事实来源，**只允许修改 `passes` 字段**
- **Windows 兼容**: 所有路径处理使用 `pathlib.Path`，支持 Windows PowerShell

## 安全模型

三层纵深防御：
1. 操作系统沙箱隔离
2. 文件系统限制在项目目录内
3. Bash 命令白名单 (`security.py`)

修改命令白名单时，必须同时更新 `ALLOWED_COMMANDS` 集合和相应的验证函数。

## 工作流

项目支持三个核心工作流（详见 `.github/instructions/`）：
- **init-project**: 初始化长期运行项目
- **continue**: 继续实现功能 (编码代理 10 步工作流)
- **progress**: 查看进度面板
