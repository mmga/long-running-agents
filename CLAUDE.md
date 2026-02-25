# Long-Running Autonomous Coding Agent

基于 [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 的实现。

## 项目概述

使用双代理模式 (初始化代理 + 编码代理)，在多个上下文窗口间自主构建完整的生产级应用。

## 关键文件

- `main.py` — 主入口 (CLI 参数, 代理循环)
- `agent.py` — 代理会话逻辑 (Claude SDK 交互)
- `client.py` — SDK 客户端配置 (权限, 安全钩子, MCP)
- `security.py` — Bash 命令白名单 (纵深防御)
- `progress.py` — 进度跟踪
- `prompts.py` — Prompt 加载
- `prompts/` — Prompt 模板和应用规格

## 编码规范

- Python 3.10+, type hints, `asyncio`
- `pathlib.Path` 处理路径 (Windows 兼容)
- `feature_list.json` 是单一事实来源——**只允许修改 `passes` 字段**
- SDK: `claude_code_sdk` (ClaudeSDKClient, ClaudeCodeOptions, HookMatcher)
- 安全钩子: 返回 `{}` 放行, `{"decision": "block", "reason": "..."}` 阻止
- 模块注释中文, 函数/变量英文

## 安全模型

1. 操作系统沙箱隔离
2. 文件系统限制在项目目录内
3. 命令白名单 (`security.py` → `ALLOWED_COMMANDS`)

## 运行

```bash
pip install -r requirements.txt
python main.py --project-dir ./my-app
```

环境变量: `ANTHROPIC_API_KEY` (必需)
