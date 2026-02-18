"""
Claude SDK 客户端配置 (Client Configuration)
============================================

创建和配置 Claude Agent SDK 客户端。
"""

import json
import os
from pathlib import Path

from claude_code_sdk import ClaudeCodeOptions, ClaudeSDKClient
from claude_code_sdk.types import HookMatcher

from security import bash_security_hook


# Puppeteer MCP 工具：浏览器自动化
PUPPETEER_TOOLS = [
    "mcp__puppeteer__puppeteer_navigate",
    "mcp__puppeteer__puppeteer_screenshot",
    "mcp__puppeteer__puppeteer_click",
    "mcp__puppeteer__puppeteer_fill",
    "mcp__puppeteer__puppeteer_select",
    "mcp__puppeteer__puppeteer_hover",
    "mcp__puppeteer__puppeteer_evaluate",
]

# 内置工具
BUILTIN_TOOLS = [
    "Read",
    "Write",
    "Edit",
    "Glob",
    "Grep",
    "Bash",
]


def create_client(project_dir: Path, model: str) -> ClaudeSDKClient:
    """
    创建带有多层安全措施的 Claude Agent SDK 客户端。

    安全层 (纵深防御):
    1. 沙箱 — 操作系统级 bash 命令隔离
    2. 权限 — 文件操作限制在 project_dir 内
    3. 安全钩子 — Bash 命令通过白名单验证 (见 security.py)
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY 环境变量未设置。\n"
            "请前往 https://console.anthropic.com/ 获取 API Key\n\n"
            "然后设置:\n"
            "  Windows PowerShell:  $env:ANTHROPIC_API_KEY='your-key'\n"
            "  Linux/macOS:         export ANTHROPIC_API_KEY='your-key'"
        )

    # 安全设置
    security_settings = {
        "sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True},
        "permissions": {
            "defaultMode": "acceptEdits",
            "allow": [
                "Read(./**)",
                "Write(./**)",
                "Edit(./**)",
                "Glob(./**)",
                "Grep(./**)",
                "Bash(*)",
                *PUPPETEER_TOOLS,
            ],
        },
    }

    # 确保项目目录存在
    project_dir.mkdir(parents=True, exist_ok=True)

    # 写入安全设置文件
    settings_file = project_dir / ".claude_settings.json"
    with open(settings_file, "w", encoding="utf-8") as f:
        json.dump(security_settings, f, indent=2)

    print(f"安全设置已写入 {settings_file}")
    print(f"   - 沙箱已启用 (操作系统级隔离)")
    print(f"   - 文件系统限制在: {project_dir.resolve()}")
    print(f"   - Bash 命令限制为白名单 (见 security.py)")
    print(f"   - MCP 服务器: puppeteer (浏览器自动化)")
    print()

    return ClaudeSDKClient(
        options=ClaudeCodeOptions(
            model=model,
            system_prompt="You are an expert full-stack developer building a production-quality web application.",
            allowed_tools=[
                *BUILTIN_TOOLS,
                *PUPPETEER_TOOLS,
            ],
            mcp_servers={
                "puppeteer": {"command": "npx", "args": ["puppeteer-mcp-server"]}
            },
            hooks={
                "PreToolUse": [
                    HookMatcher(matcher="Bash", hooks=[bash_security_hook]),
                ],
            },
            max_turns=1000,
            cwd=str(project_dir.resolve()),
            settings=str(settings_file.resolve()),
        )
    )
