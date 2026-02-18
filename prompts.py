"""
Prompt 管理 (Prompt Loading)
============================

从 prompts 目录加载 prompt 模板的工具函数。
"""

import shutil
from pathlib import Path


PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(name: str) -> str:
    """从 prompts 目录加载 prompt 模板。"""
    prompt_path = PROMPTS_DIR / f"{name}.md"
    return prompt_path.read_text(encoding="utf-8")


def get_initializer_prompt() -> str:
    """加载初始化代理 prompt。"""
    return load_prompt("initializer_prompt")


def get_coding_prompt() -> str:
    """加载编码代理 prompt。"""
    return load_prompt("coding_prompt")


def copy_spec_to_project(project_dir: Path, custom_spec: str | None = None) -> None:
    """
    复制应用规格文件到项目目录供代理读取。

    Args:
        project_dir: 目标项目目录
        custom_spec: 自定义规格文件路径（可选，默认使用内置的）
    """
    spec_dest = project_dir / "app_spec.txt"
    if spec_dest.exists():
        print("app_spec.txt 已存在于项目目录中，跳过复制")
        return

    if custom_spec:
        spec_source = Path(custom_spec)
        if not spec_source.exists():
            raise FileNotFoundError(f"自定义规格文件不存在: {custom_spec}")
    else:
        spec_source = PROMPTS_DIR / "app_spec.txt"

    shutil.copy(spec_source, spec_dest)
    print(f"已复制 app_spec.txt 到项目目录 ({spec_source.name})")
