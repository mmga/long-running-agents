# Long-Running Autonomous Coding Agent

基于 [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 的实现。

## Working Agreements

- 使用 Python 3.10+，所有函数必须有 type hints
- 异步代理交互使用 `asyncio`
- 路径处理始终使用 `pathlib.Path`（Windows 兼容）
- `feature_list.json` 是单一事实来源，**只允许修改 `passes` 字段**
- 修改后运行 `python -m py_compile <file>` 验证语法

## Project Setup

```bash
pip install -r requirements.txt
```

依赖：`anthropic`, `claude-code-sdk`

环境变量：
- `ANTHROPIC_API_KEY` — 必需

## Project Structure

```
main.py                   # 主入口 (命令行参数, 代理循环)
agent.py                  # 代理会话逻辑 (Claude SDK 交互)
client.py                 # SDK 客户端配置 (权限, 安全钩子, MCP)
security.py               # Bash 命令白名单验证 (纵深防御)
progress.py               # 进度跟踪工具
prompts.py                # Prompt 加载管理
prompts/
  app_spec.txt            # 应用规格 (可替换)
  initializer_prompt.md   # 初始化代理 Prompt
  coding_prompt.md        # 编码代理 Prompt
```

## Architecture

**双代理模式：**

1. **初始化代理** (Session 1):
   - 读取 `app_spec.txt` → 生成 `feature_list.json` (200+ 测试用例)
   - 创建 `init.sh` / `init.ps1` 启动脚本
   - 初始化 Git，搭建项目骨架

2. **编码代理** (Session 2+, 循环):
   - 读取进度 + Git 日志 → 回归测试 → 选 1 个功能 → 实现 → 浏览器验证 → 更新 `feature_list.json` → Git 提交 → 更新进度

## Security Model

三层纵深防御：
1. **操作系统沙箱** — Bash 命令在隔离环境运行
2. **文件系统限制** — 文件操作限制在项目目录内
3. **命令白名单** — 详见 `security.py` 的 `ALLOWED_COMMANDS`

修改白名单时：更新 `ALLOWED_COMMANDS` 集合 + 相应验证函数。

## Coding Conventions

- 模块注释使用中文，函数名/变量名使用英文
- SDK 类型：`ClaudeSDKClient`, `ClaudeCodeOptions`, `HookMatcher`
- 安全钩子签名：`async def hook(input_data, tool_use_id=None, context=None)`
- 返回 `{}` 表示放行，`{"decision": "block", "reason": "..."}` 表示阻止
- MCP 工具命名：`mcp__puppeteer__puppeteer_*`

## Workflows

### `/init-project` — 初始化项目
1. 确认项目需求（应用类型、技术栈、目录）
2. 创建 `feature_list.json`（50-200 个功能，按优先级排列）
3. 创建 `claude-progress.txt`
4. 搭建项目骨架
5. `git init && git add . && git commit -m "Initial setup"`
6. 通知用户

### `/continue` — 继续实现功能
1. 读取 `claude-progress.txt` + `git log`
2. 回归测试 1-2 个已通过的核心功能
3. 选择优先级最高的未通过功能
4. 实现功能
5. 浏览器验证（截图 + 操作流程）
6. 更新 `feature_list.json`（仅修改 `passes` 字段）
7. `git add . && git commit -m "Implement: [功能描述] - verified"`
8. 更新 `claude-progress.txt`
9. 汇报进度

### `/progress` — 查看进度
1. 读取 `feature_list.json` 统计各维度完成情况
2. 读取 `claude-progress.txt`
3. `git log --oneline -20`
4. 生成格式化进度报告（进度条 + 分类统计）

## Testing

运行项目：
```bash
python main.py --project-dir ./my-app
python main.py --project-dir ./my-app --max-iterations 3
python main.py --project-dir ./my-app --app-spec ./my-spec.txt
```
