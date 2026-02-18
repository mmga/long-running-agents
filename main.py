#!/usr/bin/env python3
"""
长期运行自主编码代理 (Long-Running Autonomous Coding Agent)
==========================================================

基于 Anthropic 文章 "Effective harnesses for long-running agents" 的实现。
使用双代理模式 (初始化代理 + 编码代理) 在多个上下文窗口间构建完整应用。

用法:
    python main.py --project-dir ./my-project
    python main.py --project-dir ./my-project --max-iterations 5
    python main.py --project-dir ./my-project --app-spec ./my-spec.txt
"""

import argparse
import asyncio
import os
from pathlib import Path

from agent import run_autonomous_agent


# ── 配置 ───────────────────────────────────────────────────────────────────
DEFAULT_MODEL = "claude-sonnet-4-5-20250929"


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="🤖 长期运行自主编码代理 — 在多个上下文窗口间构建完整应用",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 全新启动项目 (使用内置 Todo 应用规格)
  python main.py --project-dir ./my-todo-app

  # 使用自定义应用规格
  python main.py --project-dir ./my-app --app-spec ./my-spec.txt

  # 使用指定模型
  python main.py --project-dir ./my-app --model claude-sonnet-4-5-20250929

  # 限制迭代次数 (适合测试)
  python main.py --project-dir ./my-app --max-iterations 3

  # 继续已有项目 (自动检测)
  python main.py --project-dir ./my-app

环境变量:
  ANTHROPIC_API_KEY    你的 Anthropic API Key (必需)
        """,
    )

    parser.add_argument(
        "--project-dir",
        type=Path,
        default=Path("./generations/demo_project"),
        help="项目工作目录 (默认: ./generations/demo_project)",
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        help="最大代理迭代次数 (默认: 无限制)",
    )

    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Claude 模型名称 (默认: {DEFAULT_MODEL})",
    )

    parser.add_argument(
        "--app-spec",
        type=str,
        default=None,
        help="自定义应用规格文件路径 (默认: 使用内置 Todo 应用示例)",
    )

    return parser.parse_args()


def main() -> None:
    """主入口。"""
    args = parse_args()

    # 检查 API Key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌ 错误: ANTHROPIC_API_KEY 环境变量未设置")
        print()
        print("获取 API Key: https://console.anthropic.com/")
        print()
        print("设置方法:")
        print("  Windows PowerShell:  $env:ANTHROPIC_API_KEY='your-api-key-here'")
        print("  Linux/macOS:         export ANTHROPIC_API_KEY='your-api-key-here'")
        return

    # 处理项目目录路径
    project_dir = args.project_dir
    if not project_dir.is_absolute():
        # 相对路径放到 generations/ 下
        if not str(project_dir).startswith("generations"):
            project_dir = Path("generations") / project_dir

    # 运行代理
    try:
        asyncio.run(
            run_autonomous_agent(
                project_dir=project_dir,
                model=args.model,
                max_iterations=args.max_iterations,
                custom_spec=args.app_spec,
            )
        )
    except KeyboardInterrupt:
        print("\n\n⏸️  已被用户中断")
        print("要继续，请重新运行相同的命令")
    except Exception as e:
        print(f"\n💥 致命错误: {e}")
        raise


if __name__ == "__main__":
    main()
