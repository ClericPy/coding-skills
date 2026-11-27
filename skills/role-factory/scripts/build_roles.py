"""把 references/roles/*.md 拼成仓库根的 TEMPLATE-roles.md。

内容真源是 skills/role-factory/references/roles/ 下的六个 core 文件；
extras 在 references/roles/extended/，不参与拼接与上限。
本脚本只做拼接、写盘，并按 description 契约（职责摘要 + 「完整规则见工作区 AGENTS.md」
指针 + 生成时附加行）拼装并校验总长 ≤2000 字（description 上限）。

六份角色文件是**自包含**的指令原文（建 Bot 时直接取这一份粘贴），所以
「只读」「不改代码」这类要求在几个角色里各写一遍是必要的，不是冗余：
抽成共享块会让按原文生成的 Bot 缺约束，而本脚本不生成 Bot 指令、补不回来。
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_DIR.parents[1]
ROLES_DIR = SKILL_DIR / "references" / "roles"
TARGET = REPO_ROOT / "TEMPLATE-roles.md"

ROLE_ORDER = ("总管", "专家", "DevOps", "QA", "助理", "BotBuilder")
ROLE_MAX = 2000
FLOW_PATH = SKILL_DIR / "references" / "flow.md"

HEADER = (
    "<!-- 本文件由 skills/role-factory/scripts/build_roles.py 生成；"
    "内容源是 skills/role-factory/references/roles/*.md，只拼 core；"
    "可选补充见 references/roles/extended/。改内容请改那里后重跑脚本。 -->"
)

PREAMBLE = (
    "角色：总管 + 助理 + BotBuilder 默认建（通用分组）；"
    "用户指明项目时追加 专家 / DevOps / QA（项目分组）。"
)

# description 的固定中段：指向工作区指令文件，规则内容本身不进 description
POINTER = "完整规则见工作区 AGENTS.md"


def utf16_length(text: str) -> int:
    """按 UTF-16 码元计字数，和 PowerShell .Length、Openbot JS string length 同口径。"""
    return len(text.encode("utf-16-le")) // 2


def role_length(path: Path) -> int:
    """core 文件本身的字数（不含附加行）。"""
    return utf16_length(path.read_text(encoding="utf-8"))


def appended_line() -> str:
    """从 flow.md §10 的 fenced block 读取附加行，保持单一真源。"""
    text = FLOW_PATH.read_text(encoding="utf-8")
    section = text.split("## 10 ", 1)[1]
    block = section.split("```", 2)[1].strip()
    if not block:
        raise ValueError("flow.md §10 的附加行为空")
    return block


def summary_of(path: Path) -> str:
    """取 core 的职责摘要：跳过标题行与空行，取首个正文行，去掉引用符与「职责：」前缀。

    摘要不另写：它就是 core 的第一句职责话，改摘要就去改 core。
    """
    for raw in path.read_text(encoding="utf-8").splitlines():
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        if text.startswith(">"):
            text = text[1:].strip()
        return text.removeprefix("职责：")
    raise ValueError(f"{path.name} 没有可作摘要的正文行")


def description_of(path: Path) -> str:
    """按契约拼 description：职责摘要 + 指针 + 附加行；来源行不进 description。"""
    return f"{summary_of(path)} {POINTER} {appended_line()}"


def check_role_size(path: Path) -> int:
    """校验拼好的 description（摘要 + 指针 + 附加行）不超过 description 上限。"""
    length = utf16_length(description_of(path))
    if length > ROLE_MAX:
        raise ValueError(f"{path.name} description {length} 字，超过 {ROLE_MAX}")
    return length


def render() -> str:
    """返回 TEMPLATE-roles.md 应有内容（不写盘，供校验脚本复用）。"""
    required = [ROLES_DIR / f"{name}.md" for name in ROLE_ORDER]
    missing = [path.name for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"缺少角色文件: {', '.join(missing)}")
    for path in required:
        check_role_size(path)
    parts = [PREAMBLE]
    parts.extend(path.read_text(encoding="utf-8").strip("\n") for path in required)
    return HEADER + "\n\n" + "\n\n".join(parts) + "\n"


def main() -> int:
    if not TARGET.is_file():
        print(
            f"未找到 {TARGET}：本脚本只重新生成已存在的文件，避免在技能安装副本里误写。",
            file=sys.stderr,
        )
        return 2
    text = render()
    TARGET.write_bytes(text.encode("utf-8"))
    lengths = " / ".join(
        f"{name} {check_role_size(ROLES_DIR / f'{name}.md')}" for name in ROLE_ORDER
    )
    print(f"已生成 {TARGET.name}: {len(text)} 字符 / {text.count(chr(10))} 行")
    print(f"description 字数（摘要 + 指针 + 附加行）: {lengths}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
