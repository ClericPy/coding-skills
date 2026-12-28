#!/usr/bin/env python
"""改动分级后置校验。

按调用方指定的 Level，对本次改动的 .py / .sh 文件执行静态检查。

级别判定不属本脚本职责 —— 脚本只做机械部分：发现改动文件、探测工具、
并行执行、汇总结果与退出码。

复杂度（C901）随 ruff 一起跑，但阈值分两档：本次改动碰过的函数按 8 卡，
同一次改动里没碰过的存量函数放宽到 12；阈值判定在脚本内完成，不交给
ruff 的退出码。

另有两条与 Level 正交的可选轴，由调用方按「改动的性质」开启，不并入级别编号：

    --security  bandit 扫本次改动的 .py（源码安全）
    --deps      pip-audit 审依赖漏洞；来源取 lock 文件或 requirements*.txt，
                需要网络，跑不动时记为「未校验」而不是「失败」

退出码：
    0  该 Level 的全部校验都真实执行且通过；或改动仅为删除文件（无适用校验对象）
    1  存在校验失败，或存在未真正执行的校验（缺工具 / 无适用改动）
"""

from __future__ import annotations

import argparse
import io
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import partial
from pathlib import Path

# 需要探测的可执行文件名（执行时一律使用 shutil.which 解析出的绝对路径）
GIT = "git"
UV = "uv"

PY_SUFFIX = ".py"
SH_SUFFIX = ".sh"
SHELL_TOOL = "bash"

# ruff 缺失时的语法底线：解释器自带的 py_compile；字节码重定向，避免写入项目
PY_COMPILE_TOOL = "py_compile"
PYCACHE_ENV = "PYTHONPYCACHEPREFIX"

# pyright 包装器（pyright-python）每次纯文本运行都会查一次 PyPI 版本号，实测 4–8.5 秒且需联网；
# 关掉这条版本告警查询后 1.2 秒。只影响「有没有新版本」的提示，不碰类型检查的判定。
PYRIGHT_ENV: tuple[tuple[str, str], ...] = (("PYRIGHT_PYTHON_IGNORE_WARNINGS", "1"),)

# 本技能自身的根目录：自动发现时排除，避免把技能的安装副本当成用户的改动
SKILL_ROOT = Path(__file__).resolve().parent.parent

# 每个 Level 的固定工具；类型检查器改由策略解析（唯一主检查器 + 显式 cross_check）
# 不再按级别自动累加：L2/L3/L4 的区别在检查范围（--project-scope）与 mypy L4 --strict，
# 主检查器缺省按策略 / 项目配置 / 可用性回退选一个，多工具只在显式声明时出现。
LEVEL_TOOLS: dict[str, tuple[str, ...]] = {
    "L1": ("ruff",),
    "L2": ("ruff",),
    "L3": ("ruff",),
    "L4": ("ruff",),
}

# 类型检查器候选；元组顺序即「未声明」时的可用性回退顺序
TYPE_CHECKER_CHOICES: tuple[str, ...] = ("ty", "pyrefly", "pyright", "mypy")

# 可选的项目策略文件（JSON）；CLI --config 可显式指定，缺省从 cwd 向上找
POLICY_FILENAME = ".change-linter.json"
POLICY_KEYS: frozenset[str] = frozenset({"type_checker", "cross_check", "complexity"})
COMPLEXITY_POLICY_KEYS: frozenset[str] = frozenset(
    {"mode", "new_limit", "legacy_limit", "reason", "exemptions"}
)
EXEMPTION_KEYS: frozenset[str] = frozenset({"file", "function", "reason"})
COMPLEXITY_MODES: tuple[str, ...] = ("block", "report-only")

# 识别项目类型检查器声明时，只看真正存在的配置文件 / section 标题（注释与字符串里不算）
TYPE_CONFIG_FILES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("ty", ("ty.toml",)),
    ("pyrefly", ("pyrefly.toml",)),
    ("pyright", ("pyrightconfig.json",)),
    ("mypy", ("mypy.ini", ".mypy.ini")),
)

# 两个正交轴：源码安全扫描与依赖漏洞审计。它们与 L1–L4 的「类型检查深度」无关，
# 由改动的性质触发，因此不并入级别编号——否则「只改了一个依赖」也会被要求跑 mypy --strict。
SECURITY_TOOL = "bandit"
DEPS_TOOL = "pip-audit"

PROBE_TOOLS: tuple[str, ...] = (
    "ruff",
    "ty",
    "pyrefly",
    "pyright",
    "mypy",
    SHELL_TOOL,
    "shellcheck",
    SECURITY_TOOL,
    DEPS_TOOL,
    UV,
    GIT,
)

# 缺失即硬失败、不可降级的工具
REQUIRED_TOOLS: frozenset[str] = frozenset({"ruff"})

# 缺失则降级并显式标注“该级未真正校验”的工具
DEGRADABLE_TOOLS: frozenset[str] = frozenset(
    {"ty", "pyrefly", "pyright", "mypy", SHELL_TOOL, SECURITY_TOOL, DEPS_TOOL}
)

# 不能经 uv tool install 安装的工具（bash 由系统提供，缺失时只能提示用户自装）
NON_UV_TOOLS: frozenset[str] = frozenset({SHELL_TOOL})

# ruff 缺省兜底参数：仅当被测项目未自带 ruff 配置时才传给 ruff，
# 项目自带配置（pyproject.toml 的 [tool.ruff] / ruff.toml）时以项目为准。
# B(bugbear) / UP(pyupgrade) / DTZ(flake8-datetimez) 专门拦模型最容易犯的两类：
# 从训练数据里带出来的过时写法（datetime.utcnow()、typing.List）与时区裸 datetime
RUFF_SELECT = "E,F,W,I,S,PERF,B,UP,DTZ"
RUFF_IGNORE = "W291,W293,E203"
RUFF_LINE_LENGTH = "120"

RUFF_CONFIG_NAMES: tuple[str, ...] = ("ruff.toml", ".ruff.toml")
PYPROJECT_NAME = "pyproject.toml"
RUFF_SECTION_MARK = "[tool.ruff"

# bandit：只把本次改动的 .py 当 target（不传 -r .），存量噪音在源头就不进报告。
# 严重度与置信度都抬到 medium，挡掉最常见的低危噪音（如测试文件里的 B101 assert_used）
BANDIT_SEVERITY = "medium"
BANDIT_CONFIDENCE = "medium"

# pip-audit：必须显式给依赖来源。裸跑审计的是 uvx / uv tool 自己的隔离环境，
# 会给出「没发现漏洞」的假绿（实测：裸跑只收集到 pip-audit 自己的 28 个包）
DEPS_LOCK_NAMES: tuple[str, ...] = ("uv.lock", "poetry.lock", "Pipfile.lock")
DEPS_REQUIREMENT_GLOBS: tuple[str, ...] = (
    "requirements*.txt",
    "requirements/*.txt",
)
DEPS_SOURCE_NAME = "依赖来源"

# 解析不出 JSON 时的两类原因：环境坏了（依赖文件缺失）与跑不通（离线等）。
# 前者在本机实测发生过——杀软把 cyclonedx/model/vulnerability.py 当病毒删掉，
# 而它在导入链上（_format → cyclonedx → model.bom → model.vulnerability），
# 删了连 -f json 都起不来。两类原因的补救完全不同，必须分开说。
DEPS_ENV_BROKEN_MARKERS: tuple[str, ...] = ("ModuleNotFoundError", "ImportError")
DEPS_ENV_BROKEN_HINT = (
    "pip-audit 自身环境不完整（依赖文件缺失，实测 cyclonedx/model/vulnerability.py "
    "会被杀软误杀）——重装：uv tool install pip-audit --upgrade，"
    "并给 uv tool 目录加杀软白名单"
)
DEPS_UNPARSABLE_HINT = (
    "无法解析 pip-audit 的 JSON 输出，本次依赖审计未真正执行（原始输出见上）。"
    "常见原因：离线、漏洞库服务不可用、依赖来源文件无法解析"
)

# C901 复杂度双阈值：本次改动碰过的函数按新代码标准卡，存量函数放宽
COMPLEXITY_LABEL = "complexity"
COMPLEXITY_NEW_LIMIT = 8
COMPLEXITY_LEGACY_LIMIT = 12
COMPLEXITY_RULE = "C901"

# bash 不在 PATH 时的回退位置：Git for Windows 自带 bash，但默认不写进 PATH
BASH_FALLBACK_PARTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("ProgramFiles", ("Git", "bin", "bash.exe")),
    ("ProgramFiles", ("Git", "usr", "bin", "bash.exe")),
    ("ProgramFiles(x86)", ("Git", "bin", "bash.exe")),
    ("LOCALAPPDATA", ("Programs", "Git", "bin", "bash.exe")),
)

# ruff concise 输出：<path>:<line>:<col>: C901 `name` is too complex (N > limit)
# 函数名留着给复杂度豁免做精确匹配（历史版本可能用单引号）
C901_LINE = re.compile(
    r"^(?P<path>.+):(?P<line>\d+):\d+: C901 (?P<quote>[`'])"
    r"(?P<name>.+?)(?P=quote) is too complex \((?P<value>\d+) > \d+\)$"
)
# 统一 diff 的块头；-U0 时新增行区间就是 [start, start+count-1]
HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,(?P<count>\d+))? @@")

CHECK_TIMEOUT_SECONDS = 900
MAX_WORKERS = 8

MARK_OK = "✓"
MARK_WARN = "⚠"
MARK_SKIP = "⊘"


class PolicyError(Exception):
    """策略配置无效 / 冲突：调用任何工具前响亮失败，不回落默认，也不静默换工具。"""


@dataclass(frozen=True)
class ComplexityExemption:
    """复杂度精确豁免：(file, function, reason)；file 相对策略文件所在目录。"""

    file: str
    function: str
    reason: str
    abs_path: str


@dataclass(frozen=True)
class Policy:
    """已校验的策略文件内容；没有策略文件时用默认空策略。"""

    path: str | None = None
    type_checker: str | None = None
    cross_check: tuple[str, ...] = ()
    complexity_mode: str = "block"
    complexity_new_limit: int = COMPLEXITY_NEW_LIMIT
    complexity_legacy_limit: int = COMPLEXITY_LEGACY_LIMIT
    complexity_reason: str = ""
    complexity_exemptions: tuple[ComplexityExemption, ...] = ()


@dataclass(frozen=True)
class ComplexityPolicy:
    """CLI 覆盖策略文件 / 默认之后的最终复杂度规则。"""

    mode: str = "block"
    new_limit: int = COMPLEXITY_NEW_LIMIT
    legacy_limit: int = COMPLEXITY_LEGACY_LIMIT
    reason: str = ""
    mode_source: str = "默认"
    limit_source: str = "默认"
    reason_source: str = ""
    exemptions: tuple[ComplexityExemption, ...] = ()


@dataclass(frozen=True)
class TypePlan:
    """本次运行的类型检查计划：唯一主检查器（+ 显式交叉检查）。"""

    primary: str
    primary_source: str
    cross: tuple[str, ...] = ()
    cross_source: str = ""


@dataclass(frozen=True)
class RunResult:
    """一次子进程调用的结果。"""

    code: int
    stdout: str
    stderr: str

    @property
    def output(self) -> str:
        return "\n".join(
            part for part in (self.stdout.strip(), self.stderr.strip()) if part
        )


@dataclass(frozen=True)
class Check:
    """一条待执行的校验命令。"""

    tool: str
    label: str
    argv: tuple[str, ...]
    env: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class CheckOutcome:
    """一条校验命令的执行结果。

    gap=True 表示「这条校验没能真正跑成」（例如依赖审计因离线无法完成）：
    既不算通过，也不该报成「失败」——后者会被读成代码有问题。

    advisory>0 表示复杂度在仅报告模式下有该数量的超限命中未阻断：
    退出码算通过，但结论不得写成「全部通过」。
    """

    check: Check
    passed: bool
    detail: str
    gap: bool = False
    advisory: int = 0


def _run(
    argv: tuple[str, ...], cwd: Path, env: dict[str, str] | None = None
) -> RunResult:
    """执行一条命令；可执行文件缺失或超时都收敛为失败结果，不抛异常。"""
    try:
        # argv 全部由本脚本构造（首个元素是 shutil.which 解析出的绝对路径），非外部输入
        proc = subprocess.run(  # noqa: S603
            argv,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=CHECK_TIMEOUT_SECONDS,
            shell=False,
            check=False,
            env=env,
        )
    except FileNotFoundError:
        return RunResult(code=-1, stdout="", stderr=f"{argv[0]}: not found")
    except subprocess.TimeoutExpired:
        return RunResult(
            code=-1, stdout="", stderr=f"timeout after {CHECK_TIMEOUT_SECONDS}s"
        )
    except OSError as exc:
        return RunResult(code=-1, stdout="", stderr=str(exc))
    return RunResult(code=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)


def _bash_fallback() -> str | None:
    """PATH 上没有 bash 时，回退到 Git for Windows 的常见安装位置。

    Git for Windows 默认只把 cmd/ 加进 PATH，bin/bash.exe 往往不在其中；
    直接判「未安装」会让所有 .sh 改动变成不可校验，故按已知位置探测。
    """
    for env_name, parts in BASH_FALLBACK_PARTS:
        base = os.environ.get(env_name)
        if not base:
            continue
        candidate = Path(base).joinpath(*parts)
        if candidate.is_file():
            return str(candidate)
    return None


def _tool_path(name: str) -> str | None:
    """解析工具的可执行文件绝对路径，未安装时返回 None。"""
    found = shutil.which(name)
    if found is None and name == SHELL_TOOL:
        found = _bash_fallback()
    return found


def _probe(tools: tuple[str, ...]) -> dict[str, str | None]:
    """探测工具是否可用，返回 工具名 -> 可执行文件路径 或 None。"""
    return {tool: _tool_path(tool) for tool in tools}


def _git_lines(git_exe: str, argv: tuple[str, ...], cwd: Path) -> list[str]:
    """取 git 命令的 stdout 行；git 报错时返回空列表。

    core.quotepath=false 让非 ASCII 路径按原文输出，否则会被转义成八进制，
    后续按转义串找文件必然落空。
    """
    result = _run((git_exe, "-c", "core.quotepath=false", *argv), cwd)
    if result.code != 0:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def _parse_porcelain(lines: list[str]) -> list[str]:
    """从 `git status --porcelain` 输出中取出路径，兼容重命名与引号包裹。"""
    paths: list[str] = []
    for line in lines:
        body = line[3:] if len(line) > 3 else line
        if " -> " in body:
            body = body.split(" -> ", 1)[1]
        cleaned = body.strip().strip('"')
        if cleaned:
            paths.append(cleaned)
    return paths


def _classify(paths: list[Path]) -> tuple[list[str], list[str]]:
    """按后缀把路径分成 (python, shell)。"""
    py_files = [str(path) for path in paths if path.suffix == PY_SUFFIX]
    sh_files = [str(path) for path in paths if path.suffix == SH_SUFFIX]
    return py_files, sh_files


def discover_changed_files(
    root: Path, git_exe: str
) -> tuple[list[str], list[str], int]:
    """发现本次改动的 (python, shell) 文件与被跳过的删除文件数；非 git 仓库返回空。

    `--untracked-files=all` 不可省略：默认模式下 git 对未跟踪目录只输出目录本身，
    新文件会被整体漏检。
    """
    top_level = _git_lines(git_exe, ("rev-parse", "--show-toplevel"), root)
    if not top_level:
        return [], [], 0
    repo = Path(top_level[0])
    tracked = _git_lines(git_exe, ("diff", "--name-only", "HEAD"), repo)
    staged = _parse_porcelain(
        _git_lines(git_exe, ("status", "--porcelain", "--untracked-files=all"), repo)
    )
    unique = sorted({*tracked, *staged})
    # 删除是合法改动：自动发现只送检仍存在的文件，避免对已删路径误报；
    # --files 显式指定不受此过滤影响，保持响亮失败。
    existing = [rel for rel in unique if (repo / rel).exists()]
    py_files, sh_files = _classify([repo / rel for rel in existing])
    return py_files, sh_files, len(unique) - len(existing)


def _explicit_files(root: Path, names: list[str]) -> tuple[list[str], list[str]]:
    """把 --files 传入的路径解析为绝对路径并分类。"""
    return _classify([(root / name).resolve() for name in names])


def _is_own_file(target: str) -> bool:
    """判断路径是否位于本技能目录之内（技能自身的安装副本）。"""
    try:
        Path(target).resolve().relative_to(SKILL_ROOT)
    except ValueError:
        return False
    return True


def _drop_own_files(files: list[str]) -> tuple[list[str], int]:
    """剔除技能自身文件，返回 (保留项, 被剔除数量)。"""
    kept = [item for item in files if not _is_own_file(item)]
    return kept, len(files) - len(kept)


def _needed_tools(
    level: str,
    has_py: bool,
    has_sh: bool,
    security: bool = False,
    deps: bool = False,
    type_tools: tuple[str, ...] = (),
) -> list[str]:
    """得出该级别与本次开启的轴真正需要的工具清单。

    类型工具只包含已解析的主检查器与显式 cross_check；未被选中的工具即使未安装，
    也不构成该级的缺口。
    """
    needed: list[str] = ["ruff"] if has_py else []
    if has_py and level in ("L2", "L3", "L4"):
        needed.extend(type_tools)
    if has_sh:
        needed.append(SHELL_TOOL)
    if security and has_py:
        needed.append(SECURITY_TOOL)
    if deps:
        needed.append(DEPS_TOOL)
    return needed


def _make_check(
    tool: str, exe: str, args: tuple[str, ...], env: tuple[tuple[str, str], ...] = ()
) -> Check:
    """构造一条校验命令；label 用工具名代替可执行文件路径，便于阅读。"""
    return Check(tool=tool, label=" ".join((tool, *args)), argv=(exe, *args), env=env)


def _make_py_compile_check(py_files: list[str], temp_root: Path) -> Check:
    """ruff 缺失时的语法底线：用解释器自带的 py_compile，字节码重定向到临时目录。

    label 带上解释器版本：py_compile 的结论取决于运行它的解释器，与项目目标版本
    不一致时可能误报（例如 3.13 不认识 3.14 的 t-string 语法）。
    """
    version = sys.version.split()[0]
    return Check(
        tool=PY_COMPILE_TOOL,
        label=" ".join((PY_COMPILE_TOOL, f"Python {version}", *py_files)),
        argv=(sys.executable, "-m", "py_compile", *py_files),
        env=((PYCACHE_ENV, str(temp_root / "pycache")),),
    )


def _find_ruff_config_root(start: Path) -> Path | None:
    """向上查找自带 ruff 配置的目录，找不到返回 None。

    返回的目录同时作为校验子进程的工作目录：ruff 的 per-file-ignores 按
    「文件相对工作目录的路径」匹配，工作目录与配置所在目录不一致时豁免规则会静默失配
    （表现为对 tests/** 之类规则的假阳性）。
    """
    for candidate in (start, *start.parents):
        if any((candidate / name).is_file() for name in RUFF_CONFIG_NAMES):
            return candidate
        pyproject = candidate / PYPROJECT_NAME
        if pyproject.is_file() and RUFF_SECTION_MARK in pyproject.read_text(
            encoding="utf-8", errors="replace"
        ):
            return candidate
    return None


def _relative_or_original(raw: str, root: Path) -> str:
    """单个路径相对化；不在 root 之内时原样返回。"""
    try:
        return Path(raw).relative_to(root).as_posix()
    except ValueError:
        return raw


def _relativize(paths: list[str], root: Path) -> list[str]:
    """把文件路径转成相对 root 的形式；不在 root 之内的保持原样。"""
    return [_relative_or_original(raw, root) for raw in paths]


def _config_root_for(cwd: Path, files: list[str]) -> Path | None:
    """定位配置根：先按 cwd 上溯，找不到再按首个目标文件所在目录上溯。

    调用方可能在项目之外（脚本被从任意目录调用），只按 cwd 找会漏掉配置，
    导致 per-file-ignores 失配。
    """
    found = _find_ruff_config_root(cwd)
    if found is not None or not files:
        return found
    return _find_ruff_config_root(Path(files[0]).resolve().parent)


def _section_headings(path: Path) -> set[str]:
    """读 INI 文件里真正的节标题（去空白后的 `[xxx]` 行）；仅用于 setup.cfg。"""
    headings: set[str] = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            headings.add(stripped)
    return headings


TOML_MASK_CHARS = re.compile(r"[^\r\n]")
TOML_BARE_KEY_PATTERN = re.compile(r"[A-Za-z0-9_-]+")
TOML_SIMPLE_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "b": "\b",
    "t": "\t",
    "n": "\n",
    "f": "\f",
    "r": "\r",
}


def _skip_toml_triple_string(text: str, start: int, quote: str) -> int:
    """从 start 的三个引号开始，返回多行字符串结束后一位；基本串按 TOML 处理反斜杠转义。"""
    index = start + 3
    literal = quote == "'"
    while index < len(text):
        if not literal and text[index] == "\\":
            index += 2
            continue
        if text.startswith(quote * 3, index):
            return index + 3
        index += 1
    return len(text)


def _skip_toml_single_string(text: str, start: int, quote: str) -> int:
    """从 start 的单行字符串引号开始，返回结束后一位；基本串按 TOML 处理反斜杠转义。"""
    index = start + 1
    literal = quote == "'"
    while index < len(text):
        char = text[index]
        if char == quote:
            return index + 1
        if char == "\\" and not literal:
            index += 2
            continue
        if char in "\r\n":
            return index
        index += 1
    return len(text)


def _toml_string_end(text: str, start: int) -> int:
    quote = text[start]
    if text.startswith(quote * 3, start):
        return _skip_toml_triple_string(text, start, quote)
    return _skip_toml_single_string(text, start, quote)


def _mask_toml_strings_and_comments(text: str) -> str:
    """字符级状态机：遮住字符串（基本 / 字面、单行 / 多行）与注释，保留换行。"""
    pieces: list[str] = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == "#":
            end = index
            while end < len(text) and text[end] not in "\r\n":
                end += 1
        elif char in ("'", '"'):
            end = _toml_string_end(text, index)
        else:
            pieces.append(char)
            index += 1
            continue
        pieces.append(TOML_MASK_CHARS.sub(" ", text[index:end]))
        index = end
    return "".join(pieces)


def _decode_toml_unicode_escape(
    text: str, index: int, width: int
) -> tuple[str, int] | None:
    digits = text[index : index + width]
    if len(digits) != width or any(
        char not in "0123456789abcdefABCDEF" for char in digits
    ):
        return None
    codepoint = int(digits, 16)
    if codepoint > 0x10FFFF or 0xD800 <= codepoint <= 0xDFFF:
        return None
    return chr(codepoint), index + width


def _decode_toml_escape(text: str, index: int) -> tuple[str, int] | None:
    """解码反斜杠后的一个 TOML 基本字符串转义；index 指向转义字符。"""
    if index >= len(text):
        return None
    escape = text[index]
    if escape in TOML_SIMPLE_ESCAPES:
        return TOML_SIMPLE_ESCAPES[escape], index + 1
    if escape not in ("u", "U"):
        return None
    return _decode_toml_unicode_escape(text, index + 1, 4 if escape == "u" else 8)


def _parse_toml_basic_key(text: str, index: int) -> tuple[str, int] | None:
    """解析从 index 处双引号开始的基本字符串键，返回键值与结束后一位。"""
    chars: list[str] = []
    index += 1
    while index < len(text):
        char = text[index]
        if char == '"':
            return "".join(chars), index + 1
        if char in "\r\n":
            return None
        if char == "\\":
            decoded = _decode_toml_escape(text, index + 1)
            if decoded is None:
                return None
            value, index = decoded
            chars.append(value)
            continue
        chars.append(char)
        index += 1
    return None


def _parse_toml_quoted_key(text: str, index: int) -> tuple[str, int] | None:
    if text[index] == "'":
        end = text.find("'", index + 1)
        if end < 0:
            return None
        return text[index + 1 : end], end + 1
    return _parse_toml_basic_key(text, index)


def _parse_toml_key_part(text: str, index: int) -> tuple[str, int] | None:
    while index < len(text) and text[index] in " \t":
        index += 1
    if index >= len(text):
        return None
    if text[index] in ("'", '"'):
        return _parse_toml_quoted_key(text, index)
    match = TOML_BARE_KEY_PATTERN.match(text, index)
    if match is None:
        return None
    return match.group(0), match.end()


def _parse_toml_header_keys(inner: str) -> list[str] | None:
    """解析 TOML 单层表头的点分键；支持空白与带引号键，非法内容返回 None。"""
    keys: list[str] = []
    index = 0
    while True:
        parsed = _parse_toml_key_part(inner, index)
        if parsed is None:
            return None
        key, index = parsed
        keys.append(key)
        while index < len(inner) and inner[index] in " \t":
            index += 1
        if index == len(inner):
            return keys
        if inner[index] != ".":
            return None
        index += 1


def _toml_canonical_heading(keys: list[str]) -> str:
    parts = [
        key
        if TOML_BARE_KEY_PATTERN.fullmatch(key)
        else json.dumps(key, ensure_ascii=False)
        for key in keys
    ]
    return "[" + ".".join(parts) + "]"


def _toml_headings_outside_strings(text: str) -> set[str]:
    """旧解释器的 TOML 兜底扫描：遮掉字符串 / 注释后，解析真正的表头行并规范化键。"""
    masked = _mask_toml_strings_and_comments(text)
    # 只按 TOML 换行切分；str.splitlines() 还会在 U+0085/U+2028/U+2029 断行，
    # 而掩码把字符串内的这些字符换成了空格，会与原行错位。
    masked_lines = masked.split("\n")
    original_lines = text.split("\n")
    if len(masked_lines) != len(original_lines):
        return set()
    headings: set[str] = set()
    for masked_line, original_line in zip(masked_lines, original_lines, strict=True):
        stripped = masked_line.strip()
        if (
            stripped.startswith("[")
            and stripped.endswith("]")
            and not stripped.startswith("[[")
        ):
            start = len(masked_line) - len(masked_line.lstrip())
            end = len(masked_line.rstrip())
            if original_line[start] != "[" or original_line[end - 1] != "]":
                continue
            keys = _parse_toml_header_keys(original_line[start + 1 : end - 1])
            if keys is not None:
                headings.add(_toml_canonical_heading(keys))
    return headings


def _toml_tool_table(path: Path) -> dict[str, object] | None:
    """用标准库 tomllib 读取 pyproject.toml 的 [tool] 表。

    没有 tomllib（Python < 3.11）或文件不是合法 TOML 时返回 None，调用方退回状态机表头扫描；
    返回空 dict 表示合法 TOML 但没有 [tool] 表。
    """
    try:
        import tomllib
    except ModuleNotFoundError:
        return None
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, tomllib.TOMLDecodeError):
        return None
    tool = data.get("tool")
    if not isinstance(tool, dict):
        return {}
    return {str(key): value for key, value in tool.items()}


def _pyproject_type_markers(pyproject: Path) -> dict[str, list[str]]:
    """识别 pyproject.toml 的 [tool.<类型检查器>] 声明；字符串 / 注释里的字样不算。"""
    markers: dict[str, list[str]] = {}
    tool_table = _toml_tool_table(pyproject)
    if tool_table is not None:
        for tool in TYPE_CHECKER_CHOICES:
            if isinstance(tool_table.get(tool), dict):
                markers.setdefault(tool, []).append(f"pyproject.toml [tool.{tool}]")
        return markers
    # 旧解释器或不合法的 TOML 才走这里，保留旧行为，不让配置探测直接崩溃。
    text = pyproject.read_text(encoding="utf-8", errors="replace")
    for heading in sorted(_toml_headings_outside_strings(text)):
        for tool in TYPE_CHECKER_CHOICES:
            if heading == f"[tool.{tool}]" or heading.startswith(f"[tool.{tool}."):
                markers.setdefault(tool, []).append(f"pyproject.toml {heading}")
    return markers


def _file_markers(directory: Path) -> dict[str, list[str]]:
    """存在的类型检查器配置文件（ty.toml / pyrefly.toml / pyrightconfig.json / mypy.ini 等）。"""
    markers: dict[str, list[str]] = {}
    for tool, names in TYPE_CONFIG_FILES:
        found = [name for name in names if (directory / name).is_file()]
        if found:
            markers[tool] = found
    return markers


def _section_markers(directory: Path) -> dict[str, list[str]]:
    """pyproject.toml / setup.cfg 里真正的 [tool.*] / [mypy] 节标题（只看节标题行）。"""
    markers: dict[str, list[str]] = {}
    pyproject = directory / PYPROJECT_NAME
    if pyproject.is_file():
        markers.update(_pyproject_type_markers(pyproject))
    setup_cfg = directory / "setup.cfg"
    if setup_cfg.is_file() and "[mypy]" in _section_headings(setup_cfg):
        markers.setdefault("mypy", []).append("setup.cfg [mypy]")
    return markers


def _type_markers(directory: Path) -> dict[str, list[str]]:
    """该项目目录声明了哪些类型检查器（只看存在的配置文件与真正的 section 标题）。"""
    markers = _file_markers(directory)
    for tool, items in _section_markers(directory).items():
        markers.setdefault(tool, []).extend(items)
    return markers


def _find_type_markers(
    cwd: Path, files: list[str]
) -> tuple[Path, dict[str, list[str]]] | None:
    """从 cwd 向上找最近的含类型检查器声明的目录；找不到再按首个目标文件父目录向上。"""
    starts = [cwd]
    if files:
        starts.append(Path(files[0]).resolve().parent)
    for start in starts:
        for candidate in (start, *start.parents):
            markers = _type_markers(candidate)
            if markers:
                return candidate, markers
    return None


def _parse_policy_int(value: object, label: str) -> int:
    """策略里的阈值必须是正整数（bool 不算整数）。"""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise PolicyError(f"{label} 必须是正整数，实际: {value!r}")
    return value


def _parse_policy_reason(value: object, label: str) -> str:
    """策略里的理由必须是非空字符串（去首尾空白）。"""
    if value is None:
        return ""
    if not isinstance(value, str):
        raise PolicyError(f"{label} 必须是字符串，实际: {value!r}")
    return value.strip()


def _parse_type_checker(value: object, label: str) -> str:
    """类型检查器名只认四个候选之一。"""
    if not isinstance(value, str) or value not in TYPE_CHECKER_CHOICES:
        raise PolicyError(
            f"{label} 必须是 {' / '.join(TYPE_CHECKER_CHOICES)} 之一，实际: {value!r}"
        )
    return value


def _parse_cross_check(value: object, label: str) -> tuple[str, ...]:
    """cross_check 必须是候选名字符串数组，且自身不重复。"""
    if not isinstance(value, list):
        raise PolicyError(f"{label} 必须是字符串数组，实际: {value!r}")
    items = [
        _parse_type_checker(item, f"{label}[{index}]")
        for index, item in enumerate(value)
    ]
    if len(items) != len(set(items)):
        raise PolicyError(f"{label} 有重复项: {items}")
    return tuple(items)


def _require_nonempty_str(value: object, label: str) -> str:
    """豁免字段必须是非空字符串（去首尾空白）。"""
    if not isinstance(value, str) or not value.strip():
        raise PolicyError(f"{label} 必须是非空字符串")
    return value.strip()


def _normalize_exemption_file(raw: str, label: str) -> str:
    """豁免 file 必须是相对策略文件的规范化 POSIX 路径，不能绝对 / 越界。"""
    raw_file = raw.replace("\\", "/")
    if (
        raw_file.startswith("/")
        or re.match(r"^[A-Za-z]:", raw_file)
        or ".." in raw_file.split("/")
        or raw_file.endswith("/")
    ):
        raise PolicyError(
            f"{label}.file 必须是相对策略文件的规范化 POSIX 路径"
            f"（不含绝对路径 / .. / 尾随斜杠）: {raw_file!r}"
        )
    normalized = posixpath.normpath(raw_file)
    if normalized in ("", ".") or normalized.startswith("../"):
        raise PolicyError(f"{label}.file 不能为空或指向当前目录: {raw_file!r}")
    return normalized


def _parse_exemption(item: object, label: str, policy_dir: Path) -> ComplexityExemption:
    """校验单条豁免 {file, function, reason} 并解析为绝对路径键。"""
    if not isinstance(item, dict):
        raise PolicyError(f"{label} 必须是对象")
    keys = set(item)
    unknown = sorted(keys - EXEMPTION_KEYS)
    missing = sorted(EXEMPTION_KEYS - keys)
    if unknown or missing:
        raise PolicyError(f"{label} 键不符：未知 {unknown}，缺 {missing}")
    file_name = _normalize_exemption_file(
        _require_nonempty_str(item["file"], f"{label}.file"), label
    )
    return ComplexityExemption(
        file=file_name,
        function=_require_nonempty_str(item["function"], f"{label}.function"),
        reason=_require_nonempty_str(item["reason"], f"{label}.reason"),
        abs_path=os.path.normcase(str((policy_dir / file_name).resolve())),
    )


def _parse_exemptions(
    value: object, policy_dir: Path
) -> tuple[ComplexityExemption, ...]:
    """复杂度豁免只认精确 {file, function, reason}：无 glob / 目录 / 正则豁免。"""
    if value is None:
        return ()
    if not isinstance(value, list):
        raise PolicyError(f"complexity.exemptions 必须是数组，实际: {value!r}")
    return tuple(
        _parse_exemption(item, f"complexity.exemptions[{index}]", policy_dir)
        for index, item in enumerate(value)
    )


def _find_policy_path(args: argparse.Namespace, cwd: Path) -> Path | None:
    """--config 优先（相对 cwd），否则从 cwd 向上找最近的 `.change-linter.json`。"""
    if args.config:
        path = Path(args.config)
        if not path.is_absolute():
            path = cwd / path
        if not path.is_file():
            raise PolicyError(f"--config 找不到策略文件: {args.config}")
        return path
    return next(
        (
            candidate / POLICY_FILENAME
            for candidate in (cwd, *cwd.parents)
            if (candidate / POLICY_FILENAME).is_file()
        ),
        None,
    )


def _read_policy_object(path: Path) -> dict[object, object]:
    """读并解析策略 JSON；坏文件 / 非对象抛 PolicyError。"""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PolicyError(f"无法读取策略文件 {path}: {exc}") from exc
    try:
        data: object = json.loads(raw)
    except ValueError as exc:
        raise PolicyError(f"策略文件不是合法 JSON（{path}）: {exc}") from exc
    if not isinstance(data, dict):
        raise PolicyError("策略文件顶层必须是 JSON 对象")
    return data


def _parse_complexity_mode(value: object) -> str:
    """complexity.mode 只认 block / report-only。"""
    if not isinstance(value, str) or value not in COMPLEXITY_MODES:
        raise PolicyError(
            f"complexity.mode 必须是 {' / '.join(COMPLEXITY_MODES)} 之一，实际: {value!r}"
        )
    return value


def _parse_complexity_limits(complexity: dict[str, object]) -> tuple[int, int]:
    """读取 new_limit / legacy_limit（缺省 8 / 12），并校验正整数与 new <= legacy。"""
    new_limit = COMPLEXITY_NEW_LIMIT
    if "new_limit" in complexity:
        new_limit = _parse_policy_int(complexity["new_limit"], "complexity.new_limit")
    legacy_limit = COMPLEXITY_LEGACY_LIMIT
    if "legacy_limit" in complexity:
        legacy_limit = _parse_policy_int(
            complexity["legacy_limit"], "complexity.legacy_limit"
        )
    if new_limit > legacy_limit:
        raise PolicyError(
            f"complexity.new_limit（{new_limit}）不得大于 "
            f"complexity.legacy_limit（{legacy_limit}）"
        )
    return new_limit, legacy_limit


def _parse_complexity_section(
    complexity: object, policy_dir: Path
) -> tuple[str, int, int, str, tuple[ComplexityExemption, ...]]:
    """校验整个 complexity 对象，返回 (mode, new_limit, legacy_limit, reason, exemptions)。"""
    if not isinstance(complexity, dict):
        raise PolicyError("complexity 必须是 JSON 对象")
    unknown = sorted(set(complexity) - COMPLEXITY_POLICY_KEYS)
    if unknown:
        raise PolicyError(f"complexity 含未知键: {', '.join(unknown)}")
    mode = (
        _parse_complexity_mode(complexity["mode"]) if "mode" in complexity else "block"
    )
    new_limit, legacy_limit = _parse_complexity_limits(complexity)
    reason = (
        _parse_policy_reason(complexity["reason"], "complexity.reason")
        if "reason" in complexity
        else ""
    )
    exemptions = (
        _parse_exemptions(complexity["exemptions"], policy_dir)
        if "exemptions" in complexity
        else ()
    )
    return mode, new_limit, legacy_limit, reason, exemptions


def _load_policy(args: argparse.Namespace, cwd: Path) -> tuple[Path | None, Policy]:
    """找并校验策略 JSON：--config 优先，否则从 cwd 向上找 `.change-linter.json`。

    无策略文件返回默认空策略；文件存在但不合法（坏 JSON / 未知键 / 错类型 / 值域）
    一律抛 PolicyError，在调用工具前退 1，不回落默认继续跑。
    """
    path = _find_policy_path(args, cwd)
    if path is None:
        return None, Policy()
    data = _read_policy_object(path)
    unknown_keys = sorted(str(key) for key in set(data) - POLICY_KEYS)
    if unknown_keys:
        raise PolicyError(f"策略文件含未知键: {', '.join(unknown_keys)}")
    type_checker: str | None = None
    if "type_checker" in data:
        type_checker = _parse_type_checker(data["type_checker"], "type_checker")
    cross_check: tuple[str, ...] = ()
    if "cross_check" in data:
        cross_check = _parse_cross_check(data["cross_check"], "cross_check")
    mode = "block"
    new_limit = COMPLEXITY_NEW_LIMIT
    legacy_limit = COMPLEXITY_LEGACY_LIMIT
    reason = ""
    exemptions: tuple[ComplexityExemption, ...] = ()
    if "complexity" in data:
        mode, new_limit, legacy_limit, reason, exemptions = _parse_complexity_section(
            data["complexity"], path.parent
        )
    return path, Policy(
        path=str(path),
        type_checker=type_checker,
        cross_check=cross_check,
        complexity_mode=mode,
        complexity_new_limit=new_limit,
        complexity_legacy_limit=legacy_limit,
        complexity_reason=reason,
        complexity_exemptions=exemptions,
    )


def _resolve_primary(
    args: argparse.Namespace, policy: Policy, files: list[str], cwd: Path
) -> tuple[str, str]:
    """主类型检查器与来源：CLI > 策略文件 > 项目配置标记 > 可用性回退。"""
    if args.type_checker:
        return str(args.type_checker), "--type-checker"
    if policy.type_checker:
        source = f"策略文件 {Path(policy.path).name}" if policy.path else "策略文件"
        return policy.type_checker, source
    markers = _find_type_markers(cwd, files)
    if markers is None:
        available: str | None = next(
            (tool for tool in TYPE_CHECKER_CHOICES if _tool_path(tool)), None
        )
        if available is None:
            return TYPE_CHECKER_CHOICES[0], "未声明，按可用性回退（四者均未安装）"
        return available, "未声明，按可用性回退"
    tools = markers[1]
    if len(tools) > 1:
        detail = "；".join(
            f"{tool}: {', '.join(items)}" for tool, items in sorted(tools.items())
        )
        raise PolicyError(
            f"类型检查器配置冲突（{markers[0]}）：{detail}；"
            f"请用 --type-checker 或 {POLICY_FILENAME} 显式指定主检查器"
        )
    primary = next(iter(tools))
    return primary, f"项目配置 {', '.join(tools[primary])}"


def _resolve_cross_check(
    args: argparse.Namespace, policy: Policy, primary: str
) -> tuple[tuple[str, ...], str]:
    """交叉检查与来源：CLI 覆盖策略；重复或与主工具重名一律报错。"""
    if args.cross_check:
        cross = [str(item) for item in args.cross_check]
        source = "--cross-check"
    elif policy.cross_check:
        cross = list(policy.cross_check)
        source = "策略文件"
    else:
        cross = []
        source = ""
    if len(cross) != len(set(cross)):
        raise PolicyError(f"cross_check 有重复项: {', '.join(cross)}")
    if primary in cross:
        raise PolicyError(f"cross_check 不得与主类型检查器 {primary} 重名")
    return tuple(cross), source


def _resolve_type_plan(
    args: argparse.Namespace, policy: Policy, files: list[str], cwd: Path
) -> TypePlan:
    """解析唯一主类型检查器与交叉检查：CLI > 策略文件 > 项目配置 > 可用性回退。

    同目录出现多种声明即冲突退 1，不按顺序猜；声明的主工具缺失也不换成别的工具。
    """
    primary, primary_source = _resolve_primary(args, policy, files, cwd)
    cross, cross_source = _resolve_cross_check(args, policy, primary)
    return TypePlan(
        primary=primary,
        primary_source=primary_source,
        cross=cross,
        cross_source=cross_source,
    )


def _policy_complexity_sources(policy: Policy) -> tuple[str, str]:
    """策略是否真的改过模式 / 阈值：决定报告里的来源写「策略文件」还是「默认」。"""
    mode_source = (
        "策略文件" if policy.path and policy.complexity_mode != "block" else "默认"
    )
    limits_changed = (
        policy.complexity_new_limit != COMPLEXITY_NEW_LIMIT
        or policy.complexity_legacy_limit != COMPLEXITY_LEGACY_LIMIT
    )
    limit_source = "策略文件" if policy.path and limits_changed else "默认"
    return mode_source, limit_source


def _cli_complexity_mode(args: argparse.Namespace, default: str) -> tuple[str, str]:
    """CLI 复杂度模式覆盖；未给时沿用策略 / 默认。"""
    if args.complexity_report_only:
        return "report-only", "--complexity-report-only"
    if args.complexity_block:
        return "block", "--complexity-block"
    return default, ""


def _cli_complexity_limit(value: object, flag: str) -> int | None:
    """CLI 阈值覆盖必须为正整数；未给返回 None。"""
    if value is None:
        return None
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise PolicyError(f"{flag} 必须是正整数，实际: {value!r}")
    return value


def _resolve_complexity_policy(
    args: argparse.Namespace, policy: Policy
) -> ComplexityPolicy:
    """合并 CLI 覆盖与策略 / 默认，并校验放宽必须带理由、阈值关系合法。"""
    mode_source, limit_source = _policy_complexity_sources(policy)
    mode = policy.complexity_mode
    cli_mode, cli_mode_source = _cli_complexity_mode(args, mode)
    if cli_mode_source:
        mode, mode_source = cli_mode, cli_mode_source
    new_limit = policy.complexity_new_limit
    legacy_limit = policy.complexity_legacy_limit
    cli_new = _cli_complexity_limit(args.complexity_new_limit, "--complexity-new-limit")
    cli_legacy = _cli_complexity_limit(
        args.complexity_legacy_limit, "--complexity-legacy-limit"
    )
    if cli_new is not None:
        new_limit, limit_source = cli_new, "--complexity-new-limit"
    if cli_legacy is not None:
        legacy_limit = cli_legacy
        limit_source = (
            "--complexity-new-limit / --complexity-legacy-limit"
            if cli_new is not None
            else "--complexity-legacy-limit"
        )
    reason = policy.complexity_reason
    reason_source = "策略文件" if policy.complexity_reason else ""
    if args.complexity_reason is not None:
        reason = str(args.complexity_reason).strip()
        reason_source = "--complexity-reason"
    if new_limit > legacy_limit:
        raise PolicyError(
            f"新代码阈值（{new_limit}）不得大于存量阈值（{legacy_limit}）"
        )
    relaxed = (
        mode == "report-only"
        or new_limit > COMPLEXITY_NEW_LIMIT
        or legacy_limit > COMPLEXITY_LEGACY_LIMIT
    )
    if relaxed and not reason:
        raise PolicyError(
            "放宽复杂度门禁必须写明理由：用 --complexity-reason 或策略 complexity.reason 说明"
        )
    return ComplexityPolicy(
        mode=mode,
        new_limit=new_limit,
        legacy_limit=legacy_limit,
        reason=reason,
        mode_source=mode_source,
        limit_source=limit_source,
        reason_source=reason_source,
        exemptions=policy.complexity_exemptions,
    )


def _describe_complexity_policy(policy: ComplexityPolicy) -> str:
    """复杂度模式行：明示模式、生效阈值、理由与来源；默认也说明为何继续阻断。"""
    default_gate = (
        policy.mode == "block"
        and policy.new_limit == COMPLEXITY_NEW_LIMIT
        and policy.legacy_limit == COMPLEXITY_LEGACY_LIMIT
    )
    if policy.mode == "report-only":
        mode_text = "仅报告（不阻断）"
    elif default_gate:
        mode_text = "默认阻断"
    else:
        mode_text = "阻断"
    head = f"{mode_text} → 新代码 >{policy.new_limit} / 存量 >{policy.legacy_limit}"
    if policy.reason:
        tail = f"理由：{policy.reason}"
    elif default_gate:
        tail = "默认沿用既有 8/12 门禁，不静默放松；放宽必须显式配置 / 开关并写明理由"
    else:
        tail = "（未提供理由）"
    sources = f"模式: {policy.mode_source}；阈值: {policy.limit_source}"
    if policy.reason_source:
        sources += f"；理由: {policy.reason_source}"
    return f"{head}；{tail}；来源：{sources}"


def _print_policy_notes(
    path: Path | None,
    type_plan: TypePlan | None,
    complexity: ComplexityPolicy,
    has_py: bool,
) -> None:
    """打印策略来源 / 主类型检查器 / 复杂度模式，让放宽与选择在报告里可见。"""
    if path is not None:
        print(f"策略文件: {path}")
    if type_plan is not None:
        print(f"类型主检查器: {type_plan.primary}（来源：{type_plan.primary_source}）")
        if type_plan.cross:
            print(
                f"交叉检查: {', '.join(type_plan.cross)}（来源：{type_plan.cross_source}）"
            )
    if has_py:
        print(f"复杂度策略: {_describe_complexity_policy(complexity)}")


def _build_ruff_checks(
    ruff: str, py_files: list[str], fast: bool, respect_config: bool
) -> list[Check]:
    """ruff check + format --check；respect_config 时不传兜底参数，以项目配置为准。"""
    # 默认隔离：ruff 用 --no-cache（它默认会往 CWD 写 .ruff_cache）
    ruff_nocache = () if fast else ("--no-cache",)
    check_args: tuple[str, ...] = ("check",)
    if not respect_config:
        check_args += (
            "--select",
            RUFF_SELECT,
            "--ignore",
            RUFF_IGNORE,
            "--line-length",
            RUFF_LINE_LENGTH,
        )
    return [
        _make_check("ruff", ruff, (*check_args, *ruff_nocache, *py_files)),
        _make_check("ruff", ruff, ("format", "--check", *ruff_nocache, *py_files)),
    ]


def _build_type_checks(
    level: str,
    py_files: list[str],
    exe: dict[str, str | None],
    temp_root: Path,
    fast: bool,
    cwd: Path,
    project_scope: bool,
    type_plan: TypePlan | None,
) -> list[Check]:
    """按类型计划只构造主检查器（+ 显式 cross_check）；--project-scope 时扫整个项目。

    旧版按级别自动累加 ty + pyrefly + pyright + mypy；现在不再堆叠：
    多工具只在 --cross-check / 策略 cross_check 下出现。L4 只有 mypy 被选中时沿用
    --strict，其他主检查器的严格度交给项目自身配置；--project-scope 仍为显式 opt-in，
    抓「改公共签名破坏下游调用方」这类单文件检查必然漏报的问题；ruff 与 bash 仍只查改动文件。
    """
    if type_plan is None:
        return []
    type_target: tuple[str, ...] = (str(cwd),) if project_scope else tuple(py_files)
    checks: list[Check] = []
    for tool in (type_plan.primary, *type_plan.cross):
        exe_path = exe.get(tool)
        if not exe_path:
            continue
        if tool in ("ty", "pyrefly"):
            checks.append(_make_check(tool, exe_path, ("check", *type_target)))
        elif tool == "pyright":
            checks.append(_make_check(tool, exe_path, type_target, PYRIGHT_ENV))
        elif tool == "mypy":
            # 默认隔离：mypy 用临时 cache-dir，避免写项目；L4 沿用 --strict，其他级别由项目配置
            mypy_cache: tuple[str, ...] = (
                () if fast else ("--cache-dir", str(temp_root / "mypy"))
            )
            strict: tuple[str, ...] = ("--strict",) if level == "L4" else ()
            checks.append(
                _make_check(tool, exe_path, (*strict, *mypy_cache, *type_target))
            )
    return checks


def _build_shell_checks(sh_files: list[str]) -> list[Check]:
    """bash -n 语法检查；shellcheck 存在则加跑（可选增强，缺失不影响判定）。"""
    if not sh_files:
        return []
    checks: list[Check] = []
    shell = _tool_path(SHELL_TOOL)
    if shell:
        checks.append(_make_check(SHELL_TOOL, shell, ("-n", *sh_files)))
        shellcheck = _tool_path("shellcheck")
        if shellcheck:
            checks.append(_make_check("shellcheck", shellcheck, (*sh_files,)))
    return checks


def _build_security_check(bandit: str, py_files: list[str]) -> Check:
    """bandit 源码安全扫描。

    目标就是本次改动的 .py，不传 -r .：全仓扫描会把存量问题一起倒出来，
    而本技能的契约是「只校验本次改动」。代价是 .bandit 配置只在 -r 时自动加载，
    项目级 bandit 配置不生效——用 --severity-level medium 兜住最常见的低危噪音。
    """
    return _make_check(
        SECURITY_TOOL,
        bandit,
        (
            "--format",
            "json",
            "--severity-level",
            BANDIT_SEVERITY,
            "--confidence-level",
            BANDIT_CONFIDENCE,
            *py_files,
        ),
    )


def _resolve_deps_source(root: Path) -> tuple[str, ...] | None:
    """探测依赖来源，返回 pip-audit 的目标参数；找不到来源时返回 None。

    必须显式给来源：裸跑 pip-audit 审计的是它自己所在的隔离环境，
    会输出「没发现漏洞」的假绿。
    """
    for name in DEPS_LOCK_NAMES:
        if (root / name).is_file():
            return ("--locked", str(root))
    requirements: list[str] = []
    for pattern in DEPS_REQUIREMENT_GLOBS:
        requirements.extend(sorted(str(item) for item in root.glob(pattern)))
    if not requirements:
        return None
    args: list[str] = []
    for item in requirements:
        args.extend(("-r", item))
    return tuple(args)


def _build_deps_check(pip_audit: str, target: tuple[str, ...]) -> Check:
    """pip-audit 依赖漏洞审计。

    --strict 让依赖收集失败也整体失败，不静默放过；退出码 1 同时表示
    「有漏洞」与「跑挂了」，所以判定一律以 JSON 解析结果为准。
    """
    return _make_check(
        DEPS_TOOL,
        pip_audit,
        ("--format", "json", "--progress-spinner", "off", "--strict", *target),
    )


def _build_complexity_check(
    ruff: str, py_files: list[str], fast: bool, policy: ComplexityPolicy
) -> Check:
    """C901 复杂度：按生效阈值里较低的那个先跑，超出的部分再由 diff 区分存量与新增。

    阈值判定不能交给 ruff 的退出码：存量 8~12 的函数要放过，只有新代码 >8
    或存量 >12 才算问题，因此单独成一条 check 并在结果里二次裁决。
    策略可能把某一侧调得更严：取 min(new_limit, legacy_limit) 才不漏掉更严一侧的命中。
    """
    nocache = () if fast else ("--no-cache",)
    threshold = min(policy.new_limit, policy.legacy_limit)
    return _make_check(
        COMPLEXITY_LABEL,
        ruff,
        (
            "check",
            "--select",
            COMPLEXITY_RULE,
            "--config",
            f"lint.mccabe.max-complexity={threshold}",
            "--output-format",
            "concise",
            *nocache,
            *py_files,
        ),
    )


def _build_checks(
    level: str,
    py_files: list[str],
    sh_files: list[str],
    exe: dict[str, str | None],
    temp_root: Path,
    fast: bool,
    cwd: Path,
    project_scope: bool = False,
    respect_ruff_config: bool = False,
    deps_target: tuple[str, ...] | None = None,
    type_plan: TypePlan | None = None,
    complexity_policy: ComplexityPolicy | None = None,
) -> list[Check]:
    """按级别、已开启的轴与实际可用工具构造校验命令清单；不可用的工具自然缺席。

    两个正交轴不额外传布尔开关：`exe` 里有没有对应的可执行文件，就代表该轴是否开启
    （`_needed_tools` 只在开关打开时才把工具名加进探测清单）。
    """
    policy = complexity_policy or ComplexityPolicy()
    checks: list[Check] = []
    ruff = exe.get("ruff")
    if py_files and ruff:
        checks.extend(_build_ruff_checks(ruff, py_files, fast, respect_ruff_config))
        checks.append(_build_complexity_check(ruff, py_files, fast, policy))
        checks.extend(
            _build_type_checks(
                level, py_files, exe, temp_root, fast, cwd, project_scope, type_plan
            )
        )
    elif py_files:
        # 有 .py 改动却没有 ruff：用解释器自带的 py_compile 保住语法底线
        checks.append(_make_py_compile_check(py_files, temp_root))
    checks.extend(_build_shell_checks(sh_files))
    # 安全轴只扫本次改动的 .py；没有 .py 改动时无对象可扫，由调用方给出提示
    bandit = exe.get(SECURITY_TOOL)
    if py_files and bandit:
        checks.append(_build_security_check(bandit, py_files))
    # 依赖轴与文件改动无关：只改了 lock 文件时它照样要跑
    pip_audit = exe.get(DEPS_TOOL)
    if deps_target is not None and pip_audit:
        checks.append(_build_deps_check(pip_audit, deps_target))
    return checks


def _is_untracked(git_exe: str, repo: Path, relative: str) -> bool:
    """文件是否尚未进入 HEAD；新增/未跟踪文件整file都算本次改动。"""
    probe = _run((git_exe, "cat-file", "-e", f"HEAD:{relative}"), repo)
    return probe.code != 0


def _spans_from_diff(git_exe: str, repo: Path, relative: str) -> list[tuple[int, int]]:
    """解析 `git diff -U0` 的块头，得到该文件的新增行区间。"""
    spans: list[tuple[int, int]] = []
    diff = _git_lines(
        git_exe, ("diff", "-U0", "--no-color", "HEAD", "--", relative), repo
    )
    for line in diff:
        match = HUNK_HEADER.match(line)
        if match is None:
            continue
        start = int(match.group("start"))
        count = int(match.group("count") or 1)
        if count > 0:
            spans.append((start, start + count - 1))
    return spans


def _file_spans(
    cwd: Path, git_exe: str, repo: Path, name: str
) -> list[tuple[int, int]]:
    """单个文件的改动行区间；不在仓库内返回空，未跟踪文件整file算改动。"""
    absolute = Path(name)
    if not absolute.is_absolute():
        absolute = (cwd / name).resolve()
    try:
        relative = absolute.relative_to(repo).as_posix()
    except ValueError:
        return []
    spans = _spans_from_diff(git_exe, repo, relative)
    if not spans and _is_untracked(git_exe, repo, relative):
        return [(1, sys.maxsize)]
    return spans


def _changed_line_ranges(
    cwd: Path, git_exe: str | None, files: list[str]
) -> dict[str, list[tuple[int, int]]]:
    """取每个文件本次新增/修改的行区间，键为传入的路径原文（与 ruff 输出一致）。

    取不到 diff（非 git、路径不在仓库内、改动已提交）时返回空区间，调用方据此
    退化为存量口径，不会误判成"新代码"。
    """
    if git_exe is None or not files:
        return {}
    top_level = _git_lines(git_exe, ("rev-parse", "--show-toplevel"), cwd)
    if not top_level:
        return {}
    repo = Path(top_level[0])
    return {name: _file_spans(cwd, git_exe, repo, name) for name in files}


def _render_complexity(
    new_hits: list[tuple[str, int, int]],
    legacy_hits: list[tuple[str, int, int]],
    tolerated: int,
    exempted: list[tuple[str, int, int, str, str]],
    missed: tuple[ComplexityExemption, ...],
    policy: ComplexityPolicy,
) -> str:
    """把复杂度裁决结果渲染成固定三段，外加豁免明细与未命中告警。"""
    lines = [
        f"新代码超限（>{policy.new_limit}）{len(new_hits)} 处"
        + (
            ": "
            + "；".join(
                f"{path}:{line} 复杂度 {value}" for path, line, value in new_hits
            )
            if new_hits
            else ""
        ),
        f"存量超限（>{policy.legacy_limit}）{len(legacy_hits)} 处"
        + (
            ": "
            + "；".join(
                f"{path}:{line} 复杂度 {value}" for path, line, value in legacy_hits
            )
            if legacy_hits
            else ""
        ),
        f"存量容忍（{policy.new_limit}~{policy.legacy_limit}）{tolerated} 处",
    ]
    if exempted:
        lines.append(
            f"已豁免（{len(exempted)} 处）: "
            + "；".join(
                f"{path}:{line} 复杂度 {value}（函数 `{name}`，理由：{reason}）"
                for path, line, value, name, reason in exempted
            )
        )
    if missed:
        lines.append(
            "豁免未命中（可能是改名 / 已清理）: "
            + "；".join(
                f"{item.file} 函数 `{item.function}`（理由：{item.reason}）"
                for item in missed
            )
        )
    return "\n".join(lines)


def _parse_complexity_findings(detail: str) -> list[tuple[str, int, int, str]]:
    """从 ruff concise 输出里取出 (路径, 行号, 复杂度, 函数名)。"""
    findings: list[tuple[str, int, int, str]] = []
    for line in detail.splitlines():
        match = C901_LINE.match(line.strip())
        if match is not None:
            findings.append(
                (
                    match.group("path"),
                    int(match.group("line")),
                    int(match.group("value")),
                    match.group("name"),
                )
            )
    return findings


def _normalized_target(path: str, cwd: Path) -> str:
    """把 ruff 输出的路径归一到绝对路径（Windows 下忽略大小写），供豁免精确匹配。"""
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = cwd / candidate
    return os.path.normcase(str(candidate.resolve()))


def _classify_complexity(
    findings: list[tuple[str, int, int, str]],
    ranges: dict[str, list[tuple[int, int]]],
    cwd: Path,
    policy: ComplexityPolicy,
) -> tuple[
    list[tuple[str, int, int]],
    list[tuple[str, int, int]],
    int,
    list[tuple[str, int, int, str, str]],
    tuple[ComplexityExemption, ...],
]:
    """把命中分成 (新代码超限, 存量超限, 存量容忍数, 已豁免, 未命中的例外)。"""
    new_hits: list[tuple[str, int, int]] = []
    legacy_hits: list[tuple[str, int, int]] = []
    exempted: list[tuple[str, int, int, str, str]] = []
    tolerated = 0
    by_key = {(item.abs_path, item.function): item for item in policy.exemptions}
    matched: set[tuple[str, str]] = set()
    for path, line, value, name in findings:
        key = (_normalized_target(path, cwd), name)
        exemption = by_key.get(key)
        if exemption is not None:
            exempted.append((path, line, value, name, exemption.reason))
            matched.add(key)
            continue
        spans = ranges.get(path, [])
        if any(start <= line <= end for start, end in spans):
            if value > policy.new_limit:
                new_hits.append((path, line, value))
            else:
                tolerated += 1
        elif value > policy.legacy_limit:
            legacy_hits.append((path, line, value))
        else:
            tolerated += 1
    missed = tuple(
        item
        for item in policy.exemptions
        if (item.abs_path, item.function) not in matched
    )
    return new_hits, legacy_hits, tolerated, exempted, missed


def _finalize_complexity(
    outcome: CheckOutcome, cwd: Path, policy: ComplexityPolicy | None = None
) -> CheckOutcome:
    """按新代码 / 存量双阈值重判 C901 结果，并替换成可读的三段式输出。

    默认 8/12 与旧版一致；策略与 CLI 可改阈值 / 仅报告 / 精确豁免，但放宽必有理由。
    改动过的函数按新代码阈值，同一次改动里没碰过的存量函数放宽到 legacy_limit；
    取不到 diff 信息时一律按存量口径，避免把老函数误判成新代码而制造噪音。
    """
    active = policy or ComplexityPolicy()
    findings = _parse_complexity_findings(outcome.detail)
    if not findings:
        if outcome.passed:
            # 无命中时 ruff 的成功输出（All checks passed!）对读者没有信息量
            return CheckOutcome(
                check=outcome.check,
                passed=True,
                detail=(
                    f"无超限（新代码 >{active.new_limit} / "
                    f"存量 >{active.legacy_limit}）"
                ),
            )
        # ruff 自身报错（例如文件找不到）：原样保留，别把真实错误吞掉
        return outcome
    ranges = _changed_line_ranges(
        cwd, _tool_path(GIT), [path for path, _, _, _ in findings]
    )
    new_hits, legacy_hits, tolerated, exempted, missed = _classify_complexity(
        findings, ranges, cwd, active
    )
    detail = _render_complexity(
        new_hits, legacy_hits, tolerated, exempted, missed, active
    )
    if tolerated and not new_hits and not legacy_hits:
        detail += (
            f"\n存量函数放宽到 {active.legacy_limit}；改动过的函数卡 {active.new_limit}"
        )
    violations = len(new_hits) + len(legacy_hits)
    if active.mode == "report-only":
        if violations:
            detail += f"\n仅报告模式：{violations} 处超限未阻断"
        return CheckOutcome(
            check=outcome.check, passed=True, detail=detail, advisory=violations
        )
    return CheckOutcome(check=outcome.check, passed=violations == 0, detail=detail)


def _extract_json(text: str) -> object | None:
    """从可能夹着日志的输出里取出最外层 JSON 对象；取不到返回 None。"""
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        # 先落到 object 再返回：json.loads 的返回类型是 Any，
        # 直接 return 会让 mypy --strict 报 no-any-return
        parsed: object = json.loads(text[start : end + 1])
    except ValueError:
        return None
    return parsed


def _finalize_security(outcome: CheckOutcome) -> CheckOutcome:
    """bandit 的判定不看退出码：解析 JSON 后自行裁决，与复杂度检查同一原则。"""
    payload = _extract_json(outcome.detail)
    results = payload.get("results") if isinstance(payload, dict) else None
    if not isinstance(results, list):
        # bandit 自身报错（参数错、文件找不到）：原样保留，别把真实错误吞掉
        return outcome
    if not results:
        return CheckOutcome(
            check=outcome.check,
            passed=True,
            detail=(
                f"无 {BANDIT_SEVERITY} 及以上的安全问题"
                f"（严重度 / 置信度均 ≥ {BANDIT_CONFIDENCE}）"
            ),
        )
    lines = [f"{len(results)} 处 {BANDIT_SEVERITY} 及以上问题："]
    for item in results:
        if not isinstance(item, dict):
            continue
        lines.append(
            f"{item.get('filename')}:{item.get('line_number')} "
            f"{item.get('test_id')} "
            f"[{item.get('issue_severity')}/{item.get('issue_confidence')}] "
            f"{item.get('issue_text')}"
        )
    return CheckOutcome(check=outcome.check, passed=False, detail="\n".join(lines))


def _unique_vuln_ids(vulns: object) -> list[str]:
    """取出漏洞 ID 并去重。

    pip-audit 会对同一漏洞重复列出（同一个 ID 在一个依赖下出现两次很常见），
    原样打印会把一行撑成一屏。
    """
    ids: list[str] = []
    if not isinstance(vulns, list):
        return ids
    for vuln in vulns:
        if not isinstance(vuln, dict):
            continue
        identifier = vuln.get("id")
        if identifier and str(identifier) not in ids:
            ids.append(str(identifier))
    return ids


def _deps_gap_hint(detail: str) -> str:
    """按输出内容给出未执行的原因。

    认得出「环境坏了」就给可操作的补救；认不出只列可能原因，不硬猜一个——
    猜错原因比不给原因更坏。
    """
    if any(marker in detail for marker in DEPS_ENV_BROKEN_MARKERS):
        return DEPS_ENV_BROKEN_HINT
    return DEPS_UNPARSABLE_HINT


def _finalize_deps(outcome: CheckOutcome) -> CheckOutcome:
    """pip-audit 的退出码 1 同时表示「有漏洞」与「跑挂了」，必须解析 JSON 区分。

    解析不出 JSON 说明审计根本没跑成，记为 gap：既不算通过，也不写成「失败」。
    """
    payload = _extract_json(outcome.detail)
    deps = payload.get("dependencies") if isinstance(payload, dict) else None
    if not isinstance(deps, list):
        return CheckOutcome(
            check=outcome.check,
            passed=False,
            gap=True,
            detail=f"{outcome.detail or '(无输出)'}\n\n{_deps_gap_hint(outcome.detail)}",
        )
    vulnerable = [item for item in deps if isinstance(item, dict) and item.get("vulns")]
    if not vulnerable:
        return CheckOutcome(
            check=outcome.check,
            passed=True,
            detail=f"审计 {len(deps)} 个依赖，未发现已知漏洞",
        )
    lines = [f"{len(vulnerable)} 个依赖存在已知漏洞："]
    for item in vulnerable:
        ids = "、".join(_unique_vuln_ids(item["vulns"]))
        fixes = "、".join(str(version) for version in item.get("fix_versions") or [])
        suffix = f"（修复版本: {fixes}）" if fixes else ""
        lines.append(f"{item.get('name')} {item.get('version')}: {ids}{suffix}")
    return CheckOutcome(check=outcome.check, passed=False, detail="\n".join(lines))


def _execute(check: Check, cwd: Path) -> CheckOutcome:
    """执行单条校验命令。"""
    env = {**os.environ, **dict(check.env)} if check.env else None
    result = _run(check.argv, cwd, env)
    return CheckOutcome(check=check, passed=result.code == 0, detail=result.output)


def _install_missing(tools: list[str], cwd: Path, uv_exe: str) -> None:
    """在调用方已获用户授权的前提下，用 uv 逐个安装工具。

    不返回安装结果：调用方随后重新探测工具，一律以探测结果为准。
    """
    for tool in tools:
        print(f"安装缺失工具（需联网）: uv tool install {tool} --upgrade")
        result = _run((uv_exe, "tool", "install", tool, "--upgrade"), cwd)
        if result.code != 0:
            print(f"  安装失败: {result.output or 'unknown error'}")


def _print_probe(exe: dict[str, str | None]) -> None:
    """打印工具清单。"""
    print("工具清单:")
    for tool, path in exe.items():
        print(
            f"  {tool:<9} {MARK_OK} {path}"
            if path
            else f"  {tool:<9} {MARK_SKIP} 未安装"
        )


def _print_outcome(outcome: CheckOutcome) -> None:
    """打印单条失败校验的详情。"""
    print(f"\n--- 失败: {outcome.check.label} ---")
    print(outcome.detail or "(无输出)")


def _report_sections(outcomes: list[CheckOutcome]) -> None:
    """逐条打印失败详情、未校验原因，以及通过时也必须露出的口径信息。"""
    for outcome in outcomes:
        if outcome.gap:
            # 没能真正跑成的校验：单独成段，别混进「失败」被读成代码有问题
            print(f"\n--- 未校验: {outcome.check.label} ---")
            print(outcome.detail or "(无输出)")
        elif not outcome.passed:
            _print_outcome(outcome)
        elif outcome.check.tool == COMPLEXITY_LABEL and outcome.advisory:
            print("\n--- complexity（仅报告，不阻断） ---")
            print(outcome.detail or "(无输出)")
        elif outcome.check.tool in (COMPLEXITY_LABEL, SECURITY_TOOL, DEPS_TOOL):
            # 通过时也打印：让「存量容忍了几处」「扫了多少依赖」可见，否则口径等于隐形
            print(f"\n--- {outcome.check.tool} ---")
            print(outcome.detail or "(无输出)")


def _report_missing(hard: list[str], degraded: list[str]) -> None:
    """打印缺失工具与补装提示：默认只提示，不安装、不联网。"""
    missing = [*hard, *degraded]
    uv_missing = [tool for tool in missing if tool not in NON_UV_TOOLS]
    if uv_missing:
        hint = ", ".join(
            f"{tool} → uv tool install {tool} --upgrade" for tool in uv_missing
        )
        print(f"缺失工具: {hint}")
    if SHELL_TOOL in missing:
        print(
            f"缺失工具: {SHELL_TOOL} → 需自行安装 bash（Git Bash / WSL 等），uv 无法代装"
        )
    if missing:
        print(
            "  本次未安装（默认不联网）：对应校验按未校验处理，检查强度不足；"
            "需要代装加 --install-missing"
        )


def _report_verdict(
    label: str,
    outcomes: list[CheckOutcome],
    degraded: list[str],
    hard: list[str],
    notes: tuple[str, ...],
) -> bool:
    """裁决并打印 verify 行；未真正执行的校验一律不得算通过。"""
    if not outcomes:
        print("verify: 未校验 — 没有任何校验被真实执行，不得视为已通过")
        return False
    failed = [item for item in outcomes if not item.passed and not item.gap]
    if failed:
        print(f"verify: 失败 — {len(failed)} 项校验未通过")
        return False
    if hard:
        print(
            f"verify: 未通过 — 必需工具缺失: {', '.join(hard)}（不可降级），不得视为已通过"
        )
        return False
    gaps = [item for item in outcomes if item.gap]
    if degraded or gaps or notes:
        reasons: list[str] = []
        if degraded:
            reasons.append(f"{', '.join(degraded)} 缺失")
        if gaps:
            reasons.append(
                f"{', '.join(item.check.tool for item in gaps)} 未能真正执行"
            )
        reasons.extend(notes)
        print(
            f"verify: 未完全通过 — {'；'.join(reasons)}，对应校验未真正执行，不得视为已通过"
        )
        return False
    advisories = [
        item
        for item in outcomes
        if item.check.tool == COMPLEXITY_LABEL and item.advisory
    ]
    if advisories:
        unblocked = sum(item.advisory for item in advisories)
        print(
            f"verify: 通过 — 复杂度仅报告（{unblocked} 处超限未阻断），"
            f"其余校验通过 ({label})"
        )
        return True
    print(f"verify: 全部通过 ({label})")
    return True


def _report(
    label: str,
    outcomes: list[CheckOutcome],
    degraded: list[str],
    hard: list[str],
    notes: tuple[str, ...] = (),
) -> bool:
    """打印汇总，返回本次校验是否全部真实执行且通过。

    notes 放「工具在、但这次没有可审对象」这类原因（如依赖轴找不到 lock 文件）；
    它们不能混进 degraded——那里会被拼成 `uv tool install <名字>` 的安装提示。
    """
    print(f"后置校验 {label}")
    if outcomes:
        marks = " | ".join(
            f"{item.check.tool} {MARK_OK if item.passed else MARK_WARN}"
            for item in outcomes
        )
        print(f"执行: {marks}")
    _report_sections(outcomes)
    _report_missing(hard, degraded)
    return _report_verdict(label, outcomes, degraded, hard, notes)


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description="改动分级后置校验")
    parser.add_argument(
        "--level", choices=sorted(LEVEL_TOOLS), help="本次改动适用的校验级别"
    )
    parser.add_argument(
        "--files", nargs="+", default=None, help="显式指定文件，默认自动发现改动"
    )
    parser.add_argument(
        "--fast", action="store_true", help="使用项目缓存换取增量速度（默认隔离缓存）"
    )
    parser.add_argument(
        "--project-scope",
        action="store_true",
        help="类型工具改扫整个项目目录（L3/L4 公共接口变更时用，防漏报下游调用方）",
    )
    parser.add_argument(
        "--security",
        action="store_true",
        help="叠加 bandit 源码安全扫描（只扫本次改动的 .py，medium 及以上）",
    )
    parser.add_argument(
        "--deps",
        action="store_true",
        help="叠加 pip-audit 依赖漏洞审计（需 lock 文件或 requirements*.txt，需联网）",
    )
    parser.add_argument(
        "--type-checker",
        choices=TYPE_CHECKER_CHOICES,
        help="本次运行的主类型检查器（仅 L2–L4）；缺省按策略 / 项目配置 / 可用性回退解析",
    )
    parser.add_argument(
        "--cross-check",
        action="append",
        choices=TYPE_CHECKER_CHOICES,
        help="（可重复）额外叠加的类型检查器，仅 L2–L4；必须真实执行，缺失即降级",
    )
    parser.add_argument(
        "--config",
        help=f"显式指定策略 JSON（相对 cwd）；缺省从 cwd 向上找 {POLICY_FILENAME}",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--complexity-report-only",
        action="store_true",
        help="复杂度仅报告、不阻断；放宽必须由 --complexity-reason 写明理由",
    )
    mode_group.add_argument(
        "--complexity-block",
        action="store_true",
        help="复杂度阻断（覆盖策略 mode）",
    )
    parser.add_argument(
        "--complexity-new-limit",
        type=int,
        help=f"改动函数复杂度阈值（默认 {COMPLEXITY_NEW_LIMIT}；放宽须写明理由）",
    )
    parser.add_argument(
        "--complexity-legacy-limit",
        type=int,
        help=f"存量函数复杂度阈值（默认 {COMPLEXITY_LEGACY_LIMIT}；放宽须写明理由）",
    )
    parser.add_argument(
        "--complexity-reason",
        help="复杂度放宽 / 仅报告的理由（也覆盖策略 complexity.reason）",
    )
    parser.add_argument("--probe", action="store_true", help="只打印工具清单后退出")
    parser.add_argument(
        "--install-missing",
        action="store_true",
        help="经用户同意后联网安装缺失工具（默认只提示、不安装）",
    )
    args = parser.parse_args(argv)
    if not args.probe and not args.level:
        parser.error("需要 --level，或用 --probe 只查看工具清单")
    return args


def _collect_files(
    args: argparse.Namespace, cwd: Path, git_exe: str | None
) -> tuple[list[str], list[str], int]:
    """按优先级收集待校验文件：--files 优先，否则从 git 发现；附带跳过的删除数。"""
    if args.files:
        py_files, sh_files = _explicit_files(cwd, args.files)
        return py_files, sh_files, 0
    if git_exe is None:
        return [], [], 0
    return discover_changed_files(cwd, git_exe)


def _resolve_missing(
    tools: list[str], cwd: Path, install_missing: bool
) -> dict[str, str | None]:
    """探测工具；在获授权时尝试用 uv 补齐，返回最终探测结果。"""
    exe = _probe(tuple(tools))
    installable = [
        tool for tool in tools if exe[tool] is None and tool not in NON_UV_TOOLS
    ]
    if not installable or not install_missing:
        return exe
    uv_exe = _tool_path(UV)
    if uv_exe is None:
        print("缺少 uv，无法安装校验工具链；请自行安装 uv 后重试")
        return exe
    _install_missing(installable, cwd, uv_exe)
    return _probe(tuple(tools))


def _force_utf8_stdout() -> None:
    """在 Windows 控制台强制 UTF-8 输出，避免非 ASCII 标记触发编码错误。"""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _handle_empty_changes(
    args: argparse.Namespace, py_files: list[str], sh_files: list[str], skipped: int
) -> int | None:
    """无适用文件时的裁决：打印结论并返回退出码；仍有适用文件时返回 None。"""
    if py_files or sh_files:
        return None
    if args.deps:
        # 依赖轴的对象是 lock / requirements，与 .py / .sh 改动无关，不能在这里早退
        print("本次无 .py / .sh 改动，仅执行 --deps 依赖审计")
        return None
    if skipped:
        # 改动仅为删除：本就没有静态校验对象，不是校验缺口，不算失败
        print("改动均为删除文件，无静态校验对象")
        print("verify: 通过 (无适用校验对象)")
        return 0
    if args.files:
        print(f"--files 传入的 {len(args.files)} 个路径中不含 .py / .sh 文件")
    else:
        print("未发现改动的 .py / .sh 文件（若改动已提交，请用 --files 显式指定）")
    print("verify: 未校验 — 不得视为已通过")
    return 1


def _print_mode_notes(
    args: argparse.Namespace, py_files: list[str], sh_files: list[str], cwd: Path
) -> tuple[Path, bool]:
    """打印本次运行的开关状态；返回 (校验工作目录, 是否启用项目自带 ruff 配置)。"""
    if args.project_scope:
        print("类型工具按项目级扫描（--project-scope）：可能连带暴露项目存量类型错误")
    if sh_files and _tool_path("shellcheck") is None:
        print(
            "可选增强: shellcheck 未安装，shell 校验仅 bash -n（不影响判定，可自行安装后重跑）"
        )
    if sh_files and shutil.which(SHELL_TOOL) is None and _tool_path(SHELL_TOOL):
        print(
            f"bash 不在 PATH，已回退到 {_tool_path(SHELL_TOOL)}"
            "（把该目录加进 PATH 可让其他工具也用上）"
        )
    config_root = _config_root_for(cwd, py_files)
    if config_root is not None:
        print(
            "检测到项目自带 ruff 配置（pyproject.toml / ruff.toml），不使用脚本兜底参数"
        )
    tool_root = config_root or cwd
    if tool_root != cwd:
        print(
            f"校验工作目录改为配置所在目录 {tool_root}"
            "（ruff 的 per-file-ignores 按相对工作目录的路径匹配）"
        )
    return tool_root, config_root is not None


def _finalize_outcome(
    outcome: CheckOutcome, cwd: Path, complexity_policy: ComplexityPolicy | None = None
) -> CheckOutcome:
    """按工具分派二次裁决。

    这三条都不看退出码，改由解析输出后自行判定：复杂度要分新代码与存量两档，
    bandit 命中即非零，pip-audit 的非零同时表示「有漏洞」与「跑挂了」。
    """
    if outcome.check.tool == COMPLEXITY_LABEL:
        return _finalize_complexity(outcome, cwd, complexity_policy)
    if outcome.check.tool == SECURITY_TOOL:
        return _finalize_security(outcome)
    if outcome.check.tool == DEPS_TOOL:
        return _finalize_deps(outcome)
    return outcome


def _execute_checks(
    args: argparse.Namespace,
    py_files: list[str],
    sh_files: list[str],
    exe: dict[str, str | None],
    cwd: Path,
    respect_ruff_config: bool,
    deps_target: tuple[str, ...] | None = None,
    type_plan: TypePlan | None = None,
    complexity_policy: ComplexityPolicy | None = None,
) -> list[CheckOutcome]:
    """构造并并行执行全部校验命令；临时缓存目录用完即清。"""
    temp_root = Path(tempfile.mkdtemp(prefix="change-linter-"))
    try:
        checks = _build_checks(
            args.level,
            py_files,
            sh_files,
            exe,
            temp_root,
            args.fast,
            cwd,
            args.project_scope,
            respect_ruff_config,
            deps_target,
            type_plan,
            complexity_policy,
        )
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            outcomes = list(pool.map(partial(_execute, cwd=cwd), checks))
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)
    return [_finalize_outcome(item, cwd, complexity_policy) for item in outcomes]


def _axis_label(level: str, has_files: bool, security: bool, deps: bool) -> str:
    """报告头里的级别标注：L 级 + 本次开启的正交轴，让轴是否生效可见。

    没有 .py / .sh 改动时 L 级其实什么都没跑（例如只改了 lock 文件），
    此时不写 L 级，避免被读成「L 级通过了」。
    """
    parts = [level] if has_files else []
    if security:
        parts.append("S")
    if deps:
        parts.append("D")
    return " + ".join(parts) if parts else level


def _prepare_axes(
    args: argparse.Namespace, py_files: list[str], tool_root: Path
) -> tuple[tuple[str, ...] | None, list[str]]:
    """准备两个正交轴：解析依赖来源、判断安全轴有没有可扫对象。

    返回 (pip-audit 目标参数, 未真正执行的原因清单)；后者交给 `_report` 折进结论。
    """
    deps_target: tuple[str, ...] | None = None
    notes: list[str] = []
    if args.deps:
        deps_target = _resolve_deps_source(tool_root)
        if deps_target is None:
            print(
                "依赖轴未校验：未找到 "
                + " / ".join((*DEPS_LOCK_NAMES, "requirements*.txt"))
                + "，无法确定审计对象"
            )
            print(
                "  （裸跑 pip-audit 审计的是它自己的隔离环境，"
                "会给出「没发现漏洞」的假绿）"
            )
            notes.append("依赖轴无审计对象（未找到 lock 文件或 requirements*.txt）")
    if args.security and not py_files:
        print("安全轴未校验：本次没有 .py 改动，bandit 无对象可扫")
        notes.append("安全轴无对象（本次没有 .py 改动）")
    return deps_target, notes


def _files_precheck(args: argparse.Namespace, cwd: Path) -> bool:
    """--files 指定的路径必须存在（相对 cwd 解析）；不合法时打印并返回 False。"""
    if not args.files:
        return True
    absent = [name for name in args.files if not (cwd / name).exists()]
    if not absent:
        return True
    print(f"--files 找不到文件: {', '.join(absent)}")
    print(f"--files 相对当前工作目录解析（{cwd}），也可直接传绝对路径")
    print("verify: 未校验 — 不得视为已通过")
    return False


def _prepare_changed_files(
    args: argparse.Namespace, cwd: Path
) -> tuple[list[str], list[str], int]:
    """收集改动文件；自动发现时排除本技能自身文件并提示删除跳过数。"""
    py_files, sh_files, skipped = _collect_files(args, cwd, _tool_path(GIT))
    if not args.files:
        py_files, removed_py = _drop_own_files(py_files)
        sh_files, removed_sh = _drop_own_files(sh_files)
        if removed_py + removed_sh:
            print(
                f"已排除本技能自身文件 {removed_py + removed_sh} 个"
                "（确需检查请用 --files 显式指定）"
            )
    if skipped:
        print(f"已跳过已删除文件 {skipped} 个（删除属合法改动，无需送检）")
    return py_files, sh_files, skipped


def _type_flags_allowed(args: argparse.Namespace) -> bool:
    """L1 不做类型检查：--type-checker / --cross-check 只在 L2–L4 允许。"""
    if args.level != "L1" or not (args.type_checker or args.cross_check):
        return True
    print("L1 不做类型检查：--type-checker / --cross-check 仅适用于 L2–L4")
    print("verify: 未校验 — 不得视为已通过")
    return False


def _policy_phase(
    args: argparse.Namespace, cwd: Path, py_files: list[str]
) -> tuple[Path | None, ComplexityPolicy, TypePlan | None] | None:
    """解析并校验策略 / 复杂度规则 / 类型计划；非法时打印并返回 None。"""
    try:
        policy_path, policy = _load_policy(args, cwd)
        complexity_policy = _resolve_complexity_policy(args, policy)
        type_plan: TypePlan | None = None
        if py_files and args.level in ("L2", "L3", "L4"):
            type_plan = _resolve_type_plan(args, policy, py_files, cwd)
    except PolicyError as exc:
        print(f"策略配置无效: {exc}")
        print("verify: 未校验 — 不得视为已通过")
        return None
    _print_policy_notes(policy_path, type_plan, complexity_policy, bool(py_files))
    return policy_path, complexity_policy, type_plan


def _type_tools_of(type_plan: TypePlan | None) -> tuple[str, ...]:
    """本次需要探测的类型工具：唯一主检查器 + 显式交叉检查。"""
    if type_plan is None:
        return ()
    return (type_plan.primary, *type_plan.cross)


def main(argv: list[str] | None = None) -> int:
    """入口。"""
    args = _parse_args(argv)
    _force_utf8_stdout()
    cwd = Path.cwd()

    if args.probe:
        _print_probe(_probe(PROBE_TOOLS))
        return 0

    if not _files_precheck(args, cwd):
        return 1

    py_files, sh_files, skipped = _prepare_changed_files(args, cwd)
    empty_verdict = _handle_empty_changes(args, py_files, sh_files, skipped)
    if empty_verdict is not None:
        return empty_verdict

    if not _type_flags_allowed(args):
        return 1

    tool_root, respect_ruff_config = _print_mode_notes(args, py_files, sh_files, cwd)

    plan = _policy_phase(args, cwd, py_files)
    if plan is None:
        return 1
    _, complexity_policy, type_plan = plan

    py_files = _relativize(py_files, tool_root)
    sh_files = _relativize(sh_files, tool_root)
    deps_target, notes = _prepare_axes(args, py_files, tool_root)

    needed = _needed_tools(
        args.level,
        bool(py_files),
        bool(sh_files),
        args.security,
        args.deps,
        _type_tools_of(type_plan),
    )
    exe = _resolve_missing(needed, cwd, args.install_missing)
    missing = [tool for tool in needed if exe[tool] is None]
    hard = [tool for tool in missing if tool in REQUIRED_TOOLS]
    degraded = [tool for tool in missing if tool in DEGRADABLE_TOOLS]
    outcomes = _execute_checks(
        args,
        py_files,
        sh_files,
        exe,
        tool_root,
        respect_ruff_config,
        deps_target,
        type_plan,
        complexity_policy,
    )
    label = _axis_label(
        args.level, bool(py_files or sh_files), args.security, args.deps
    )
    return 0 if _report(label, outcomes, degraded, hard, tuple(notes)) else 1


if __name__ == "__main__":
    sys.exit(main())
