"""
安全钩子 (Security Hooks)
========================

Pre-tool-use 钩子：使用白名单方式验证 bash 命令。
只有明确允许的命令才能执行，提供纵深防御。
"""

import os
import re
import shlex

# ── 命令白名单 ──────────────────────────────────────────────────────────────
# 自主编码代理所需的最小命令集

ALLOWED_COMMANDS = {
    # 文件查看
    "ls", "cat", "head", "tail", "wc", "grep", "find",
    # 文件操作 (代理主要用 SDK 工具，偶尔需要 cp/mkdir)
    "cp", "mkdir", "chmod",
    # 目录
    "pwd",
    # Node.js 开发
    "npm", "npx", "node",
    # Python 开发
    "python", "python3", "pip", "pip3",
    # 版本控制
    "git",
    # 进程管理
    "ps", "lsof", "sleep", "pkill",
    # 启动脚本
    "init.sh",
    # Windows 兼容
    "dir", "type", "where", "powershell", "cmd",
}

# 即使在白名单中也需要额外验证的命令
COMMANDS_NEEDING_EXTRA_VALIDATION = {"pkill", "chmod", "init.sh"}


def split_command_segments(command_string: str) -> list[str]:
    """
    将复合命令拆分为单独的命令段。

    处理命令链 (&&, ||, ;)，但不拆分管道 (管道是单条命令)。
    """
    # 按 && 和 || 拆分
    segments = re.split(r"\s*(?:&&|\|\|)\s*", command_string)

    # 再按分号拆分
    result = []
    for segment in segments:
        sub_segments = re.split(r"(?<![\"'])\s*;\s*(?![\"'])", segment)
        for sub in sub_segments:
            sub = sub.strip()
            if sub:
                result.append(sub)

    return result


def extract_commands(command_string: str) -> list[str]:
    """
    从 shell 命令字符串中提取命令名称。

    处理管道、命令链 (&&, ||, ;) 和子 shell。
    返回基础命令名称 (不含路径)。
    """
    commands = []

    # 按分号拆分
    segments = re.split(r"(?<![\"'])\s*;\s*(?![\"'])", command_string)

    for segment in segments:
        segment = segment.strip()
        if not segment:
            continue

        try:
            tokens = shlex.split(segment)
        except ValueError:
            # 格式错误的命令 (未闭合引号等)
            # 返回空列表以触发阻止 (安全优先)
            return []

        if not tokens:
            continue

        expect_command = True

        for token in tokens:
            # Shell 操作符表示后面跟着新命令
            if token in ("|", "||", "&&", "&"):
                expect_command = True
                continue

            # 跳过 shell 关键字
            if token in (
                "if", "then", "else", "elif", "fi",
                "for", "while", "until", "do", "done",
                "case", "esac", "in", "!", "{", "}",
            ):
                continue

            # 跳过标志/选项
            if token.startswith("-"):
                continue

            # 跳过变量赋值 (VAR=value)
            if "=" in token and not token.startswith("="):
                continue

            if expect_command:
                cmd = os.path.basename(token)
                commands.append(cmd)
                expect_command = False

    return commands


def validate_pkill_command(command_string: str) -> tuple[bool, str]:
    """验证 pkill 命令 — 只允许杀死开发相关进程。"""
    allowed_process_names = {"node", "npm", "npx", "vite", "next", "python", "python3"}

    try:
        tokens = shlex.split(command_string)
    except ValueError:
        return False, "无法解析 pkill 命令"

    if not tokens:
        return False, "空的 pkill 命令"

    args = [t for t in tokens[1:] if not t.startswith("-")]

    if not args:
        return False, "pkill 需要进程名"

    target = args[-1]
    if " " in target:
        target = target.split()[0]

    if target in allowed_process_names:
        return True, ""

    return False, f"pkill 只允许用于开发进程: {allowed_process_names}"


def validate_chmod_command(command_string: str) -> tuple[bool, str]:
    """验证 chmod 命令 — 只允许 +x (添加执行权限)。"""
    try:
        tokens = shlex.split(command_string)
    except ValueError:
        return False, "无法解析 chmod 命令"

    if not tokens or tokens[0] != "chmod":
        return False, "不是 chmod 命令"

    mode = None
    files = []

    for token in tokens[1:]:
        if token.startswith("-"):
            return False, "不允许 chmod 标志"
        elif mode is None:
            mode = token
        else:
            files.append(token)

    if mode is None:
        return False, "chmod 需要指定模式"

    if not files:
        return False, "chmod 需要至少一个文件"

    if not re.match(r"^[ugoa]*\+x$", mode):
        return False, f"chmod 只允许 +x 模式，收到: {mode}"

    return True, ""


def validate_init_script(command_string: str) -> tuple[bool, str]:
    """验证启动脚本 — 只允许 ./init.sh 或 init.ps1。"""
    try:
        tokens = shlex.split(command_string)
    except ValueError:
        return False, "无法解析启动脚本命令"

    if not tokens:
        return False, "空命令"

    script = tokens[0]

    if script in ("./init.sh", ".\\init.sh") or script.endswith("/init.sh") or script.endswith("\\init.sh"):
        return True, ""

    if script.endswith("init.ps1"):
        return True, ""

    return False, f"只允许 ./init.sh 或 init.ps1，收到: {script}"


def get_command_for_validation(cmd: str, segments: list[str]) -> str:
    """找到包含指定命令的特定命令段。"""
    for segment in segments:
        segment_commands = extract_commands(segment)
        if cmd in segment_commands:
            return segment
    return ""


async def bash_security_hook(input_data, tool_use_id=None, context=None):
    """
    Pre-tool-use 钩子：使用白名单验证 bash 命令。

    只有 ALLOWED_COMMANDS 中的命令可以执行。

    返回:
        空字典表示允许，或 {"decision": "block", "reason": "..."} 表示阻止
    """
    if input_data.get("tool_name") != "Bash":
        return {}

    command = input_data.get("tool_input", {}).get("command", "")
    if not command:
        return {}

    # 提取所有命令
    commands = extract_commands(command)

    if not commands:
        return {
            "decision": "block",
            "reason": f"无法解析命令进行安全验证: {command}",
        }

    # 拆分为段用于逐命令验证
    segments = split_command_segments(command)

    # 检查每个命令是否在白名单中
    for cmd in commands:
        if cmd not in ALLOWED_COMMANDS:
            return {
                "decision": "block",
                "reason": f"命令 '{cmd}' 不在允许的命令列表中",
            }

        # 对敏感命令进行额外验证
        if cmd in COMMANDS_NEEDING_EXTRA_VALIDATION:
            cmd_segment = get_command_for_validation(cmd, segments)
            if not cmd_segment:
                cmd_segment = command

            if cmd == "pkill":
                allowed, reason = validate_pkill_command(cmd_segment)
                if not allowed:
                    return {"decision": "block", "reason": reason}
            elif cmd == "chmod":
                allowed, reason = validate_chmod_command(cmd_segment)
                if not allowed:
                    return {"decision": "block", "reason": reason}
            elif cmd == "init.sh":
                allowed, reason = validate_init_script(cmd_segment)
                if not allowed:
                    return {"decision": "block", "reason": reason}

    return {}
