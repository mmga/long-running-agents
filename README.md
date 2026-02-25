# 🤖 长期运行自主编码代理

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

基于 [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 的实现。

使用**双代理模式** (初始化代理 + 编码代理)，在多个上下文窗口间自主构建完整的生产级应用。同时提供三种主流 AI 编码助手的工作流配置，让你可以在 **VSCode + Copilot**、**OpenAI Codex** 或 **Antigravity** 中以相同的模式开展长期项目。

---

## 目录

- [架构概览](#架构概览)
- [快速开始](#快速开始)
  - [方式一：Python Harness (全自动)](#方式一python-harness-全自动)
  - [方式二：AI 编码助手工作流 (交互式)](#方式二ai-编码助手工作流-交互式)
- [三种 AI 助手的使用方式](#三种-ai-助手的使用方式)
  - [VSCode + GitHub Copilot](#vscode--github-copilot)
  - [OpenAI Codex CLI](#openai-codex-cli)
  - [Antigravity / Claude Code](#antigravity--claude-code)
- [核心概念](#核心概念)
- [Python Harness 详细用法](#python-harness-详细用法)
- [自定义](#自定义)
- [项目结构](#项目结构)
- [安全模型](#安全模型)
- [常见问题](#常见问题)
- [参考](#参考)

---

## 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                    主控制循环                              │
│                                                         │
│   Session 1:  初始化代理                                  │
│   ├── 读取 app_spec.txt                                  │
│   ├── 生成 feature_list.json (50-200 测试用例)            │
│   ├── 创建启动脚本                                       │
│   ├── 初始化 Git 仓库                                     │
│   └── 搭建项目骨架                                        │
│                                                         │
│   Session 2+: 编码代理 (循环)                              │
│   ├── 1. 读取进度 + Git 日志                              │
│   ├── 2. 回归测试已完成功能                                │
│   ├── 3. 选择 1 个最高优先级功能                           │
│   ├── 4. 实现功能                                        │
│   ├── 5. 浏览器验证                                      │
│   ├── 6. 更新 feature_list.json                          │
│   ├── 7. Git 提交                                        │
│   ├── 8. 更新进度笔记                                     │
│   └── 9. 干净结束会话                                     │
│                                                         │
│   直到所有测试通过 → 完成! 🎉                              │
└─────────────────────────────────────────────────────────┘
```

---

## 快速开始

本项目提供两种使用方式：

### 方式一：Python Harness (全自动)

通过 Python 脚本驱动 Claude SDK，全自动运行双代理循环。

```bash
# 1. 安装依赖
pip install -r requirements.txt
npm install -g @anthropic-ai/claude-code

# 2. 设置 API Key
# Windows PowerShell
$env:ANTHROPIC_API_KEY='your-api-key-here'
# Linux/macOS
export ANTHROPIC_API_KEY='your-api-key-here'

# 3. 启动 (使用内置 Todo 应用规格)
python main.py --project-dir ./my-todo-app

# 使用自定义应用规格
python main.py --project-dir ./my-app --app-spec ./my-spec.txt

# 限制迭代次数 (适合测试)
python main.py --project-dir ./my-app --max-iterations 3
```

代理会自动循环执行 Session，直到所有功能测试通过。按 `Ctrl+C` 暂停，重新运行相同命令即可恢复。

### 方式二：AI 编码助手工作流 (交互式)

将本项目的工作流配置复制到你的目标项目中，通过 AI 编码助手以交互方式逐步实现功能。**这是推荐的使用方式**——你可以在每一步审查和指导 AI 的工作。

```bash
# 将对应平台的配置文件复制到你的项目
# 详见下方 "三种 AI 助手的使用方式"
```

---

## 三种 AI 助手的使用方式

### VSCode + GitHub Copilot

**配置文件位置：** `.github/`

将以下文件复制到你的项目中：

```
your-project/
├── .github/
│   ├── copilot-instructions.md              # 项目级全局指令
│   └── instructions/
│       ├── init-project.instructions.md     # 初始化工作流
│       ├── continue.instructions.md         # 继续实现工作流
│       └── progress.instructions.md         # 进度查看工作流
```

**使用方式：**

1. 将 `.github/` 目录复制到你的项目根目录
2. 编辑 `copilot-instructions.md`，将项目描述改为你的项目
3. 在 Copilot Chat 中：
   - 输入 "按照 init-project 工作流初始化项目" 来创建 `feature_list.json`
   - 输入 "按照 continue 工作流继续实现功能" 来逐个实现
   - 输入 "按照 progress 工作流查看进度" 来查看进度面板

> **提示：** `.instructions.md` 文件带有 `applyTo` 头部，当你编辑匹配的文件 (如 `feature_list.json`) 时，对应的工作流指令会自动激活。

---

### OpenAI Codex CLI

**配置文件：** `AGENTS.md`

将 `AGENTS.md` 复制到你的项目根目录：

```
your-project/
├── AGENTS.md    # 包含所有工作流和编码约定
```

**使用方式：**

1. 将 `AGENTS.md` 复制到你的项目根目录
2. 编辑其中的项目描述和技术栈信息
3. 使用 Codex CLI：
   ```bash
   # 初始化项目
   codex "按照 /init-project 工作流初始化这个项目"

   # 继续实现功能
   codex "按照 /continue 工作流继续实现下一个功能"

   # 查看进度
   codex "按照 /progress 工作流查看当前进度"
   ```

> **提示：** Codex 支持目录层级的 `AGENTS.md`。你可以在子目录放置额外的 `AGENTS.md` 来为不同模块添加特定指令。

---

### Antigravity / Claude Code

**配置文件位置：** `.agent/workflows/`

将以下文件复制到你的项目中：

```
your-project/
├── .agent/
│   └── workflows/
│       ├── init-project.md    # 初始化工作流
│       ├── continue.md        # 继续实现工作流
│       └── progress.md        # 进度查看工作流
├── CLAUDE.md                  # Claude Code 兼容指令 (可选)
```

**使用方式：**

1. 将 `.agent/workflows/` 目录和 `CLAUDE.md` 复制到你的项目根目录
2. 在 Antigravity 或 Claude Code 中使用斜杠命令：
   ```
   /init-project    → 初始化项目，生成 feature_list.json
   /continue        → 继续实现下一个功能
   /progress        → 查看进度面板
   ```

> **提示：** 工作流中的 `// turbo` 注解表示该步骤可以自动执行，无需人工确认。

---

## 核心概念

### `feature_list.json` — 单一事实来源

这是整个系统的核心文件。它是一个 JSON 数组，每个元素代表一个可验证的功能测试用例：

```json
[
  {
    "id": 1,
    "category": "functional",
    "priority": "high",
    "description": "用户可以创建新的 Todo 项",
    "steps": [
      "步骤1: 打开应用",
      "步骤2: 点击新建按钮",
      "步骤3: 输入标题并提交",
      "步骤4: 验证列表中出现新项"
    ],
    "passes": false
  }
]
```

**铁律：只允许修改 `passes` 字段。** 不能删除功能、修改描述或重排顺序。

### `claude-progress.txt` — 进度日志

每次 Session 结束时追加记录，帮助下一个 Session 快速了解项目状态。

### 双代理模式

| 阶段 | 代理 | 职责 |
|------|------|------|
| Session 1 | 初始化代理 | 生成 `feature_list.json`、启动脚本、项目骨架 |
| Session 2+ | 编码代理 | 每次选 1 个功能 → 实现 → 验证 → 提交 |

---

## Python Harness 详细用法

### 前置条件

| 依赖 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 运行 Harness |
| Node.js & npm | LTS | Claude Code CLI + Puppeteer |
| Claude Code CLI | latest | `npm install -g @anthropic-ai/claude-code` |
| ANTHROPIC_API_KEY | — | [获取 API Key](https://console.anthropic.com/) |

### 命令行选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--project-dir` | 项目工作目录 | `./generations/demo_project` |
| `--max-iterations` | 最大迭代次数 | 无限制 |
| `--model` | Claude 模型 | `claude-sonnet-4-5-20250929` |
| `--app-spec` | 自定义应用规格文件 | 内置 Todo 应用 |

### 编写自定义应用规格

创建一个 `.txt` 文件，描述你想构建的应用：

```text
My Application Specification
=============================

Build a [应用类型] with the following requirements.

## Technology Stack
- Frontend: [框架]
- Backend: [框架]
- Database: [数据库]

## Core Features

### 1. [功能名称]
- [具体需求]
- [具体需求]

### 2. [功能名称]
...
```

然后使用 `--app-spec` 参数指定：

```bash
python main.py --project-dir ./my-app --app-spec ./my-spec.txt
```

---

## 自定义

| 想要... | 做法 |
|---------|------|
| 构建不同的应用 | 编辑或替换 `prompts/app_spec.txt` |
| 调整功能数量 | 修改 `prompts/initializer_prompt.md` 中的 "200 features" |
| 修改允许的命令 | 编辑 `security.py` 中的 `ALLOWED_COMMANDS` |
| 修改初始化 Prompt | 编辑 `prompts/initializer_prompt.md` |
| 修改编码 Prompt | 编辑 `prompts/coding_prompt.md` |
| 适配不同 AI 助手 | 复制对应平台的配置文件到目标项目 |

---

## 项目结构

```
long-running-agents/
│
├── main.py                     # 主入口 (CLI 参数, 代理循环)
├── agent.py                    # 代理会话逻辑 (Claude SDK 交互)
├── client.py                   # SDK 客户端配置 (权限, 安全, MCP)
├── security.py                 # Bash 命令白名单验证
├── progress.py                 # 进度跟踪工具
├── prompts.py                  # Prompt 加载管理
├── requirements.txt            # Python 依赖
│
├── prompts/
│   ├── app_spec.txt            # 应用规格 (可替换)
│   ├── initializer_prompt.md   # 初始化代理 Prompt
│   └── coding_prompt.md        # 编码代理 Prompt
│
├── .github/                    # ── VSCode + Copilot ──
│   ├── copilot-instructions.md
│   └── instructions/
│       ├── init-project.instructions.md
│       ├── continue.instructions.md
│       └── progress.instructions.md
│
├── AGENTS.md                   # ── OpenAI Codex ──
│
├── .agent/                     # ── Antigravity ──
│   └── workflows/
│       ├── init-project.md
│       ├── continue.md
│       └── progress.md
│
├── CLAUDE.md                   # ── Claude Code ──
└── README.md
```

---

## 安全模型

Python Harness 采用三层纵深防御策略：

```
┌─────────────────────────────────┐
│    第 1 层: 操作系统沙箱         │  Bash 命令在隔离环境运行
├─────────────────────────────────┤
│    第 2 层: 文件系统限制         │  文件操作限制在 project_dir 内
├─────────────────────────────────┤
│    第 3 层: 命令白名单           │  security.py → ALLOWED_COMMANDS
└─────────────────────────────────┘
```

白名单命令：
- **文件查看：** `ls`, `cat`, `head`, `tail`, `wc`, `grep`, `find`
- **文件操作：** `cp`, `mkdir`, `chmod` (仅 +x)
- **Node.js：** `npm`, `npx`, `node`
- **Python：** `python`, `python3`, `pip`, `pip3`
- **版本控制：** `git`
- **进程管理：** `ps`, `lsof`, `sleep`, `pkill` (仅限开发进程)
- **Windows：** `dir`, `type`, `where`, `powershell`, `cmd`

---

## 常见问题

<details>
<summary><b>首次运行看起来卡住了？</b></summary>
正常。初始化代理正在生成大量详细测试用例，这需要较长时间。留意 <code>[工具: ...]</code> 输出确认代理在工作。
</details>

<details>
<summary><b>命令被安全钩子阻止？</b></summary>
代理尝试运行了不在白名单中的命令。如有需要，将命令添加到 <code>security.py</code> 的 <code>ALLOWED_COMMANDS</code>。
</details>

<details>
<summary><b>如何暂停和恢复？</b></summary>
按 <code>Ctrl+C</code> 暂停。重新运行相同的命令即可恢复 — 代理会从 <code>claude-progress.txt</code> 和 Git 日志中获取上下文。
</details>

<details>
<summary><b>如何在其他项目中使用工作流？</b></summary>
将对应平台的配置文件复制到你的项目中即可。详见上方 <a href="#三种-ai-助手的使用方式">三种 AI 助手的使用方式</a>。
</details>

<details>
<summary><b>三种 AI 助手的配置有什么区别？</b></summary>

<ul>
<li><b>VSCode + Copilot</b> — 使用 <code>.github/copilot-instructions.md</code> + <code>.instructions.md</code> 文件，支持 <code>applyTo</code> 自动激活</li>
<li><b>Codex</b> — 使用单个 <code>AGENTS.md</code> 文件，支持目录层级发现</li>
<li><b>Antigravity</b> — 使用 <code>.agent/workflows/</code> 目录，支持 <code>/slash-command</code> 调用</li>
</ul>
三者内容等价，只是格式适配了不同平台的发现机制。
</details>

---

## 参考

- [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview)
- [Quickstart 代码](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)
- [GitHub Copilot Custom Instructions](https://code.visualstudio.com/docs/copilot/copilot-customization)
- [OpenAI Codex AGENTS.md](https://platform.openai.com/docs/codex)
