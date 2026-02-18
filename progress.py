"""
进度跟踪 (Progress Tracking)
============================

跟踪和显示自主编码代理进度的工具函数。
"""

import json
from pathlib import Path


def count_passing_tests(project_dir: Path) -> tuple[int, int]:
    """
    统计 feature_list.json 中通过和总测试数。

    Returns:
        (passing_count, total_count)
    """
    tests_file = project_dir / "feature_list.json"

    if not tests_file.exists():
        return 0, 0

    try:
        with open(tests_file, "r", encoding="utf-8") as f:
            tests = json.load(f)

        total = len(tests)
        passing = sum(1 for test in tests if test.get("passes", False))

        return passing, total
    except (json.JSONDecodeError, IOError):
        return 0, 0


def print_session_header(session_num: int, is_initializer: bool) -> None:
    """打印格式化的会话头。"""
    session_type = "初始化代理 (INITIALIZER)" if is_initializer else "编码代理 (CODING AGENT)"

    print("\n" + "=" * 70)
    print(f"  会话 {session_num}: {session_type}")
    print("=" * 70)
    print()


def print_progress_summary(project_dir: Path) -> None:
    """打印当前进度摘要。"""
    passing, total = count_passing_tests(project_dir)

    if total > 0:
        percentage = (passing / total) * 100
        bar_len = 30
        filled = int(bar_len * passing / total)
        bar = "█" * filled + "░" * (bar_len - filled)
        print(f"\n进度: {bar} {passing}/{total} 测试通过 ({percentage:.1f}%)")
    else:
        print("\n进度: feature_list.json 尚未创建")
