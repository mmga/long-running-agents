"""
代理会话逻辑 (Agent Session Logic)
===================================

自主编码会话的核心代理交互函数。
"""

import asyncio
from pathlib import Path
from typing import Optional

from claude_code_sdk import ClaudeSDKClient

from client import create_client
from progress import print_session_header, print_progress_summary, count_passing_tests
from prompts import get_initializer_prompt, get_coding_prompt, copy_spec_to_project


# ── 配置 ───────────────────────────────────────────────────────────────────
AUTO_CONTINUE_DELAY_SECONDS = 3


async def run_agent_session(
    client: ClaudeSDKClient,
    message: str,
    project_dir: Path,
) -> tuple[str, str]:
    """
    运行单个代理会话。

    Returns:
        (status, response_text)
        status: "continue" 表示代理应继续工作，"error" 表示发生错误
    """
    print("正在发送 prompt 到 Claude Agent SDK...\n")

    try:
        await client.query(message)

        response_text = ""
        async for msg in client.receive_response():
            msg_type = type(msg).__name__

            if msg_type == "AssistantMessage" and hasattr(msg, "content"):
                for block in msg.content:
                    block_type = type(block).__name__

                    if block_type == "TextBlock" and hasattr(block, "text"):
                        response_text += block.text
                        print(block.text, end="", flush=True)
                    elif block_type == "ToolUseBlock" and hasattr(block, "name"):
                        print(f"\n[工具: {block.name}]", flush=True)
                        if hasattr(block, "input"):
                            input_str = str(block.input)
                            if len(input_str) > 200:
                                print(f"   输入: {input_str[:200]}...", flush=True)
                            else:
                                print(f"   输入: {input_str}", flush=True)

            elif msg_type == "UserMessage" and hasattr(msg, "content"):
                for block in msg.content:
                    block_type = type(block).__name__

                    if block_type == "ToolResultBlock":
                        result_content = getattr(block, "content", "")
                        is_error = getattr(block, "is_error", False)

                        if "blocked" in str(result_content).lower():
                            print(f"   [已阻止] {result_content}", flush=True)
                        elif is_error:
                            error_str = str(result_content)[:500]
                            print(f"   [错误] {error_str}", flush=True)
                        else:
                            print("   [完成]", flush=True)

        print("\n" + "-" * 70 + "\n")
        return "continue", response_text

    except Exception as e:
        print(f"代理会话出错: {e}")
        return "error", str(e)


async def run_autonomous_agent(
    project_dir: Path,
    model: str,
    max_iterations: Optional[int] = None,
    custom_spec: Optional[str] = None,
) -> None:
    """
    运行自主代理主循环。

    Args:
        project_dir: 项目目录
        model: Claude 模型名称
        max_iterations: 最大迭代次数 (None 表示无限)
        custom_spec: 自定义应用规格文件路径
    """
    print("\n" + "=" * 70)
    print("  🤖 长期运行自主编码代理")
    print("=" * 70)
    print(f"\n项目目录: {project_dir}")
    print(f"模型: {model}")
    if max_iterations:
        print(f"最大迭代次数: {max_iterations}")
    else:
        print("最大迭代次数: 无限制 (将持续运行直到完成)")
    print()

    # 创建项目目录
    project_dir.mkdir(parents=True, exist_ok=True)

    # 检查是全新启动还是继续
    tests_file = project_dir / "feature_list.json"
    is_first_run = not tests_file.exists()

    if is_first_run:
        print("🆕 全新启动 — 将使用初始化代理")
        print()
        print("=" * 70)
        print("  ⏳ 注意: 首次会话需要 10-20+ 分钟!")
        print("  代理正在生成 200 个详细测试用例。")
        print("  可能看起来像卡住了 — 它正在工作。留意 [工具: ...] 输出。")
        print("=" * 70)
        print()
        # 复制应用规格到项目目录
        copy_spec_to_project(project_dir, custom_spec)
    else:
        print("🔄 继续已有项目")
        print_progress_summary(project_dir)

    # 主循环
    iteration = 0

    while True:
        iteration += 1

        # 检查最大迭代次数
        if max_iterations and iteration > max_iterations:
            print(f"\n已达到最大迭代次数 ({max_iterations})")
            print("要继续，请在不带 --max-iterations 的情况下重新运行")
            break

        # 打印会话头
        print_session_header(iteration, is_first_run)

        # 创建客户端 (全新上下文)
        client = create_client(project_dir, model)

        # 根据会话类型选择 prompt
        if is_first_run:
            prompt = get_initializer_prompt()
            is_first_run = False  # 只使用初始化代理一次
        else:
            prompt = get_coding_prompt()

        # 运行会话
        async with client:
            status, response = await run_agent_session(client, prompt, project_dir)

        # 处理状态
        if status == "continue":
            # 检查是否所有测试都通过了
            passing, total = count_passing_tests(project_dir)
            if total > 0 and passing == total:
                print("\n🎉 所有测试已通过! 项目完成!")
                break

            print(f"\n代理将在 {AUTO_CONTINUE_DELAY_SECONDS}s 后自动继续...")
            print_progress_summary(project_dir)
            await asyncio.sleep(AUTO_CONTINUE_DELAY_SECONDS)

        elif status == "error":
            print("\n⚠️  会话遇到错误")
            print("将用全新会话重试...")
            await asyncio.sleep(AUTO_CONTINUE_DELAY_SECONDS)

        # 会话间延迟
        if max_iterations is None or iteration < max_iterations:
            print("\n准备下一个会话...\n")
            await asyncio.sleep(1)

    # 最终总结
    print("\n" + "=" * 70)
    print("  ✅ 会话结束")
    print("=" * 70)
    print(f"\n项目目录: {project_dir}")
    print_progress_summary(project_dir)

    print("\n" + "-" * 70)
    print("  运行生成的应用:")
    print("-" * 70)
    print(f"\n  cd {project_dir.resolve()}")
    print("  ./init.sh           # 运行启动脚本 (Linux/macOS)")
    print("  .\\init.ps1          # 运行启动脚本 (Windows)")
    print("  # 或者手动:")
    print("  npm install && npm run dev")
    print("\n  然后打开 http://localhost:3000 (或查看启动脚本中的 URL)")
    print("-" * 70)
    print("\n完成! 🎉")
