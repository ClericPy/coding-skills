"""把 references/roles/*.md 拼成仓库根的 TEMPLATE-roles.md。

内容真源是 skills/role-factory/references/roles/ 下的六个 core 文件；
extras 在 references/roles/extended/，不参与拼接与上限。
本脚本只做拼接、写盘，并校验 core + 生成时附加行 ≤2000 字（description 上限）。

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
    "角色：总管 + 3 个职能角色（专家 / DevOps / QA）+ 两个可选（助理 / BotBuilder）。"
)


def role_length(path: Path) -> int:
    """按 UTF-16 码元计字数，和 PowerShell .Length、Openbot JS string length 同口径。"""
    return len(path.read_text(encoding="utf-8").encode("utf-16-le")) // 2


def appended_line() -> str:
    """从 flow.md §10 的 fenced block 读取附加行，保持单一真源。"""
    text = FLOW_PATH.read_text(encoding="utf-8")
    section = text.split("## 10 ", 1)[1]
    block = section.split("```", 2)[1].strip()
    if not block:
        raise ValueError("flow.md §10 的附加行为空")
    return block


def check_role_size(path: Path) -> int:
    """校验 core + 生成时附加行不超过 description 上限。"""
    length = role_length(path) + len(appended_line())
    if length > ROLE_MAX:
        raise ValueError(f"{path.name} core + 附加行 {length} 字，超过 {ROLE_MAX}")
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
    print(f"core + 附加行字数: {lengths}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
