# 🤖 长期运行自主编码代理

基于 [Anthropic 文章: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 的实现。

使用**双代理模式** (初始化代理 + 编码代理)，在多个上下文窗口间自主构建完整的生产级应用。

## 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                    主控制循环 (main.py)                    │
│                                                         │
│   Session 1:  初始化代理                                  │
│   ├── 读取 app_spec.txt                                  │
│   ├── 生成 feature_list.json (200+ 测试用例)              │
│   ├── 创建 init.sh 启动脚本                               │
│   ├── 初始化 Git 仓库                                     │
│   └── 搭建项目骨架                                        │
│                                                         │
│   Session 2+: 编码代理 (循环)                              │
│   ├── 1. 读取进度文件 + Git 日志                           │
│   ├── 2. 启动服务                                        │
│   ├── 3. 回归测试已完成功能                                │
│   ├── 4. 选择 1 个最高优先级未完成功能                      │
│   ├── 5. 实现功能                                        │
│   ├── 6. 浏览器自动化验证 (Puppeteer)                      │
│   ├── 7. 更新 feature_list.json                          │
│   ├── 8. Git 提交                                        │
│   ├── 9. 更新进度笔记                                     │
│   └── 10. 干净结束会话                                    │
│                                                         │
│   直到所有 200+ 测试通过 → 完成! 🎉                        │
└─────────────────────────────────────────────────────────┘
```

## 前置条件

1. **Python 3.10+**
2. **Node.js & npm** — 用于 Claude Code CLI 和 Puppeteer
3. **Claude Code CLI**:
   ```bash
   npm install -g @anthropic-ai/claude-code
   ```
4. **Python 依赖**:
   ```bash
   pip install -r requirements.txt
   ```
5. **API Key**:
   ```bash
   # Windows PowerShell
   $env:ANTHROPIC_API_KEY='your-api-key-here'

   # Linux/macOS
   export ANTHROPIC_API_KEY='your-api-key-here'
   ```

## 快速开始

```bash
# 使用默认 Todo 应用规格启动
python main.py --project-dir ./my-todo-app

# 使用自定义应用规格
python main.py --project-dir ./my-app --app-spec ./my-custom-spec.txt

# 限制迭代次数 (适合测试)
python main.py --project-dir ./my-app --max-iterations 3

# 继续已有项目 (自动检测)
python main.py --project-dir ./my-app
```

## 命令行选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--project-dir` | 项目工作目录 | `./generations/demo_project` |
| `--max-iterations` | 最大迭代次数 | 无限制 |
| `--model` | Claude 模型 | `claude-sonnet-4-5-20250929` |
| `--app-spec` | 自定义应用规格文件 | 内置 Todo 应用 |

## 项目结构

```
long-running-agents/
├── main.py                   # 主入口
├── agent.py                  # 代理会话逻辑
├── client.py                 # Claude SDK 客户端配置
├── security.py               # Bash 命令白名单和验证
├── progress.py               # 进度跟踪工具
├── prompts.py                # Prompt 加载工具
├── prompts/
│   ├── app_spec.txt          # 应用规格 (可替换)
│   ├── initializer_prompt.md # 初始化代理 Prompt
│   └── coding_prompt.md      # 编码代理 Prompt
├── requirements.txt          # Python 依赖
└── README.md                 # 本文件
```

## 自定义

### 构建不同的应用
编辑或替换 `prompts/app_spec.txt`，写入你想要构建的应用规格。

### 调整功能数量
编辑 `prompts/initializer_prompt.md`，将 "200 features" 改为更小的数字 (如 20-50) 以加速演示。

### 修改允许的命令
编辑 `security.py` 中的 `ALLOWED_COMMANDS` 集合。

## 安全模型

采用纵深防御策略:

1. **操作系统沙箱** — Bash 命令在隔离环境中运行
2. **文件系统限制** — 文件操作限制在项目目录内
3. **命令白名单** — 只允许特定命令:
   - 文件查看: `ls`, `cat`, `head`, `tail`, `wc`, `grep`
   - Node.js: `npm`, `node`, `npx`
   - 版本控制: `git`
   - 进程管理: `ps`, `lsof`, `sleep`, `pkill` (仅限开发进程)

## 常见问题

**Q: 首次运行看起来卡住了？**
A: 正常。初始化代理正在生成 200 个详细测试用例，这需要较长时间。留意 `[工具: ...]` 输出确认代理在工作。

**Q: 命令被安全钩子阻止？**
A: 代理尝试运行了不在白名单中的命令。如有需要，将命令添加到 `security.py` 的 `ALLOWED_COMMANDS`。

**Q: 如何暂停和恢复？**
A: 按 `Ctrl+C` 暂停。重新运行相同的命令即可恢复 — 代理会从进度文件和 Git 日志中获取上下文。

## 参考

- [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Quickstart 代码](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)
