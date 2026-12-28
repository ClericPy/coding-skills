#!/usr/bin/env python
"""coding-skills 仓库自检。

先打印技能清单（技能 → frontmatter name → 调用方式），再检查仓库结构、
frontmatter 规范与 README 索引一致性。

检查仅覆盖“机械事实”，不强制调用方式 —— 手动与自动都是合法选择。

退出码：
    0  没有 error（--strict 下也没有 warning）
    1  存在 error，或 --strict 下存在 warning
"""

from __future__ import annotations

import argparse
import importlib.util
import io
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIRNAME = "skills"
SKILL_FILENAME = "SKILL.md"
README_NAME = "README.md"
ROLES_TEMPLATE_NAME = "TEMPLATE-roles.md"
ROLES_SKILL_DIRNAME = "role-factory"
TEMPLATE_AGENTS_NAME = "TEMPLATE-AGENTS.md"
INSTALL_SKILL_DIRNAME = "install-toolchain"
# B5 把第 8 步正文搬到 references/skills.md；inventory 只核对这一处单一真源
INSTALL_INVENTORY_REF = "references/skills.md"

MANUAL_FIELD = "disable-model-invocation"
LICENSE_FIELD = "license"
VERSION_FIELD = "metadata.version"

# 该字段只认 true / false：其他拼写（yes / on / 1）在不同 harness 上解析结果可能不一致
INVOCATION_VALUES: frozenset[str] = frozenset({"true", "false"})

# 开放标准字段 + Claude Code 扩展字段；表外的顶层字段一律视为拼写错误（license 单列警告）
KNOWN_FIELDS: frozenset[str] = frozenset(
    {
        "name",
        "description",
        "compatibility",
        "metadata",
        "allowed-tools",
        "argument-hint",
        MANUAL_FIELD,
    }
)

NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_MAX_LENGTH = 64
DESCRIPTION_MAX_LENGTH = 1024
COMPATIBILITY_MAX_LENGTH = 500
# 有长度上限、必须写成单行引号串的字段；块标量报错只对它们提「加引号」
LENGTH_CHECKED_FIELDS: tuple[str, ...] = ("name", "description", "compatibility")
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")
BODY_MAX_LINES = 500
# 中文正文的字节密度约为英文两倍，行数相同不代表加载成本相同；24,000 是经验参考值（非硬上限）
BODY_MAX_BYTES = 24_000
# 技能目录会随安装整包分发：可执行测试与场景文件一律不进去，人读的 TEST.md 不受限。
# 缓存目录（__pycache__ / .pytest_cache）不在此列：本机跑测试就会生成，且安装 CLI 不会带上它们，
# 拦在这里只会让「先跑测试再自检」必然变红。
TEST_ARTIFACT_FILES = ("test_*.py", "*_test.py", "conftest.py", "test_scenarios.yaml")
INDEX_PATTERN = re.compile(r"\./skills/([^/)\s]+)/SKILL\.md")
NUMBERED_ITEM_PATTERN = re.compile(r"^(\d+)\.\s")
# SKILL.md 里引用自带文件的两种写法（反引号与 markdown 链接），目标必须真实存在；
# 含 `<...>` 的是模板占位符、`#` 之后是锚点、`./` 是等价前缀，判定前统一归一化
POINTER_PATTERN = re.compile(
    r"`((?:\./)?(?:references|scripts)/[^`\s]+)`"
    r"|\]\(((?:\./)?(?:references|scripts)/[^)\s]+)\)"
)
BLOCK_SCALAR_MARKS = (">", "|")

# B0 D6 / B2 P2-2 的机械检查（B3 落地）：模板自包含、活跃文档不反向引 AGENTS 规则、技能清单对账
TEMPLATE_FORBIDDEN_REFERENCES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"按需读\s*Skill"), "按需读 Skill"),
    (re.compile(r"output-style"), "output-style（已删除的输出风格文件）"),
)
AGENTS_RULE_PATTERN = re.compile(r"AGENTS(?:\.md)?\s*§\s*\d+(?:\.\d+)?")
TEMPLATE_AGENTS_RULE_PATTERN = re.compile(r"TEMPLATE-AGENTS\.md[^\n]*§\s*\d+(?:\.\d+)?")
# 只认回引已删除文件的可读路径形式；B4 TEST 第 23 条「`output-style.md` 不存在」是
# 否定断言（B4 已落盘、B3 不改其业务文案），不属于指针回归，不能误杀。
OUTPUT_STYLE_REFERENCE_PATTERN = re.compile(r"references/output-style")
README_INVENTORY_PATTERN = re.compile(r"除本仓库\s*(\d+)\s*个技能外")
INSTALL_INVENTORY_PATTERN = re.compile(r"含\s*(\d+)\s*个技能[：:]([^。\n]+)")
BACKTICK_NAME_PATTERN = re.compile(r"`([^`]+)`")
INSTALL_SECTION_PREFIX = "## 第 8 步"

# 行尾：工作区统一 LF，只有 Windows 脚本保留 CRLF（cmd 解析硬要求）
CRLF_ALLOWED_SUFFIXES = (".bat", ".cmd", ".ps1")
GIT = shutil.which("git") or ""
LINE_ENDING_SAMPLE = 10

ERROR = "error"
WARNING = "warning"

MANUAL_LABEL = "仅手动"
POINTED_LABEL = "点名唤醒"
AUTO_LABEL = "可自动触发"


@dataclass(frozen=True)
class Skill:
    """一个技能的解析结果。"""

    directory: str
    path: Path
    name: str | None
    description: str | None
    manual_only: bool
    manual_value: str | None
    body_lines: int
    body_bytes: int
    compatibility: str | None
    version: str | None
    unexpected_fields: tuple[str, ...]
    has_license: bool
    text: str
    manual_present: bool
    block_scalars: tuple[str, ...]


@dataclass(frozen=True)
class Problem:
    """一条检查结果。"""

    severity: str
    message: str


def strip_quotes(value: str) -> tuple[str, bool]:
    """取出字段值，返回 `(值, 原始值是否被成对引号包住)`。

    整段就是注释时返回空串——否则 `parent` 会被清空（子键丢失），
    或让只有注释的 description 通过非空校验。
    """
    if value.startswith("#"):
        return "", False
    if len(value) >= 2 and value[0] in "\"'" and value[0] in value[1:]:
        return value[1 : value.index(value[0], 1)], True
    return value.split(" #", 1)[0].rstrip(), False


def parse_top_level(
    line: str, fields: dict[str, str], block_scalars: set[str]
) -> str | None:
    """解析一行顶格字段；值为空时返回它作为子键父层级的键名。

    裸块标量（未加引号、以 `>` 或 `|` 开头）在这里**当场**记入集合，不靠事后
    推测：同一字段重复出现时，无论先后顺序，只要有一处是裸块标量就留下记录。
    """
    key, separator, value = line.partition(":")
    if not separator:
        return None
    field = key.strip()
    cleaned, was_quoted = strip_quotes(value.strip())
    fields[field] = cleaned
    if not was_quoted and cleaned[:1] in BLOCK_SCALAR_MARKS:
        block_scalars.add(field)
    return field if not cleaned else None


def parse_child(line: str, fields: dict[str, str], parent: str) -> None:
    """解析一行缩进子键，写成 `parent.key`。"""
    key, separator, value = line.strip().partition(":")
    if separator:
        cleaned, _ = strip_quotes(value.strip())
        fields[f"{parent}.{key.strip()}"] = cleaned


def parse_frontmatter(text: str) -> tuple[dict[str, str], frozenset[str]] | None:
    """解析文件首个 `---` 块，止于下一个 `---`。

    顶格行收作顶层字段；紧跟其后的缩进行收作该字段的子键（`metadata.version`
    这类，写成 `metadata.version`），用于校验版本号。整行 `#` 注释与行尾注释都
    会丢掉。返回值第二项是「出现过裸块标量」的顶层字段集合：块标量只可能在未
    加引号的值上，且任一处出现即算（重复定义时后一处合法也救不回来）。

    这里仍是手写单行解析，不是 YAML：`description: >-` 这类块标量会被原样读成
    字面量 `">-"`，由 check_fields 单独拦下。
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    block_scalars: set[str] = set()
    parent: str | None = None
    for line in lines[1:]:
        if line.strip() == "---":
            return fields, frozenset(block_scalars)
        if not line or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            if parent is not None:
                parse_child(line, fields, parent)
            continue
        parent = parse_top_level(line, fields, block_scalars)
    return None


def body_line_count(text: str) -> int:
    """返回 frontmatter 之后正文的行数；没有 frontmatter 时返回全文行数。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return len(lines)
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return len(lines) - index - 1
    return len(lines)


def body_byte_count(text: str) -> int:
    """返回 frontmatter 之后正文的 UTF-8 字节数；没有 frontmatter 时返回全文。"""
    parts = text.split("---", 2)
    if len(parts) == 3 and not parts[0].strip():
        return len(parts[2].encode("utf-8"))
    return len(text.encode("utf-8"))


def load_skill(path: Path) -> Skill:
    """读取一个 SKILL.md 并解析出基本信息。"""
    text = path.read_text(encoding="utf-8-sig")
    parsed = parse_frontmatter(text)
    fields, block_scalars = parsed if parsed is not None else ({}, frozenset())
    manual_present = MANUAL_FIELD in fields
    manual_value = fields.get(MANUAL_FIELD) or None
    unexpected = tuple(
        sorted(
            key
            for key in fields
            if "." not in key and key not in KNOWN_FIELDS and key != LICENSE_FIELD
        )
    )
    return Skill(
        directory=path.parent.name,
        path=path,
        name=fields.get("name") or None,
        description=fields.get("description") or None,
        manual_only=manual_value is not None and manual_value.lower() == "true",
        manual_value=manual_value,
        body_lines=body_line_count(text),
        body_bytes=body_byte_count(text),
        compatibility=fields.get("compatibility") or None,
        version=fields.get(VERSION_FIELD) or None,
        unexpected_fields=unexpected,
        has_license=LICENSE_FIELD in fields,
        text=text,
        manual_present=manual_present,
        block_scalars=tuple(sorted(block_scalars)),
    )


def collect_skills(skills_root: Path) -> tuple[list[Skill], list[Problem]]:
    """收集 skills/ 下的技能，同时报告结构性错误。"""
    problems: list[Problem] = []
    skills: list[Skill] = []
    for entry in sorted(skills_root.iterdir()):
        if not entry.is_dir():
            continue
        if entry.name.startswith((".", "_")):
            problems.append(
                Problem(
                    ERROR,
                    f"{SKILLS_DIRNAME}/{entry.name}/: 目录名不得以 . 或 _ 开头（会被 CLI 当作技能扫描）",
                )
            )
            continue
        skill_file = entry / SKILL_FILENAME
        if not skill_file.is_file():
            problems.append(
                Problem(ERROR, f"{SKILLS_DIRNAME}/{entry.name}/: 缺少 {SKILL_FILENAME}")
            )
            continue
        skills.append(load_skill(skill_file))
    return skills, problems


def check_layout(repo_root: Path, skills_root: Path) -> list[Problem]:
    """检查根目录遮蔽与嵌套层级。"""
    problems: list[Problem] = []
    if (repo_root / SKILL_FILENAME).is_file():
        problems.append(
            Problem(ERROR, f"根目录存在 {SKILL_FILENAME}：会遮蔽全部子技能，必须删除")
        )
    for found in sorted(skills_root.rglob(SKILL_FILENAME)):
        relative = found.relative_to(skills_root)
        if len(relative.parts) - 1 > 1:
            problems.append(
                Problem(
                    ERROR,
                    f"{found.relative_to(repo_root).as_posix()}: 技能必须平铺在 {SKILLS_DIRNAME}/<name>/ 下",
                )
            )
    return problems


def check_identity(skill: Skill) -> list[Problem]:
    """name 与 description 的必填、格式与长度。"""
    problems: list[Problem] = []
    label = f"{SKILLS_DIRNAME}/{skill.directory}/{SKILL_FILENAME}"
    if skill.name is None:
        problems.append(Problem(ERROR, f"{label}: frontmatter 缺少 name"))
    else:
        if skill.name != skill.directory:
            problems.append(
                Problem(ERROR, f"{label}: name（{skill.name}）必须与目录名一致")
            )
        if not NAME_PATTERN.match(skill.name) or len(skill.name) > NAME_MAX_LENGTH:
            problems.append(
                Problem(
                    ERROR,
                    f"{label}: name 必须是 kebab-case 且不超过 {NAME_MAX_LENGTH} 字符",
                )
            )

    if not skill.description:
        problems.append(Problem(ERROR, f"{label}: frontmatter 缺少非空 description"))
    elif len(skill.description) > DESCRIPTION_MAX_LENGTH:
        problems.append(
            Problem(
                ERROR,
                f"{label}: description 长度 {len(skill.description)} 超过 {DESCRIPTION_MAX_LENGTH} 字符",
            )
        )
    return problems


def check_invocation(skill: Skill) -> list[Problem]:
    """disable-model-invocation 的存在性与取值语义。"""
    if not skill.manual_present:
        return []
    label = f"{SKILLS_DIRNAME}/{skill.directory}/{SKILL_FILENAME}"
    if not skill.manual_value:
        return [
            Problem(
                WARNING,
                f"{label}: {MANUAL_FIELD} 是空值，无法判定语义，将被当成「可自动触发」；"
                "请显式写 true（仅手动）或 false（可自动触发，可再限定为点名唤醒）",
            )
        ]
    if skill.manual_value.lower() in INVOCATION_VALUES:
        return []
    return [
        Problem(
            WARNING,
            f"{label}: {MANUAL_FIELD} 取值 {skill.manual_value!r} 语义不确定，请写成 true 或 false"
            "（yes / on / 1 等写法在不同 harness 上可能被解析成相反的结果）",
        )
    ]


def block_scalar_hint(field: str) -> str:
    """块标量报错的补充说明：只有做长度校验的自由文本字段才提「加引号」。"""
    if field in LENGTH_CHECKED_FIELDS:
        return "；多行写法会绕过长度校验，加引号写成单行字符串即可通过"
    return "；该字段不是自由文本，按映射或清单写成单行"


def check_fields(skill: Skill) -> list[Problem]:
    """compatibility、license、未知字段与 metadata.version 的规范。"""
    problems: list[Problem] = []
    label = f"{SKILLS_DIRNAME}/{skill.directory}/{SKILL_FILENAME}"
    problems.extend(
        Problem(
            ERROR,
            f"{label}: {field} 疑似 YAML 块标量（值以 > 或 | 开头），"
            "本仓库只支持单行写法" + block_scalar_hint(field),
        )
        for field in skill.block_scalars
    )

    if (
        skill.compatibility is not None
        and len(skill.compatibility) > COMPATIBILITY_MAX_LENGTH
    ):
        problems.append(
            Problem(
                ERROR,
                f"{label}: compatibility 长度 {len(skill.compatibility)} 超过 {COMPATIBILITY_MAX_LENGTH} 字符",
            )
        )

    if skill.has_license:
        problems.append(
            Problem(
                WARNING,
                f"{label}: 不要写 {LICENSE_FIELD} 字段——由根 LICENSE（MIT）统一兜底",
            )
        )

    problems.extend(
        Problem(
            WARNING,
            f"{label}: 未识别的 frontmatter 字段 {field_name!r}，疑似拼写错误"
            "（拼错的 disable-model-invocation 会被静默当成「可自动触发」）",
        )
        for field_name in skill.unexpected_fields
    )

    if skill.version is None:
        problems.append(
            Problem(
                WARNING,
                f'{label}: 缺少 {VERSION_FIELD}，建议从 "1.0.0" 起并随改动递增',
            )
        )
    elif not VERSION_PATTERN.match(skill.version):
        problems.append(
            Problem(
                ERROR,
                f"{label}: {VERSION_FIELD} 必须写成 X.Y.Z（实际 {skill.version!r}）",
            )
        )
    return problems


def check_body(skill: Skill) -> list[Problem]:
    """正文行数与字节数的参考上限（warning，不是硬失败）。"""
    problems: list[Problem] = []
    label = f"{SKILLS_DIRNAME}/{skill.directory}/{SKILL_FILENAME}"
    if skill.body_lines > BODY_MAX_LINES:
        problems.append(
            Problem(
                WARNING,
                f"{label}: 正文 {skill.body_lines} 行超过 {BODY_MAX_LINES} 行，考虑拆到 references/",
            )
        )
    if skill.body_bytes > BODY_MAX_BYTES:
        problems.append(
            Problem(
                WARNING,
                f"{label}: 正文约 {skill.body_bytes} 字节超过参考值 {BODY_MAX_BYTES}；"
                "中文按字节算密度更高，先判断是否该把细节下沉到 references/",
            )
        )
    return problems


def _walk_files(repo_root: Path) -> list[Path]:
    """没有 git（或不在仓库里）时的兜底：遍历目录，跳过 .git 与缓存目录。"""
    return sorted(
        path
        for path in repo_root.rglob("*")
        if path.is_file()
        and ".git" not in path.parts
        and "__pycache__" not in path.parts
    )


def tracked_files(repo_root: Path) -> list[Path]:
    """列出应检查的文件：优先用 git 跟踪清单，不在 git 仓库里时退回遍历目录。

    测试会把仓库输入拷到临时目录（没有 .git）跑校验，这个时候只看真实文件就够。
    """
    if not GIT:
        return _walk_files(repo_root)
    try:
        # 固定 argv + 已解析的绝对路径，没有任何外部输入参与，S603 在此属误报
        completed = subprocess.run(  # noqa: S603
            [GIT, "-C", str(repo_root), "ls-files", "-z"],
            capture_output=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return _walk_files(repo_root)
    names = completed.stdout.decode("utf-8", "replace").split("\0")
    return [repo_root / name for name in names if name]


def fix_line_endings(repo_root: Path) -> list[str]:
    """就地修行尾：把含 CR 的跟踪文本文件规范成 LF，返回被改的文件（相对路径）。

    规范是「先 `\r\n` → `\n`，再孤立的 `\r` → `\n`」，只动行尾字节、不改内容；
    `.bat` / `.cmd` / `.ps1` 与含 NUL 的二进制一律跳过。这个函数是门禁报错的替代动作：
    与其让读文案的人去试一条在本机可能无效的命令，不如让脚本自己修。
    """
    fixed: list[str] = []
    for path in tracked_files(repo_root):
        if path.suffix.lower() in CRLF_ALLOWED_SUFFIXES:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in data:
            continue
        normalised = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        if normalised == data:
            continue
        try:
            path.write_bytes(normalised)
        except OSError:
            continue
        try:
            fixed.append(path.relative_to(repo_root).as_posix())
        except ValueError:
            fixed.append(str(path))
    return fixed


def check_line_endings(repo_root: Path) -> list[Problem]:
    """工作区文本文件必须是 LF。

    只查工作区字节，不查 index：本仓 index 早就是 LF，一个 CRLF 工作区文件会让
    `diff -r` 与安装副本出现假差异，盖住真正的内容差异。`git add --renormalize`
    对这种情况无效（index 无需修正），正确做法是按 attributes 重写工作区。
    """
    offenders: list[str] = []
    for path in tracked_files(repo_root):
        if path.suffix.lower() in CRLF_ALLOWED_SUFFIXES:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in data or b"\r" not in data:
            continue
        try:
            offenders.append(path.relative_to(repo_root).as_posix())
        except ValueError:
            offenders.append(str(path))
    if not offenders:
        return []
    shown = "、".join(offenders[:LINE_ENDING_SAMPLE])
    rest = "" if len(offenders) <= LINE_ENDING_SAMPLE else f" 等 {len(offenders)} 个"
    return [
        Problem(
            ERROR,
            f"工作区行尾必须是 LF：{len(offenders)} 个文件含 CR（{shown}{rest}）；"
            "只有 .bat / .cmd / .ps1 允许 CRLF。在本仓自检里就地修："
            "`uv run --no-project scripts/validate.py --fix-eol`",
        )
    ]


def check_skill_payload(skills_root: Path) -> list[Problem]:
    """技能目录整包分发：不得混入可执行测试与场景文件；人读的 TEST.md 允许。"""
    return [
        Problem(
            ERROR,
            f"{found.as_posix()}: 技能目录会整包分发，可执行测试必须放仓库根 tests/；"
            "人读的 TEST.md 断言清单不受限",
        )
        for pattern in TEST_ARTIFACT_FILES
        for found in sorted(skills_root.rglob(pattern))
    ]


def check_test_numbering(skills_root: Path) -> list[Problem]:
    """人读 TEST.md 的编号必须从 1 连续且不重复。"""
    problems: list[Problem] = []
    for test in sorted(skills_root.glob("*/TEST.md")):
        numbers = [
            int(match.group(1))
            for line in test.read_text(encoding="utf-8").splitlines()
            if (match := NUMBERED_ITEM_PATTERN.match(line))
        ]
        if numbers != list(range(1, len(numbers) + 1)):
            problems.append(
                Problem(
                    ERROR,
                    f"{test.relative_to(REPO_ROOT).as_posix()}: 编号必须从 1 连续，当前 {numbers}",
                )
            )
    return problems


def _skill_name_pattern(name: str) -> re.Pattern[str]:
    """活跃技能名的整词模式：`code-review-expert` 这类带连字符的名字也算一个词。"""
    return re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])", re.IGNORECASE)


def check_template_self_contained(
    repo_root: Path, skills: list[Skill]
) -> list[Problem]:
    """TEMPLATE-AGENTS.md 必须自包含：不得出现活跃技能名、已删除的 output-style 或「按需读 Skill」。

    只禁这些外部引用；`skill` / `skills` 字样、`npx skills add/update` 等工具名、内部 § 自指、
    `AGENTS.md` 约定对象与 `~/.agents/skills/**` 路径照旧允许，不扩大清理。
    """
    template = repo_root / TEMPLATE_AGENTS_NAME
    if not template.is_file():
        return [Problem(ERROR, f"缺少 {TEMPLATE_AGENTS_NAME}，无法核对模板自包含")]
    names = sorted({skill.directory for skill in skills})
    problems: list[Problem] = []
    for number, line in enumerate(
        template.read_text(encoding="utf-8").splitlines(), start=1
    ):
        problems.extend(
            Problem(
                ERROR,
                f"{TEMPLATE_AGENTS_NAME}:{number}: 出现活跃技能名 {name}；"
                "模板必须自包含，不得引用技能",
            )
            for name in names
            if _skill_name_pattern(name).search(line)
        )
        problems.extend(
            Problem(
                ERROR,
                f"{TEMPLATE_AGENTS_NAME}:{number}: 出现外部 / 失效引用 {label}；"
                "模板必须自包含",
            )
            for pattern, label in TEMPLATE_FORBIDDEN_REFERENCES
            if pattern.search(line)
        )
    return problems


def check_agent_rule_references(repo_root: Path) -> list[Problem]:
    """活跃 skill 文档与 TEMPLATE-roles.md 不得把 AGENTS 规则当来源，也不得回引已删除的 output-style。

    只按规则引用语义匹配（`AGENTS §N`、`TEMPLATE-AGENTS.md … §N`）；不做文件级白名单，
    工作区 `AGENTS.md` 交付指针、`TEMPLATE-AGENTS.md` 模板 / 审查对象说明照旧放行。
    """
    targets = sorted((repo_root / SKILLS_DIRNAME).rglob("*.md"))
    roles = repo_root / ROLES_TEMPLATE_NAME
    if roles.is_file():
        targets.append(roles)
    problems: list[Problem] = []
    for target in targets:
        relative = target.relative_to(repo_root).as_posix()
        for number, line in enumerate(
            target.read_text(encoding="utf-8").splitlines(), start=1
        ):
            for pattern, label in (
                (AGENTS_RULE_PATTERN, "AGENTS 规则引用（AGENTS §N）"),
                (
                    TEMPLATE_AGENTS_RULE_PATTERN,
                    "AGENTS 规则引用（TEMPLATE-AGENTS.md … §N）",
                ),
                (OUTPUT_STYLE_REFERENCE_PATTERN, "已删除的 output-style 引用"),
            ):
                match = pattern.search(line)
                if match is not None:
                    problems.append(
                        Problem(
                            ERROR,
                            f"{relative}:{number}: 出现{label}: {match.group(0)}"
                            "（技能与 AGENTS 互不引用）",
                        )
                    )
    return problems


def _readme_inventory_problems(repo_root: Path, skill_count: int) -> list[Problem]:
    """README 的「除本仓库 N 个技能外」须恰有一处且 N 等于磁盘技能数。"""
    readme = repo_root / README_NAME
    if not readme.is_file():
        return [Problem(ERROR, f"缺少 {README_NAME}，无法核对技能数量")]
    found = README_INVENTORY_PATTERN.findall(readme.read_text(encoding="utf-8-sig"))
    if len(found) != 1:
        return [
            Problem(
                ERROR,
                f"{README_NAME}: 需恰有一处「除本仓库 N 个技能外」，实际 {len(found)} 处",
            )
        ]
    if int(found[0]) != skill_count:
        return [
            Problem(
                ERROR,
                f"{README_NAME}: 「除本仓库 {found[0]} 个技能外」与磁盘技能数 "
                f"{skill_count} 不一致",
            )
        ]
    return []


def _install_inventory_section(install_reference: Path) -> list[str] | None:
    """取 install-toolchain references/skills.md 的「## 第 8 步」小节行；找不到小节返回 None。"""
    section: list[str] = []
    in_section = False
    heading_found = False
    for line in install_reference.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_section = line.startswith(INSTALL_SECTION_PREFIX)
            heading_found = heading_found or in_section
            continue
        if in_section:
            section.append(line)
    return section if heading_found else None


def _inventory_name_problems(
    label: str, names: list[str], on_disk: set[str]
) -> list[Problem]:
    """第 8 步清单的名字集合必须与磁盘技能集合一致，且不重复。"""
    problems: list[Problem] = []
    if len(names) != len(set(names)):
        problems.append(Problem(ERROR, f"{label}: 第 8 步技能清单有重复项: {names}"))
    missing = sorted(on_disk - set(names))
    extra = sorted(set(names) - on_disk)
    if missing:
        problems.append(
            Problem(ERROR, f"{label}: 第 8 步技能清单漏了: {', '.join(missing)}")
        )
    if extra:
        problems.append(
            Problem(ERROR, f"{label}: 第 8 步技能清单多出: {', '.join(extra)}")
        )
    return problems


def _install_inventory_problems(
    install_reference: Path, on_disk: set[str], skill_count: int
) -> list[Problem]:
    """install-toolchain references/skills.md 第 8 步「含 N 个技能：…」的数字与名单必须同磁盘一致。"""
    label = f"{SKILLS_DIRNAME}/{INSTALL_SKILL_DIRNAME}/{INSTALL_INVENTORY_REF}"
    if not install_reference.is_file():
        return [Problem(ERROR, f"缺少 {label}，无法核对第 8 步技能清单")]
    section = _install_inventory_section(install_reference)
    if section is None:
        return [
            Problem(
                ERROR,
                f"{label}: 找不到「{INSTALL_SECTION_PREFIX}」小节，无法核对技能清单",
            )
        ]
    matches = INSTALL_INVENTORY_PATTERN.findall("\n".join(section))
    if len(matches) != 1:
        return [
            Problem(
                ERROR,
                f"{label}: 第 8 步需恰有一句「含 N 个技能：…」，实际 {len(matches)} 处",
            )
        ]
    declared_text, names_text = matches[0]
    declared = int(declared_text)
    names = BACKTICK_NAME_PATTERN.findall(names_text)
    problems = _inventory_name_problems(label, names, on_disk)
    if declared != len(names) or declared != skill_count:
        problems.append(
            Problem(
                ERROR,
                f"{label}: 第 8 步「含 {declared} 个技能」与清单 {len(names)} 个 / "
                f"磁盘 {skill_count} 个不一致",
            )
        )
    return problems


def check_skill_inventory(repo_root: Path, skills: list[Skill]) -> list[Problem]:
    """README 总数句与 install-toolchain references/skills.md 第 8 步技能清单必须与磁盘技能集合一致。

    README 表 ↔ 磁盘的双向索引仍由 check_readme_index 负责，这里只核对数量句与清单名。
    只取指定句 / references/skills.md 的第 8 步小节，不把「其余 7 个技能」这类正确派生当成总数。
    """
    on_disk = {skill.directory for skill in skills}
    problems = _readme_inventory_problems(repo_root, len(skills))
    install_reference = (
        repo_root / SKILLS_DIRNAME / INSTALL_SKILL_DIRNAME / INSTALL_INVENTORY_REF
    )
    problems.extend(
        _install_inventory_problems(install_reference, on_disk, len(skills))
    )
    return problems


def check_skill(skill: Skill) -> list[Problem]:
    """检查单个技能的 frontmatter 规范。"""
    return [
        *check_identity(skill),
        *check_invocation(skill),
        *check_fields(skill),
        *check_body(skill),
    ]


def normalize_pointer(target: str) -> str:
    """把引用目标归一化成技能目录下的相对路径：去掉锚点与 `./` 前缀。"""
    return target.split("#", 1)[0].removeprefix("./")


def check_pointers(skill: Skill) -> list[Problem]:
    """核对 SKILL.md 里引用的 references/ scripts/ 文件是否真实存在（反引号与链接两种写法）。"""
    label = f"{SKILLS_DIRNAME}/{skill.directory}/{SKILL_FILENAME}"
    targets = {
        normalize_pointer(target)
        for group in POINTER_PATTERN.findall(skill.text)
        for target in group
        if target and "<" not in target
    }
    return [
        Problem(ERROR, f"{label}: 引用的 {target} 不存在")
        for target in sorted(targets)
        if not (skill.path.parent / target).is_file()
    ]


def _load_roles_builder(repo_root: Path) -> Any:
    """载入 role-factory 自带的生成器；文件缺失时返回 None。"""
    path = (
        repo_root / SKILLS_DIRNAME / ROLES_SKILL_DIRNAME / "scripts" / "build_roles.py"
    )
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("_role_factory_build_roles", path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_roles_template(repo_root: Path) -> list[Problem]:
    """根目录 TEMPLATE-roles.md 必须等于 role-factory references 的拼接结果。

    只报告差异，不代跑生成器 —— 校验脚本不做写文件的副作用。
    没装 role-factory 的仓库（含测试夹具）不适用本检查，直接跳过。
    """
    skill_dir = repo_root / SKILLS_DIRNAME / ROLES_SKILL_DIRNAME
    if not skill_dir.is_dir():
        return []
    builder = _load_roles_builder(repo_root)
    if builder is None:
        return [
            Problem(
                ERROR,
                f"缺少 {SKILLS_DIRNAME}/{ROLES_SKILL_DIRNAME}/scripts/build_roles.py，"
                f"无法核对 {ROLES_TEMPLATE_NAME}",
            )
        ]
    target = repo_root / ROLES_TEMPLATE_NAME
    if not target.is_file():
        return [
            Problem(
                ERROR,
                f"缺少 {ROLES_TEMPLATE_NAME}，跑该技能的 scripts/build_roles.py 生成",
            )
        ]
    try:
        expected = builder.render()
    except FileNotFoundError as exc:
        return [Problem(ERROR, f"{ROLES_TEMPLATE_NAME} 的角色源文件缺失：{exc}")]
    except ValueError as exc:
        # 摘要空、description 超长这类内容错误由生成器抛 ValueError；不捕获会变成
        # traceback，把「哪份 core 写坏了」埋在调用栈里，门禁输出也读不出结论。
        return [Problem(ERROR, f"{ROLES_TEMPLATE_NAME} 无法生成：{exc}")]
    if target.read_text(encoding="utf-8") != expected:
        return [
            Problem(
                ERROR,
                f"{ROLES_TEMPLATE_NAME} 与 "
                f"{SKILLS_DIRNAME}/{ROLES_SKILL_DIRNAME}/references/roles/ 不一致，"
                "跑该技能自带的 scripts/build_roles.py 重新生成",
            )
        ]
    return []


def check_readme_index(repo_root: Path, skills: list[Skill]) -> list[Problem]:
    """双向核对 README 索引与磁盘技能。"""
    readme = repo_root / README_NAME
    if not readme.is_file():
        return [Problem(ERROR, f"缺少 {README_NAME}，无法核对技能索引")]
    listed = INDEX_PATTERN.findall(readme.read_text(encoding="utf-8-sig"))
    on_disk = {skill.directory for skill in skills}

    problems: list[Problem] = [
        Problem(ERROR, f"{README_NAME}: 索引了不存在的技能 {name}")
        for name in sorted(set(listed) - on_disk)
    ]
    problems.extend(
        Problem(
            ERROR,
            f"{README_NAME}: 缺少技能索引条目 ./{SKILLS_DIRNAME}/{name}/{SKILL_FILENAME}",
        )
        for name in sorted(on_disk - set(listed))
    )
    problems.extend(
        Problem(WARNING, f"{README_NAME}: 技能 {name} 被索引 {count} 次")
        for name, count in sorted(Counter(listed).items())
        if count > 1
    )
    return problems


def print_inventory(skills: list[Skill]) -> None:
    """打印技能清单；取值无法识别时显式标出，不冒充「可自动」。"""
    print(f"技能清单（{len(skills)}）:")
    for skill in skills:
        if skill.manual_present and not skill.manual_value:
            mode = "取值存疑(空值)"
        elif (
            skill.manual_value is not None
            and skill.manual_value.lower() not in INVOCATION_VALUES
        ):
            mode = f"取值存疑({skill.manual_value})"
        elif skill.manual_only:
            mode = MANUAL_LABEL
        elif skill.manual_present:
            mode = POINTED_LABEL
        else:
            mode = AUTO_LABEL
        print(f"  {skill.directory:<20} name={skill.name or '(缺失)':<20} {mode}")
    print()


def print_problems(problems: list[Problem]) -> None:
    """打印检查结果。"""
    for problem in problems:
        prefix = "ERROR" if problem.severity == ERROR else "WARN "
        print(f"{prefix} {problem.message}")
    if problems:
        print()


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description="coding-skills 仓库自检")
    parser.add_argument("--strict", action="store_true", help="把 warning 也视为失败")
    parser.add_argument(
        "--fix-eol",
        action="store_true",
        help="先把含 CR 的跟踪文本文件就地规范成 LF（Windows 脚本与二进制不动），再照常检查",
    )
    return parser.parse_args(argv)


def _force_utf8_stdout() -> None:
    """在 Windows 控制台强制 UTF-8 输出，避免非 ASCII 标记触发编码错误。"""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    """入口。"""
    args = _parse_args(argv)
    _force_utf8_stdout()

    repo_root = REPO_ROOT
    skills_root = repo_root / SKILLS_DIRNAME
    if not skills_root.is_dir():
        print(f"ERROR 缺少 {SKILLS_DIRNAME}/ 目录")
        return 1

    skills, problems = collect_skills(skills_root)
    problems.extend(check_layout(repo_root, skills_root))
    for skill in skills:
        problems.extend(check_skill(skill))
        problems.extend(check_pointers(skill))
    problems.extend(check_readme_index(repo_root, skills))
    problems.extend(check_roles_template(repo_root))
    problems.extend(check_skill_payload(skills_root))
    problems.extend(check_test_numbering(skills_root))
    problems.extend(check_template_self_contained(repo_root, skills))
    problems.extend(check_agent_rule_references(repo_root))
    problems.extend(check_skill_inventory(repo_root, skills))
    # 行尾门禁只在真正的 git 工作区跑：测试会把仓库输入拷到临时目录，
    # 那里没有「工作区」契约，按文件系统默认换行写出的副本不该判红。
    if (repo_root / ".git").exists():
        if args.fix_eol:
            fixed = fix_line_endings(repo_root)
            shown = "、".join(fixed[:LINE_ENDING_SAMPLE])
            rest = "" if len(fixed) <= LINE_ENDING_SAMPLE else f" 等 {len(fixed)} 个"
            print(f"已修复 {len(fixed)} 个文件{('：' + shown + rest) if fixed else ''}")
        problems.extend(check_line_endings(repo_root))

    errors = [item for item in problems if item.severity == ERROR]
    warnings = [item for item in problems if item.severity == WARNING]

    print_inventory(skills)
    print_problems(problems)
    print(
        f"合计: {len(skills)} 个技能，{len(errors)} 个 error，{len(warnings)} 个 warning"
    )
    if errors or (args.strict and warnings):
        print("verify: 未通过")
        return 1
    print("verify: 通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
