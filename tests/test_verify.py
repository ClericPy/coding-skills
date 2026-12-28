#!/usr/bin/env python
"""change-linter 与仓内自检的黑盒回归用例。

在临时 git 仓库里跑真实的 CLI，只断言外部可观察的行为（输出与退出码），
不依赖内部实现细节。

放在仓库根 `tests/` 而不是技能目录内 —— 技能目录会被 `npx skills add` 整包分发给用户。
只用标准库，直接运行即可：

    uv run --no-project tests/test_verify.py            # 默认：跳过慢测
    CS_SLOW=1 uv run --no-project tests/test_verify.py  # 全跑，含联网的集成用例

默认模式先看仓库状态：工作区干净且 HEAD 与上次通过时一致时，打印「无相关改动，跳过」
并 exit 0（`--force` 强制重跑）。慢测（真起外部工具 / 联网）默认跳过并显式计数。
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, TypeVar, cast
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
VERIFY = REPO_ROOT / "skills" / "change-linter" / "scripts" / "verify.py"
VALIDATE = REPO_ROOT / "scripts" / "validate.py"
GIT = shutil.which("git") or ""

CS_SLOW = os.environ.get("CS_SLOW") == "1"
SLOW_REASON = "慢测：真起外部工具或联网；用 CS_SLOW=1 全跑"
STATE_DIR = Path(tempfile.gettempdir()) / "coding-skills-test-state"
F = TypeVar("F", bound=Callable[..., object])


def slow_test(func: F) -> F:
    """标记默认不跑的慢测：真起外部工具或联网，`CS_SLOW=1` 才执行。"""
    wrapped = unittest.skipUnless(CS_SLOW, SLOW_REASON)(func)
    cast(Any, wrapped).__cs_slow__ = True
    return wrapped


def _git(*args: str) -> subprocess.CompletedProcess[str] | None:
    """在仓库根跑一条只读 git 命令；git 缺失时返回 None。"""
    if not GIT:
        return None
    return subprocess.run(  # noqa: S603
        [GIT, *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _state_path() -> Path:
    """每个仓库一个状态文件；放系统临时目录，不污染工作区。"""
    digest = hashlib.sha256(str(REPO_ROOT).encode("utf-8")).hexdigest()[:16]
    return STATE_DIR / f"{digest}.json"


def record_passed_run(head: str) -> None:
    """记下这次通过时的 HEAD，供下次判断有无相关改动。"""
    payload = {
        "repo": str(REPO_ROOT),
        "head": head,
        "slow": CS_SLOW,
        "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        _state_path().write_text(
            json.dumps(payload) + "\n", encoding="utf-8", newline="\n"
        )
    except OSError:
        pass  # 记不上只损失一次早退机会，不影响测试结论


def skip_if_nothing_changed() -> str | None:
    """工作区干净且 HEAD 与上次通过时一致时，返回要打印的跳过理由。"""
    status = _git("status", "--porcelain")
    head_proc = _git("rev-parse", "HEAD")
    if status is None or head_proc is None or head_proc.returncode != 0:
        return None
    if any(line.strip() for line in status.stdout.splitlines()):
        return None
    head = head_proc.stdout.strip()
    try:
        state = json.loads(_state_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if state.get("head") != head:
        return None
    return (
        f"无相关改动，跳过（HEAD {head[:7]} 与上次通过时一致，"
        "skills/ scripts/ tests/ README.md 与根目录模板无 diff）。"
        "强制重跑加 --force，跑慢测用 CS_SLOW=1"
    )


def _iter_tests(suite: unittest.TestSuite) -> Iterator[unittest.TestCase]:
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _iter_tests(item)
        else:
            yield item


def count_slow_tests(suite: unittest.TestSuite) -> int:
    """数出被 slow_test 标记的用例条数（与它们当前是否被跳过无关）。"""
    total = 0
    for test in _iter_tests(suite):
        method = getattr(type(test), test._testMethodName, None)
        if getattr(method, "__cs_slow__", False):
            total += 1
    return total


CLEAN_PY = "x = 1\n"
BAD_PY = "import os\n\n\nx = 1\n"
BAD_SYNTAX_PY = "def f(:\n    pass\n"

# Git for Windows 自带 bash 但默认不写进 PATH；verify.py 会回退探测这些位置
BASH_FALLBACK_PARTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("ProgramFiles", ("Git", "bin", "bash.exe")),
    ("ProgramFiles", ("Git", "usr", "bin", "bash.exe")),
    ("ProgramFiles(x86)", ("Git", "bin", "bash.exe")),
    ("LOCALAPPDATA", ("Programs", "Git", "bin", "bash.exe")),
)


def bash_available() -> bool:
    """本机是否有可用的 bash（PATH 或 Git 安装目录）。"""
    if shutil.which("bash"):
        return True
    for env_name, parts in BASH_FALLBACK_PARTS:
        base = os.environ.get(env_name)
        if base and (Path(base) / Path(*parts)).is_file():
            return True
    return False


def branched_function(name: str, count: int) -> str:
    """生成一个分支数可控的函数，用于复杂度阈值用例。"""
    body = "".join(f"    if value == {i}:\n        return {i}\n" for i in range(count))
    return f"def {name}(value: int) -> int:\n{body}    return -1\n"


def load_verify_module() -> Any:
    """按路径加载 verify.py 供进程内断言（黑盒用例仍走子进程）。

    必须先注册进 sys.modules：dataclass 装饰器会在装饰期回查 sys.modules[__module__]，
    未注册时报 'NoneType' object has no attribute '__dict__'。
    """
    spec = importlib.util.spec_from_file_location("change_linter_verify", VERIFY)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载 {VERIFY}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class CliTestCase(unittest.TestCase):
    """提供临时目录、git 仓库与 CLI 调用的公共设施。"""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="coding-skills-test-"))
        # 传零参可调用对象：addCleanup 的 *args/**kwargs 转发会让类型检查器误判 rmtree 签名
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def run_cli(
        self, script: Path, cwd: Path, *args: str, path: str | None = None
    ) -> tuple[int, str]:
        """执行一个 CLI 脚本；path 非空时用它替换 PATH（用于模拟工具缺失）。"""
        env = {**os.environ, "PATH": path} if path is not None else None
        # 参数全部由本测试构造，且脚本路径为绝对路径，非外部输入
        proc = subprocess.run(  # noqa: S603
            [sys.executable, str(script), *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )
        return proc.returncode, proc.stdout + proc.stderr

    def commit_all(self, repo: Path) -> None:
        """把当前内容提交成基线，后续改动才会被 git diff 看见。"""
        subprocess.run(  # noqa: S603
            [GIT, "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A"],
            cwd=str(repo),
            capture_output=True,
            check=True,
        )
        subprocess.run(  # noqa: S603
            [GIT, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"],
            cwd=str(repo),
            capture_output=True,
            check=True,
        )

    def make_repo(self, files: dict[str, str], name: str = "repo") -> Path:
        """建一个 git 仓库，并按 {文件名: 内容} 写入文件。

        用 dict 而不是关键字参数：文件名带点（`app.py`），而关键字参数名不允许含点。
        """
        repo = self.tmp / name
        repo.mkdir(parents=True)
        subprocess.run(  # noqa: S603
            [GIT, "init", "-q"], cwd=str(repo), capture_output=True, check=True
        )
        for filename, content in files.items():
            # 显式 LF：Windows 上默认 write_text 会写 CRLF，ruff format 会因此要求重排，
            # 把「格式检查」变成干扰项
            (repo / filename).write_text(content, encoding="utf-8", newline="\n")
        return repo

    def empty_path_dir(self) -> str:
        """返回一个不含任何工具的空目录，用于模拟「工具全部缺失」。"""
        target = self.tmp / "empty-path"
        target.mkdir(exist_ok=True)
        return str(target)


@unittest.skipIf(not GIT, "需要 git 才能构造临时仓库")
class VerifyCliTest(CliTestCase):
    """verify.py 的行为回归。"""

    def test_probe_lists_tools_and_succeeds(self) -> None:
        code, out = self.run_cli(VERIFY, self.tmp, "--probe")
        self.assertEqual(code, 0)
        self.assertIn("工具清单", out)

    def test_non_git_directory_reports_unverified(self) -> None:
        plain = self.tmp / "plain"
        plain.mkdir()
        (plain / "app.py").write_text(CLEAN_PY, encoding="utf-8")
        code, out = self.run_cli(VERIFY, plain, "--level", "L1")
        self.assertEqual(code, 1)
        self.assertIn("未校验", out)

    def test_discovers_untracked_file(self) -> None:
        """未跟踪的新文件必须被发现：默认 git status 只输出目录名，会整体漏检。"""
        repo = self.make_repo({"app.py": BAD_PY})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 1)
        self.assertIn("app.py", out)

    def test_clean_file_passes(self) -> None:
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 0)
        self.assertIn("全部通过", out)

    def test_files_without_python_or_shell_is_reported(self) -> None:
        repo = self.make_repo({"note.md": "# hi\n"})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "note.md")
        self.assertEqual(code, 1)
        self.assertIn("不含 .py / .sh", out)

    def test_missing_ruff_is_hard_failure_with_py_compile_floor(self) -> None:
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            path=self.empty_path_dir(),
        )
        self.assertEqual(code, 1)
        self.assertIn("py_compile", out)
        self.assertIn("必需工具缺失", out)
        # 缺工具只提示不装：默认不联网，缺口按未校验标注
        self.assertIn("本次未安装（默认不联网）", out)
        self.assertIn("检查强度不足", out)
        self.assertIn("--install-missing", out)
        self.assertNotIn("安装缺失工具", out)

    def test_missing_ruff_still_catches_syntax_error(self) -> None:
        repo = self.make_repo({"bad.py": BAD_SYNTAX_PY})
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "bad.py",
            path=self.empty_path_dir(),
        )
        self.assertEqual(code, 1)
        self.assertIn("SyntaxError", out)

    def test_deleted_file_is_not_linted(self) -> None:
        """删除 .py 是合法改动：不存在的路径不得送检而误报失败。"""
        repo = self.make_repo({"gone.py": CLEAN_PY})
        subprocess.run(  # noqa: S603
            [GIT, "add", "-A"], cwd=str(repo), capture_output=True, check=True
        )
        subprocess.run(  # noqa: S603
            [GIT, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"],
            cwd=str(repo),
            capture_output=True,
            check=True,
        )
        (repo / "gone.py").unlink()
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 0, out)
        self.assertIn("无适用校验对象", out)

    def test_cjk_filename_is_discovered(self) -> None:
        """非 ASCII 文件名必须原样发现：git 默认把这类路径转义成八进制。"""
        repo = self.make_repo({"中文测试.py": CLEAN_PY})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 0, out)
        self.assertIn("全部通过", out)

    @slow_test
    def test_project_scope_catches_downstream_breakage(self) -> None:
        """--project-scope 让类型工具扫整个项目：改签名破坏的下游调用方必须被扫出。

        新版 L3 不再自动并列 pyrefly / pyright，只跑唯一主检查器；默认只查改动文件——
        a.py 改了签名、clean 的 caller.py 不在检查范围；显式 --project-scope 才扫整个项目。
        慢测：多起一次真实类型检查器并扫项目目录。
        """
        if not shutil.which("ty"):
            self.skipTest("需要 ty 才能覆盖项目级类型扫描")
        repo = self.make_repo(
            {
                "a.py": "def f(x: int) -> int:\n    return x\n",
                "caller.py": "from a import f\n\n\ny: int = f('oops')\n",
            }
        )
        subprocess.run(  # noqa: S603
            [GIT, "add", "-A"], cwd=str(repo), capture_output=True, check=True
        )
        subprocess.run(  # noqa: S603
            [GIT, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"],
            cwd=str(repo),
            capture_output=True,
            check=True,
        )
        (repo / "a.py").write_text(
            "def f(x: int) -> int:\n    return x\n# tweaked\n", encoding="utf-8"
        )
        _, default_out = self.run_cli(VERIFY, repo, "--level", "L3")
        self.assertNotIn("caller.py", default_out, "默认模式不应检查未改动的 caller.py")
        scoped_code, scoped_out = self.run_cli(
            VERIFY, repo, "--level", "L3", "--project-scope"
        )
        self.assertEqual(scoped_code, 1)
        self.assertIn("caller.py", scoped_out, "项目级扫描应扫出 caller.py 的类型错误")

    def test_project_ruff_config_takes_precedence(self) -> None:
        """项目自带 ruff 配置时不传兜底参数：项目行宽 200 要盖过脚本默认的 120。"""
        repo = self.make_repo(
            {
                "app.py": 'message = "' + "a" * 140 + '"\n',
                "ruff.toml": "line-length = 200\n",
            }
        )
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 0, out)
        (repo / "ruff.toml").unlink()
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 1, "无项目配置时应回落兜底行宽 120 并报 E501")
        self.assertIn("E501", out)

    def test_per_file_ignores_apply_with_absolute_paths(self) -> None:
        """绝对路径 + cwd 不在配置根时，per-file-ignores 仍须生效。

        回归：ruff 按「文件相对工作目录的路径」匹配 per-file-ignores，工作目录错位
        会让 `app/**` 之类豁免静默失效，产生成片假阳性（实测 S101）。
        """
        if not shutil.which("ruff"):
            self.skipTest("本机未安装 ruff")
        repo = self.make_repo({})
        (repo / "pyproject.toml").write_text(
            '[project]\nname = "demo"\nversion = "0.1.0"\n\n'
            '[tool.ruff.lint]\nselect = ["E", "F", "S"]\n\n'
            '[tool.ruff.lint.per-file-ignores]\n"app/**" = ["S101"]\n',
            encoding="utf-8",
        )
        (repo / "app").mkdir()
        target = repo / "app" / "check.py"
        target.write_text(
            "def check(x):\n    assert x\n    return x\n", encoding="utf-8"
        )

        outside = self.tmp / "outside"
        outside.mkdir()
        code, out = self.run_cli(
            VERIFY, outside, "--level", "L1", "--files", str(target)
        )
        self.assertEqual(code, 0, out)
        self.assertNotIn("S101", out, out)

        code, out = self.run_cli(
            VERIFY, repo, "--level", "L1", "--files", "app/check.py"
        )
        self.assertEqual(code, 0, out)
        self.assertNotIn("S101", out, out)

    def test_shellcheck_runs_when_available(self) -> None:
        """有 .sh 改动且本机装了 shellcheck 时加跑静态检查：未引号变量要被抓到。

        shellcheck 是 bash -n 之外的可选增强，而 L1 的 .sh 分支仍以 bash 为准：
        verify.py 会先按 PATH、再按 Git 安装目录探测 bash，两者都找不到时整个
        Level 判为未校验、根本不进入 shellcheck，因此这里两个前置都在才跑。
        """
        if not shutil.which("shellcheck"):
            self.skipTest("本机未安装 shellcheck")
        if not bash_available():
            self.skipTest("本机没有可用 bash（PATH 与 Git 安装目录都没有）")
        repo = self.make_repo({"run.sh": "#!/usr/bin/env bash\nrm -rf $1\n"})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1")
        self.assertEqual(code, 1)
        self.assertIn("shellcheck", out)

    def test_missing_type_checker_never_reports_full_pass(self) -> None:
        """策略声明的主类型检查器缺失时降级，但绝不能报「全部通过」，也不静默换成别的工具。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        (repo / ".change-linter.json").write_text(
            json.dumps({"type_checker": "pyrefly"}), encoding="utf-8"
        )
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L2",
            "--files",
            "app.py",
            path=self.empty_path_dir(),
        )
        self.assertEqual(code, 1)
        self.assertIn(
            "类型主检查器: pyrefly（来源：策略文件 .change-linter.json）", out
        )
        self.assertIn("pyrefly → uv tool install pyrefly --upgrade", out)
        self.assertNotIn("全部通过", out)

    def test_excludes_own_installed_copy(self) -> None:
        """技能装进项目后，它自身的副本不该被当成用户的改动。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        skill_dir = repo / ".claude" / "skills" / "change-linter"
        (skill_dir / "scripts").mkdir(parents=True)
        installed = skill_dir / "scripts" / "verify.py"
        shutil.copy(VERIFY, installed)
        code, out = self.run_cli(installed, repo, "--level", "L1")
        self.assertIn("已排除本技能自身文件 1 个", out)
        self.assertEqual(code, 0)

    def test_complexity_new_code_over_limit_fails(self) -> None:
        """本次新增的函数按 8 卡：分支数 11 即超限。"""
        repo = self.make_repo({"app.py": branched_function("f", 10)})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "app.py")
        self.assertEqual(code, 1, out)
        self.assertIn("新代码超限（>8）1 处", out)

    def test_complexity_legacy_within_tolerance_passes(self) -> None:
        """存量函数 8~12 放过：本次只碰了同文件里的另一个函数。"""
        repo = self.make_repo({"app.py": branched_function("f", 10)})
        self.commit_all(repo)
        with (repo / "app.py").open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("\n\ndef touched(value: int) -> int:\n    return value\n")
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "app.py")
        self.assertEqual(code, 0, out)
        self.assertIn("存量容忍（8~12）1 处", out)

    def test_complexity_legacy_over_limit_fails(self) -> None:
        """存量函数超过 12 仍要拦下。"""
        repo = self.make_repo({"app.py": branched_function("f", 13)})
        self.commit_all(repo)
        with (repo / "app.py").open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("\n\ndef touched(value: int) -> int:\n    return value\n")
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "app.py")
        self.assertEqual(code, 1, out)
        self.assertIn("存量超限（>12）1 处", out)

    def test_files_path_is_prechecked(self) -> None:
        """--files 按 cwd 解析：找不到时要说清并响亮失败，而不是让 ruff 报 E902。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "nope.py")
        self.assertEqual(code, 1, out)
        self.assertIn("--files 找不到文件: nope.py", out)
        self.assertIn("相对当前工作目录解析", out)

    def test_bash_fallback_probes_git_install_locations(self) -> None:
        """PATH 上没有 bash 时，按 Git for Windows 的常见位置回退探测。

        直接对 verify.py 的探测函数做进程内验证：Windows 会强制还原 ProgramFiles，
        子进程无法伪造该变量，所以这里改从可继承的 LOCALAPPDATA 切入。
        """
        if os.name != "nt":
            self.skipTest("回退候选是 Windows 的 Git 安装位置")
        verify = load_verify_module()
        fake_home = self.tmp / "fake-home"
        target = fake_home / "Programs" / "Git" / "bin" / "bash.exe"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"")
        # Windows 上 os.environ 的键是大写，过滤时不能按原样比对
        skip = {"PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"}
        patched = {
            key: value for key, value in os.environ.items() if key.upper() not in skip
        }
        patched["LOCALAPPDATA"] = str(fake_home)
        with mock.patch.dict(os.environ, patched, clear=True):
            self.assertEqual(verify._bash_fallback(), str(target))

    def test_probe_resolves_bash_without_path_entry(self) -> None:
        """本机有 Git bash 时，--probe 必须解析出路径，而不是报「未安装」。"""
        if not bash_available():
            self.skipTest("本机没有可说清的 bash（PATH 与 Git 安装目录都没有）")
        code, out = self.run_cli(VERIFY, self.tmp, "--probe")
        self.assertEqual(code, 0, out)
        bash_line = next(
            (line for line in out.splitlines() if line.strip().startswith("bash")),
            "",
        )
        self.assertNotIn("未安装", bash_line, out)


TYPE_CANDIDATES = ("ty", "pyrefly", "pyright", "mypy")


@unittest.skipIf(not GIT, "需要 git 才能构造临时仓库")
class TypePolicyCliTest(CliTestCase):
    """类型检查器策略（P1-5）的 CLI 行为：单主工具、显式 cross_check、策略文件与冲突。"""

    def test_l2_default_runs_single_primary_type_checker(self) -> None:
        """L2 默认只跑唯一主检查器（无声明按可用性回退），不再同时跑 ty + pyrefly。"""
        primary = next((name for name in TYPE_CANDIDATES if shutil.which(name)), None)
        if primary is None:
            self.skipTest("本机没有任何候选类型检查器")
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(VERIFY, repo, "--level", "L2", "--files", "app.py")
        self.assertEqual(code, 0, out)
        self.assertIn(f"类型主检查器: {primary}（来源：未声明，按可用性回退）", out)
        exec_line = next(line for line in out.splitlines() if line.startswith("执行:"))
        self.assertIn(f"{primary} ✓", exec_line)
        for name in TYPE_CANDIDATES:
            if name != primary:
                self.assertNotIn(f"{name} ✓", exec_line)

    def test_cross_check_adds_second_type_tool(self) -> None:
        """--cross-check 显式叠加第二个类型检查器，除它之外不多跑别的。"""
        if not (shutil.which("ty") and shutil.which("pyrefly")):
            self.skipTest("需要 ty 与 pyrefly 才能覆盖交叉检查")
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L2",
            "--files",
            "app.py",
            "--type-checker",
            "ty",
            "--cross-check",
            "pyrefly",
        )
        self.assertEqual(code, 0, out)
        self.assertIn("类型主检查器: ty（来源：--type-checker）", out)
        self.assertIn("交叉检查: pyrefly（来源：--cross-check）", out)
        exec_line = next(line for line in out.splitlines() if line.startswith("执行:"))
        self.assertIn("ty ✓", exec_line)
        self.assertIn("pyrefly ✓", exec_line)
        self.assertNotIn("pyright ✓", exec_line)

    def test_type_flags_are_rejected_at_l1(self) -> None:
        """L1 不做类型检查：--type-checker / --cross-check 仅适用于 L2–L4。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            "--type-checker",
            "ty",
        )
        self.assertEqual(code, 1, out)
        self.assertIn("L1 不做类型检查", out)
        self.assertNotIn("后置校验", out)

    def test_invalid_policy_fails_before_tools_run(self) -> None:
        """未知策略键必须在调用工具前响亮失败，不回落默认继续跑。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        (repo / ".change-linter.json").write_text(
            '{"type_checke": "ty"}', encoding="utf-8"
        )
        code, out = self.run_cli(VERIFY, repo, "--level", "L2", "--files", "app.py")
        self.assertEqual(code, 1, out)
        self.assertIn("策略配置无效", out)
        self.assertIn("未知键", out)
        self.assertNotIn("后置校验", out)
        self.assertNotIn("全部通过", out)

    def test_bad_json_policy_fails(self) -> None:
        """坏 JSON 同样退 1：不能当作没有策略而静默放过。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        (repo / ".change-linter.json").write_text("{oops", encoding="utf-8")
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "app.py")
        self.assertEqual(code, 1, out)
        self.assertIn("不是合法 JSON", out)


@unittest.skipIf(not GIT, "需要 git 才能构造临时仓库")
class ComplexityPolicyCliTest(CliTestCase):
    """复杂度策略（P2-9）的 CLI 行为：默认阻断、仅报告 / 放宽须理由、精确豁免。"""

    def write_policy(self, repo: Path, data: dict[str, Any]) -> None:
        (repo / ".change-linter.json").write_text(json.dumps(data), encoding="utf-8")

    def test_report_only_requires_reason_and_never_claims_full_pass(self) -> None:
        """仅报告必须有理由；命中时退 0，但不得写「全部通过」。"""
        repo = self.make_repo({"app.py": branched_function("noisy", 10)})
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            "--complexity-report-only",
        )
        self.assertEqual(code, 1, out)
        self.assertIn("必须写明理由", out)
        self.assertNotIn("后置校验", out)
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            "--complexity-report-only",
            "--complexity-reason",
            "实验阶段",
        )
        self.assertEqual(code, 0, out)
        self.assertIn("新代码超限（>8）1 处", out)
        self.assertIn("complexity（仅报告，不阻断）", out)
        self.assertIn("未阻断", out)
        self.assertNotIn("全部通过", out)

    def test_relaxed_limits_require_reason_and_use_effective_thresholds(self) -> None:
        """放宽新代码阈值必须带理由；生效阈值与理由要进报告。"""
        repo = self.make_repo({"app.py": branched_function("noisy", 10)})
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            "--complexity-new-limit",
            "12",
        )
        self.assertEqual(code, 1, out)
        self.assertIn("必须写明理由", out)
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            "--complexity-new-limit",
            "12",
            "--complexity-reason",
            "集中分派",
        )
        self.assertEqual(code, 0, out)
        self.assertIn("新代码 >12", out)
        self.assertIn("集中分派", out)
        self.assertIn("无超限（新代码 >12 / 存量 >12）", out)
        self.assertNotIn("新代码超限（>8）", out)

    def test_policy_exemption_exact_match_and_missed_warning(self) -> None:
        """函数级豁免按 (file, function) 精确匹配；未命中只告警，不伪造失败。"""
        repo = self.make_repo({"app.py": branched_function("legacy_noisy", 13)})
        self.commit_all(repo)
        with (repo / "app.py").open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("\n\ndef touched(value: int) -> int:\n    return value\n")
        self.write_policy(
            repo,
            {
                "complexity": {
                    "exemptions": [
                        {
                            "file": "app.py",
                            "function": "legacy_noisy",
                            "reason": "状态机分派不可拆",
                        },
                        {"file": "app.py", "function": "gone_fn", "reason": "旧函数"},
                    ]
                }
            },
        )
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "app.py")
        self.assertEqual(code, 0, out)
        self.assertIn("已豁免（1 处）", out)
        self.assertIn("legacy_noisy", out)
        self.assertIn("状态机分派不可拆", out)
        self.assertIn("豁免未命中", out)
        self.assertIn("gone_fn", out)

    def test_exemption_does_not_swallow_other_ruff_failures(self) -> None:
        """豁免只影响复杂度 C901；同一文件里的 ruff 其它规则失败仍照常失败。"""
        repo = self.make_repo(
            {"app.py": "import os\n\n" + branched_function("noisy", 10)}
        )
        self.write_policy(
            repo,
            {
                "complexity": {
                    "exemptions": [
                        {"file": "app.py", "function": "noisy", "reason": "集中分派"}
                    ]
                }
            },
        )
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--files", "app.py")
        self.assertEqual(code, 1, out)
        self.assertIn("F401", out)
        self.assertIn("已豁免（1 处）", out)

    def test_report_only_does_not_swallow_other_ruff_failures(self) -> None:
        """仅报告只把 C901 命中降为 advisory；其它规则失败仍退 1。"""
        repo = self.make_repo(
            {"app.py": "import os\n\n" + branched_function("noisy", 10)}
        )
        code, out = self.run_cli(
            VERIFY,
            repo,
            "--level",
            "L1",
            "--files",
            "app.py",
            "--complexity-report-only",
            "--complexity-reason",
            "实验阶段",
        )
        self.assertEqual(code, 1, out)
        self.assertIn("F401", out)
        self.assertNotIn("全部通过", out)


def make_outcome(tool: str, detail: str, passed: bool = False) -> Any:
    """构造一条校验结果，供两个轴的进程内断言使用。"""
    verify = load_verify_module()
    check = verify.Check(tool=tool, label=tool, argv=(tool,))
    return verify.CheckOutcome(check=check, passed=passed, detail=detail)


@unittest.skipIf(not GIT, "需要 git 才能构造临时仓库")
class AxisCliTest(CliTestCase):
    """两个正交轴（--security / --deps）的接线与报告口径。"""

    def test_deps_without_source_is_reported_as_unverified(self) -> None:
        """找不到依赖来源时必须报「未校验」：裸跑 pip-audit 会给出假绿。"""
        repo = self.make_repo({"app.py": CLEAN_PY})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--deps")
        self.assertEqual(code, 1)
        self.assertIn("依赖轴未校验", out)

    def test_deps_only_change_does_not_claim_a_level_passed(self) -> None:
        """只改 lock 文件时没有 .py / .sh 可查，不能写成「L1 通过」。"""
        repo = self.make_repo({"uv.lock": "version = 1\n"})
        code, out = self.run_cli(VERIFY, repo, "--level", "L1", "--deps")
        self.assertEqual(code, 1)
        self.assertIn("仅执行 --deps 依赖审计", out)
        self.assertIn("后置校验 D", out)
        self.assertNotIn("后置校验 L1", out)

    @unittest.skipUnless(bash_available(), "需要 bash 才能让 .sh 改动进入校验")
    def test_security_axis_without_python_files_is_reported(self) -> None:
        """安全轴只扫 .py：没有 .py 改动时明确报未校验，而不是静默跳过。"""
        repo = self.make_repo({"run.sh": "echo hi\n"})
        _, out = self.run_cli(VERIFY, repo, "--level", "L1", "--security")
        self.assertIn("安全轴未校验", out)


@unittest.skipIf(not GIT, "需要 git 才能构造临时仓库")
class IntegrationSlowTest(CliTestCase):
    """默认不跑的集成用例：真起外部工具，且需要网络。

    按测试口径「真外部依赖只进默认不跑的集成测试」归到这里：默认模式跳过并显式计数，
    由 `CS_SLOW=1` 或 CI / 容器环境显式开启。
    """

    @slow_test
    def test_axis_label_lists_enabled_axes(self) -> None:
        """报告头带上轴标记，轴是否生效一目了然。

        需要网络：pip index —— pip-audit 要解析 requirements 并从 PyPI 查询漏洞数据，
        实测单次约 20 秒；索引不可达时会重试到 39 秒。
        """
        repo = self.make_repo(
            {"app.py": CLEAN_PY, "requirements.txt": "requests==2.19.0\n"}
        )
        _, out = self.run_cli(VERIFY, repo, "--level", "L1", "--security", "--deps")
        self.assertIn("后置校验 L1 + S + D", out)


class AxisFinalizeTest(unittest.TestCase):
    """两个轴的判定口径：都不看退出码，解析输出后自行裁决。"""

    def test_bandit_findings_fail_with_location(self) -> None:
        detail = json.dumps(
            {
                "results": [
                    {
                        "filename": "a.py",
                        "line_number": 3,
                        "test_id": "B324",
                        "issue_severity": "HIGH",
                        "issue_confidence": "HIGH",
                        "issue_text": "Use of weak MD5 hash",
                    }
                ]
            }
        )
        verify = load_verify_module()
        result = verify._finalize_security(make_outcome("bandit", detail))
        self.assertFalse(result.passed)
        self.assertIn("a.py:3", result.detail)
        self.assertIn("B324", result.detail)

    def test_bandit_clean_run_passes(self) -> None:
        verify = load_verify_module()
        result = verify._finalize_security(
            make_outcome("bandit", json.dumps({"results": []}), passed=True)
        )
        self.assertTrue(result.passed)

    def test_bandit_own_error_is_not_swallowed(self) -> None:
        """bandit 自身报错时原样保留，不得被改写成「通过」。"""
        verify = load_verify_module()
        raw = "bandit: error: unrecognized arguments: --nope"
        result = verify._finalize_security(make_outcome("bandit", raw))
        self.assertFalse(result.passed)
        self.assertIn("unrecognized arguments", result.detail)

    def test_json_extraction_tolerates_surrounding_logs(self) -> None:
        verify = load_verify_module()
        self.assertEqual(
            verify._extract_json('INFO start\n{"results": []}\ntrailing'),
            {"results": []},
        )
        self.assertIsNone(verify._extract_json("no json here"))

    def test_pip_audit_vulnerabilities_fail_and_ids_are_deduped(self) -> None:
        """pip-audit 会重复列出同一个漏洞 ID，原样打印会把一行撑成一屏。"""
        detail = json.dumps(
            {
                "dependencies": [
                    {
                        "name": "requests",
                        "version": "2.19.0",
                        "vulns": [
                            {"id": "PYSEC-1"},
                            {"id": "PYSEC-1"},
                            {"id": "PYSEC-2"},
                        ],
                    }
                ]
            }
        )
        verify = load_verify_module()
        result = verify._finalize_deps(make_outcome("pip-audit", detail))
        self.assertFalse(result.passed)
        self.assertIn("PYSEC-1、PYSEC-2", result.detail)

    def test_pip_audit_clean_run_passes(self) -> None:
        detail = json.dumps(
            {"dependencies": [{"name": "requests", "version": "2.32.5", "vulns": []}]}
        )
        verify = load_verify_module()
        result = verify._finalize_deps(make_outcome("pip-audit", detail, passed=True))
        self.assertTrue(result.passed)
        self.assertIn("未发现已知漏洞", result.detail)

    def test_pip_audit_offline_is_a_gap_not_a_failure(self) -> None:
        """离线时审计根本没跑成：既不算通过，也不能写成「失败」。"""
        verify = load_verify_module()
        result = verify._finalize_deps(
            make_outcome("pip-audit", "ERROR: connection refused")
        )
        self.assertTrue(result.gap)
        self.assertFalse(result.passed)
        self.assertIn("未真正执行", result.detail)

    def test_pip_audit_broken_environment_points_at_reinstall(self) -> None:
        """环境被删文件要与网络问题分开：实测杀软会误删 cyclonedx/model/vulnerability.py。"""
        verify = load_verify_module()
        raw = (
            "Traceback (most recent call last):\n"
            '  File "cyclonedx/model/bom.py", line 55, in <module>\n'
            "    from .vulnerability import Vulnerability\n"
            "ModuleNotFoundError: No module named 'cyclonedx.model.vulnerability'"
        )
        result = verify._finalize_deps(make_outcome("pip-audit", raw))
        self.assertTrue(result.gap)
        self.assertIn("uv tool install pip-audit --upgrade", result.detail)
        self.assertNotIn("离线", result.detail)

    def test_pip_audit_unknown_failure_lists_causes_without_guessing(self) -> None:
        """认不出原因时只列可能项，不得硬猜成某一个。"""
        verify = load_verify_module()
        result = verify._finalize_deps(make_outcome("pip-audit", "ERROR: boom"))
        self.assertTrue(result.gap)
        self.assertIn("常见原因", result.detail)
        self.assertNotIn("杀软", result.detail)

    def test_ruff_fallback_select_covers_ai_prone_rules(self) -> None:
        """B/UP/DTZ 专拦模型从训练数据里带出的过时写法与时区裸 datetime。"""
        verify = load_verify_module()
        selected = set(verify.RUFF_SELECT.split(","))
        self.assertTrue({"B", "UP", "DTZ"} <= selected)


class PolicyUnitTest(unittest.TestCase):
    """策略解析 / 类型计划 / 复杂度裁决的进程内断言（不依赖本机装了哪些工具）。"""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="coding-skills-policy-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.verify = load_verify_module()

    def make_args(self, **overrides: Any) -> Any:
        base: dict[str, Any] = {
            "type_checker": None,
            "cross_check": None,
            "config": None,
            "complexity_report_only": False,
            "complexity_block": False,
            "complexity_new_limit": None,
            "complexity_legacy_limit": None,
            "complexity_reason": None,
            "level": "L2",
        }
        base.update(overrides)
        return argparse.Namespace(**base)

    def tool_paths(self, available: set[str]) -> Callable[[str], str | None]:
        """伪造工具探测：只让 available 里的工具“已安装”。"""
        return lambda name: f"{name}.exe" if name in available else None

    def test_type_plan_precedence_cli_over_policy_over_markers(self) -> None:
        repo = self.tmp / "repo"
        repo.mkdir()
        (repo / "pyproject.toml").write_text(
            "[tool.mypy]\nstrict = true\n", encoding="utf-8", newline="\n"
        )
        verify = self.verify
        policy = verify.Policy(
            path=str(repo / ".change-linter.json"), type_checker="pyright"
        )
        with mock.patch.object(
            verify,
            "_tool_path",
            side_effect=self.tool_paths({"ty", "pyrefly", "pyright", "mypy"}),
        ):
            plan = verify._resolve_type_plan(
                self.make_args(type_checker="ty"), policy, [], repo
            )
            self.assertEqual(plan.primary, "ty")
            self.assertEqual(plan.primary_source, "--type-checker")
            plan = verify._resolve_type_plan(self.make_args(), policy, [], repo)
            self.assertEqual(plan.primary, "pyright")
            self.assertIn("策略文件", plan.primary_source)
            plan = verify._resolve_type_plan(
                self.make_args(), verify.Policy(), [], repo
            )
            self.assertEqual(plan.primary, "mypy")
            self.assertIn("项目配置", plan.primary_source)
            self.assertIn("pyproject.toml [tool.mypy]", plan.primary_source)

    def test_type_marker_files_are_recognized(self) -> None:
        repo = self.tmp / "repo-markers"
        repo.mkdir()
        (repo / "pyrightconfig.json").write_text("{}\n", encoding="utf-8")
        plan = self.verify._resolve_type_plan(
            self.make_args(), self.verify.Policy(), [], repo
        )
        self.assertEqual(plan.primary, "pyright")
        self.assertIn("pyrightconfig.json", plan.primary_source)
        (repo / "pyrightconfig.json").unlink()
        (repo / "setup.cfg").write_text("[mypy]\nstrict = true\n", encoding="utf-8")
        plan = self.verify._resolve_type_plan(
            self.make_args(), self.verify.Policy(), [], repo
        )
        self.assertEqual(plan.primary, "mypy")
        self.assertIn("setup.cfg [mypy]", plan.primary_source)

    def test_toml_strings_and_comments_are_not_type_markers(self) -> None:
        """TOML 多行字符串 / 注释中的 [tool.ty] 不算节标题：真实 [tool.mypy] 仍选 mypy。"""
        repo = self.tmp / "repo-toml-strings"
        repo.mkdir()
        content = (
            '[project]\nname = "demo"\n'
            'description = """\n[tool.ty]\n"""\n'
            "literal = '''\n[tool.pyrefly]\n'''\n"
            'note = "not a table [tool.pyright]"\n'
            "# [tool.pyright]\n\n"
            "[tool.mypy]\nstrict = true\n"
        )
        (repo / "pyproject.toml").write_text(content, encoding="utf-8")
        markers = self.verify._type_markers(repo)
        self.assertIn("mypy", markers)
        for absent in ("ty", "pyrefly", "pyright"):
            self.assertNotIn(absent, markers)
        plan = self.verify._resolve_type_plan(
            self.make_args(), self.verify.Policy(), [], repo
        )
        self.assertEqual(plan.primary, "mypy")
        self.assertIn("项目配置", plan.primary_source)
        self.assertEqual(
            self.verify._toml_headings_outside_strings(content),
            {"[project]", "[tool.mypy]"},
        )

    def test_toml_fallback_handles_multiline_escapes_without_tomllib(self) -> None:
        """无 tomllib 的兜底状态机：转义引号 / 续行 / 字面串 / 注释不产生假表头，真冲突仍报。"""
        esc_content = (
            "[project]\n"
            'name = "demo"\n'
            'description = """\n'
            'A \\"""\n'
            "[tool.ty]\n"
            "line ending \\\n"
            "[tool.pyright]\n"
            '"""\n'
            "literal = '''\n"
            "[tool.pyrefly]\n"
            "'''\n"
            'quoted = "say \\"[tool.ty]\\" here"\n'
            "single = '[tool.ty]'\n"
            "# [tool.ty]\n"
            "# [tool.pyright]\n\n"
            "[tool.mypy]\nstrict = true\n"
        )
        self.assertEqual(
            self.verify._toml_headings_outside_strings(esc_content),
            {"[project]", "[tool.mypy]"},
        )
        repo = self.tmp / "repo-toml-fallback"
        repo.mkdir()
        (repo / "pyproject.toml").write_text(esc_content, encoding="utf-8")
        self.assertEqual(set(self.verify._type_markers(repo)), {"mypy"})
        with mock.patch.dict(sys.modules, {"tomllib": None}):
            markers = self.verify._type_markers(repo)
            self.assertIn("mypy", markers)
            for absent in ("ty", "pyrefly", "pyright"):
                self.assertNotIn(absent, markers)
            plan = self.verify._resolve_type_plan(
                self.make_args(), self.verify.Policy(), [], repo
            )
            self.assertEqual(plan.primary, "mypy")
            self.assertIn("项目配置", plan.primary_source)
            conflict = self.tmp / "repo-toml-conflict"
            conflict.mkdir()
            (conflict / "pyproject.toml").write_text(
                '[tool.mypy]\nstrict = true\n[tool.pyright]\ntypeCheckingMode = "strict"\n',
                encoding="utf-8",
            )
            with self.assertRaises(self.verify.PolicyError) as ctx:
                self.verify._resolve_type_plan(
                    self.make_args(), self.verify.Policy(), [], conflict
                )
            text = str(ctx.exception)
            self.assertIn("[tool.mypy]", text)
            self.assertIn("[tool.pyright]", text)

    def test_toml_fallback_normalizes_header_formatting_without_tomllib(self) -> None:
        """无 tomllib 兜底：空白 / 引号键表头按 TOML 规范化；数组表与非法表头忽略。"""
        content = (
            "[ tool.ty ] # comment\n"
            "[tool . pyright]\n"
            '[tool."pyrefly"]\n'
            "[tool.'mypy']\n"
            '[ tool . "ty" . sub ]\n'
            '[tool."t\\u0079"]\n'
            "[[tool.ty]]\n"
            "[tool.]\n"
            "[tool..ty]\n"
        )
        headings = self.verify._toml_headings_outside_strings(content)
        self.assertEqual(
            headings,
            {
                "[tool.ty]",
                "[tool.pyright]",
                "[tool.pyrefly]",
                "[tool.mypy]",
                "[tool.ty.sub]",
            },
        )
        variants = {
            "spaces": "[ tool.ty ]",
            "dotted spaces": "[tool . ty]",
            "quoted": '[tool."ty"]',
            "literal quoted": "[tool.'ty']",
            "mixed": '[ tool . "ty" ] # c',
            "quoted escape": '[tool."t\\u0079"]',
        }
        for index, (label, header) in enumerate(variants.items()):
            with self.subTest(label=label):
                repo = self.tmp / f"repo-toml-header-{index}"
                repo.mkdir()
                (repo / "pyproject.toml").write_text(
                    f"{header}\n[tool.mypy]\nstrict = true\n", encoding="utf-8"
                )
                with mock.patch.dict(sys.modules, {"tomllib": None}):
                    markers = self.verify._type_markers(repo)
                    self.assertIn("ty", markers)
                    self.assertIn("mypy", markers)
                    with self.assertRaises(self.verify.PolicyError) as ctx:
                        self.verify._resolve_type_plan(
                            self.make_args(), self.verify.Policy(), [], repo
                        )
                    text = str(ctx.exception)
                    self.assertIn("[tool.ty]", text)
                    self.assertIn("[tool.mypy]", text)
        array_repo = self.tmp / "repo-toml-array"
        array_repo.mkdir()
        (array_repo / "pyproject.toml").write_text(
            "[[tool.ty]]\n[tool.mypy]\nstrict = true\n", encoding="utf-8"
        )
        with mock.patch.dict(sys.modules, {"tomllib": None}):
            self.assertEqual(set(self.verify._type_markers(array_repo)), {"mypy"})

    def test_toml_fallback_line_alignment_survives_unicode_separators(self) -> None:
        """无 tomllib 兜底只按 TOML 换行切分：字符串内 U+2028/U+2029/U+0085 不错位、不漏表头。"""
        for index, separator in enumerate(("\u2028", "\u2029", "\u0085")):
            with self.subTest(separator=f"U+{ord(separator):04X}"):
                content = (
                    "[project]\n"
                    'name="x"\n'
                    f'description="""a{separator}[tool.ty]\n"""\n'
                    "[tool.mypy]\n"
                    "strict=true\n"
                )
                self.assertEqual(
                    self.verify._toml_headings_outside_strings(content),
                    {"[project]", "[tool.mypy]"},
                )
                repo = self.tmp / f"repo-toml-unicode-sep-{index}"
                repo.mkdir()
                (repo / "pyproject.toml").write_text(content, encoding="utf-8")
                with mock.patch.dict(sys.modules, {"tomllib": None}):
                    self.assertEqual(set(self.verify._type_markers(repo)), {"mypy"})
                with_conflict = content + "[tool.ty]\n"
                conflict = self.tmp / f"repo-toml-unicode-conflict-{index}"
                conflict.mkdir()
                (conflict / "pyproject.toml").write_text(
                    with_conflict, encoding="utf-8"
                )
                with mock.patch.dict(sys.modules, {"tomllib": None}):
                    self.assertEqual(
                        set(self.verify._type_markers(conflict)),
                        {"mypy", "ty"},
                    )

    def test_toml_fallback_runs_on_python_without_tomllib(self) -> None:
        """真实无 tomllib 解释器（3.10）验证兜底：多行转义 / 空白 / 引号表头正确，冲突仍报。"""
        content = (
            '[project]\nname="x"\n'
            'description = """\nA \\"""\n[tool.ty]\nline ending \\\n'
            '[tool.pyright]\n"""\n'
            "literal = '''\n[tool.pyrefly]\n'''\n"
            "# [tool.ty]\n"
            '[ tool . "mypy" ] # c\nstrict = true\n'
        )
        self.assertEqual(
            self.verify._toml_headings_outside_strings(content),
            {"[project]", "[tool.mypy]"},
        )
        repo = self.tmp / "repo-toml-real-310"
        repo.mkdir()
        (repo / "pyproject.toml").write_text(content, encoding="utf-8")
        self.assertEqual(set(self.verify._type_markers(repo)), {"mypy"})
        conflict = self.tmp / "repo-toml-real-310-conflict"
        conflict.mkdir()
        (conflict / "pyproject.toml").write_text(
            '[tool.mypy]\nstrict = true\n[tool."t\\u0079"]\n', encoding="utf-8"
        )
        self.assertEqual(set(self.verify._type_markers(conflict)), {"mypy", "ty"})
        with self.assertRaises(self.verify.PolicyError):
            self.verify._resolve_type_plan(
                self.make_args(), self.verify.Policy(), [], conflict
            )

    def test_type_marker_conflict_is_error(self) -> None:
        repo = self.tmp / "repo-conflict"
        repo.mkdir()
        (repo / "pyproject.toml").write_text(
            '[tool.mypy]\nstrict = true\n\n[tool.pyright]\ntypeCheckingMode = "strict"\n',
            encoding="utf-8",
        )
        with self.assertRaises(self.verify.PolicyError) as ctx:
            self.verify._resolve_type_plan(
                self.make_args(), self.verify.Policy(), [], repo
            )
        text = str(ctx.exception)
        self.assertIn("[tool.mypy]", text)
        self.assertIn("[tool.pyright]", text)
        self.assertIn("--type-checker", text)

    def test_type_fallback_order_and_none_installed(self) -> None:
        repo = self.tmp / "repo-fallback"
        repo.mkdir()
        verify = self.verify
        with mock.patch.object(
            verify, "_tool_path", side_effect=self.tool_paths({"pyrefly", "mypy"})
        ):
            plan = verify._resolve_type_plan(
                self.make_args(), verify.Policy(), [], repo
            )
            self.assertEqual(plan.primary, "pyrefly")
            self.assertIn("未声明，按可用性回退", plan.primary_source)
        with mock.patch.object(
            verify, "_tool_path", side_effect=self.tool_paths(set())
        ):
            plan = verify._resolve_type_plan(
                self.make_args(), verify.Policy(), [], repo
            )
            self.assertEqual(plan.primary, "ty")
            self.assertIn("四者均未安装", plan.primary_source)

    def test_cross_check_duplicate_or_equals_primary_is_error(self) -> None:
        repo = self.tmp / "repo-cross"
        repo.mkdir()
        verify = self.verify
        with mock.patch.object(
            verify,
            "_tool_path",
            side_effect=self.tool_paths({"ty", "pyrefly"}),
        ):
            with self.assertRaises(verify.PolicyError):
                verify._resolve_type_plan(
                    self.make_args(type_checker="ty", cross_check=["ty"]),
                    verify.Policy(),
                    [],
                    repo,
                )
            with self.assertRaises(verify.PolicyError):
                verify._resolve_type_plan(
                    self.make_args(cross_check=["pyrefly", "pyrefly"]),
                    verify.Policy(),
                    [],
                    repo,
                )

    def test_needed_tools_only_selected_type_tools(self) -> None:
        verify = self.verify
        needed = verify._needed_tools(
            "L4", True, False, False, False, ("pyright", "ty")
        )
        self.assertEqual(needed, ["ruff", "pyright", "ty"])
        self.assertNotIn("mypy", needed)
        self.assertNotIn("pyrefly", needed)
        self.assertEqual(
            verify._needed_tools("L1", True, False, False, False, ("ty",)), ["ruff"]
        )

    def test_l4_mypy_strict_only_when_mypy_selected(self) -> None:
        verify = self.verify
        plan_mypy = verify.TypePlan(primary="mypy", primary_source="--type-checker")
        checks = verify._build_type_checks(
            "L4",
            ["app.py"],
            {"mypy": "mypy.exe"},
            self.tmp,
            False,
            self.tmp,
            False,
            plan_mypy,
        )
        self.assertEqual(len(checks), 1)
        self.assertIn("--strict", checks[0].argv)
        checks = verify._build_type_checks(
            "L2",
            ["app.py"],
            {"mypy": "mypy.exe"},
            self.tmp,
            False,
            self.tmp,
            False,
            plan_mypy,
        )
        self.assertEqual(len(checks), 1)
        self.assertNotIn("--strict", checks[0].argv)
        plan_ty = verify.TypePlan(primary="ty", primary_source="--type-checker")
        checks = verify._build_type_checks(
            "L4",
            ["app.py"],
            {"ty": "ty.exe", "mypy": "mypy.exe"},
            self.tmp,
            False,
            self.tmp,
            False,
            plan_ty,
        )
        self.assertEqual([check.tool for check in checks], ["ty"])
        plan_cross = verify.TypePlan(
            primary="ty",
            primary_source="--type-checker",
            cross=("pyrefly",),
            cross_source="--cross-check",
        )
        checks = verify._build_type_checks(
            "L2",
            ["app.py"],
            {"ty": "ty.exe", "pyrefly": "pyrefly.exe"},
            self.tmp,
            False,
            self.tmp,
            False,
            plan_cross,
        )
        self.assertEqual([check.tool for check in checks], ["ty", "pyrefly"])

    def test_policy_loads_and_normalizes_exemption(self) -> None:
        policy = {
            "type_checker": "pyright",
            "cross_check": ["ty"],
            "complexity": {
                "mode": "report-only",
                "new_limit": 9,
                "legacy_limit": 14,
                "reason": "实验",
                "exemptions": [
                    {"file": "./src/a.py", "function": "f", "reason": "集中分派"}
                ],
            },
        }
        path = self.tmp / ".change-linter.json"
        path.write_text(json.dumps(policy), encoding="utf-8")
        loaded_path, loaded = self.verify._load_policy(self.make_args(), self.tmp)
        self.assertEqual(loaded_path, path)
        self.assertEqual(loaded.type_checker, "pyright")
        self.assertEqual(loaded.cross_check, ("ty",))
        self.assertEqual(loaded.complexity_mode, "report-only")
        self.assertEqual(
            (loaded.complexity_new_limit, loaded.complexity_legacy_limit), (9, 14)
        )
        self.assertEqual(loaded.complexity_reason, "实验")
        self.assertEqual(loaded.complexity_exemptions[0].file, "src/a.py")

    def test_exemption_path_normalization_and_trailing_rules(self) -> None:
        """豁免 file 统一规范化为 POSIX 形式；尾随斜杠 / . / .. 一律拒绝。"""
        for raw, expected in (
            ("./src/a.py", "src/a.py"),
            ("a/./b.py", "a/b.py"),
            ("a//b.py", "a/b.py"),
            ("a\\\\b.py", "a/b.py"),
        ):
            self.assertEqual(self.verify._normalize_exemption_file(raw, "t"), expected)
        for raw in ("a/b/", ".", "a/b/..", "a/../b.py", "../a.py", "/a.py"):
            with self.subTest(raw=raw), self.assertRaises(self.verify.PolicyError):
                self.verify._normalize_exemption_file(raw, "t")
        path = self.tmp / "policy-canonical.json"
        path.write_text(
            json.dumps(
                {
                    "complexity": {
                        "exemptions": [
                            {"file": "a/./b.py", "function": "f", "reason": "规范化"}
                        ]
                    }
                }
            ),
            encoding="utf-8",
        )
        _, loaded = self.verify._load_policy(self.make_args(config=str(path)), self.tmp)
        self.assertEqual(loaded.complexity_exemptions[0].file, "a/b.py")

    def test_invalid_policy_values_raise(self) -> None:
        cases = {
            "unknown top key": {"type_checke": "ty"},
            "type_checker not candidate": {"type_checker": "ruff"},
            "cross_check wrong type": {"cross_check": "ty"},
            "cross_check duplicate": {"cross_check": ["ty", "ty"]},
            "complexity wrong type": {"complexity": []},
            "complexity unknown key": {"complexity": {"mode": "block", "extra": 1}},
            "mode invalid": {"complexity": {"mode": "warn"}},
            "new_limit zero": {"complexity": {"new_limit": 0}},
            "legacy_limit bool": {"complexity": {"legacy_limit": True}},
            "limits reversed": {
                "complexity": {"new_limit": 13, "legacy_limit": 12, "reason": "x"}
            },
            "exemptions wrong type": {"complexity": {"exemptions": {}}},
            "exemption missing reason": {
                "complexity": {"exemptions": [{"file": "a.py", "function": "f"}]}
            },
            "exemption extra key": {
                "complexity": {
                    "exemptions": [
                        {"file": "a.py", "function": "f", "reason": "r", "x": 1}
                    ]
                }
            },
            "exemption absolute path": {
                "complexity": {
                    "exemptions": [{"file": "/a.py", "function": "f", "reason": "r"}]
                }
            },
            "exemption parent path": {
                "complexity": {
                    "exemptions": [{"file": "../a.py", "function": "f", "reason": "r"}]
                }
            },
        }
        for index, (label, payload) in enumerate(cases.items()):
            with self.subTest(case=label):
                path = self.tmp / f"policy-{index}.json"
                path.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaises(self.verify.PolicyError):
                    self.verify._load_policy(self.make_args(config=str(path)), self.tmp)

    def test_relaxation_requires_nonempty_reason(self) -> None:
        verify = self.verify
        with self.assertRaises(verify.PolicyError):
            verify._resolve_complexity_policy(
                self.make_args(complexity_report_only=True), verify.Policy()
            )
        with self.assertRaises(verify.PolicyError):
            verify._resolve_complexity_policy(
                self.make_args(complexity_new_limit=9), verify.Policy()
            )
        with self.assertRaises(verify.PolicyError):
            verify._resolve_complexity_policy(
                self.make_args(complexity_legacy_limit=13, complexity_reason="   "),
                verify.Policy(),
            )
        policy = verify._resolve_complexity_policy(
            self.make_args(complexity_new_limit=9, complexity_reason="集中分派"),
            verify.Policy(),
        )
        self.assertEqual(
            (policy.new_limit, policy.legacy_limit, policy.mode, policy.reason),
            (9, 12, "block", "集中分派"),
        )
        with self.assertRaises(verify.PolicyError):
            verify._resolve_complexity_policy(
                self.make_args(
                    complexity_new_limit=13,
                    complexity_legacy_limit=12,
                    complexity_reason="x",
                ),
                verify.Policy(),
            )

    def test_cli_overrides_policy_complexity_fields(self) -> None:
        verify = self.verify
        base = verify.Policy(
            path="p",
            complexity_mode="report-only",
            complexity_new_limit=10,
            complexity_legacy_limit=18,
            complexity_reason="放宽",
        )
        merged = verify._resolve_complexity_policy(self.make_args(), base)
        self.assertEqual(
            (merged.mode, merged.new_limit, merged.legacy_limit, merged.reason),
            ("report-only", 10, 18, "放宽"),
        )
        merged = verify._resolve_complexity_policy(
            self.make_args(complexity_block=True), base
        )
        self.assertEqual(merged.mode, "block")

    def test_c901_finding_parses_function_name(self) -> None:
        findings = self.verify._parse_complexity_findings(
            "app.py:3:5: C901 `noisy` is too complex (11 > 8)\nFound 1 error.\n"
        )
        self.assertEqual(findings, [("app.py", 3, 11, "noisy")])

    def test_classify_complexity_exemption_matches_exact_file_and_function(
        self,
    ) -> None:
        verify = self.verify
        repo = self.tmp / "repo-classify"
        repo.mkdir()
        exemption = verify.ComplexityExemption(
            file="app.py",
            function="legacy",
            reason="理由",
            abs_path=os.path.normcase(str((repo / "app.py").resolve())),
        )
        policy = verify.ComplexityPolicy(exemptions=(exemption,))
        findings = [("app.py", 1, 13, "legacy"), ("other.py", 1, 13, "legacy")]
        new_hits, legacy_hits, tolerated, exempted, missed = (
            verify._classify_complexity(findings, {}, repo, policy)
        )
        self.assertEqual(exempted, [("app.py", 1, 13, "legacy", "理由")])
        self.assertEqual(legacy_hits, [("other.py", 1, 13)])
        self.assertEqual(new_hits, [])
        self.assertEqual(tolerated, 0)
        self.assertEqual(missed, ())


ROLES_BUILDER = REPO_ROOT / "skills" / "role-factory" / "scripts" / "build_roles.py"


def load_validate() -> Any:
    """按路径加载仓库自检，供行尾门禁的函数级断言。"""
    spec = importlib.util.spec_from_file_location("coding_skills_validate", VALIDATE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载 {VALIDATE}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_roles_builder() -> Any:
    """按路径加载 role-factory 的生成器，供摘要拼装的进程内断言。"""
    spec = importlib.util.spec_from_file_location(
        "role_factory_build_roles", ROLES_BUILDER
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载 {ROLES_BUILDER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@unittest.skipIf(not ROLES_BUILDER.is_file(), "缺少 role-factory 的 build_roles.py")
class RolesBuilderTest(CliTestCase):
    """description 摘要拼装：标题跳过、前缀剥离、超限报错。"""

    def setUp(self) -> None:
        super().setUp()
        self.builder = load_roles_builder()

    def write_core(self, name: str, text: str) -> Path:
        """在临时目录写一份 core，返回路径。"""
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_summary_skips_markdown_heading(self) -> None:
        """首行是 `## 标题` 时要跳到下一行正文，不能把标题当摘要。"""
        path = self.write_core(
            "总管.md",
            "## 总管（Router/Admin）\n\n职责：接单、分派、核证据。\n\n硬边界\n1. 不写代码。\n",
        )
        self.assertEqual(self.builder.summary_of(path), "接单、分派、核证据。")
        self.assertIn(self.builder.POINTER, self.builder.description_of(path))

    def test_summary_strips_quote_and_duty_prefix(self) -> None:
        """引用块前缀 `>` 与「职责：」都要剥掉，否则摘要会带符号或标签。"""
        quoted = self.write_core(
            "助理.md", "## 助理 ·默认\n> 不算职能角色，但默认建。\n"
        )
        duty = self.write_core("QA.md", "## QA\n\n职责：独立审查，只审不改。\n")
        cases = ((quoted, "不算职能角色，但默认建。"), (duty, "独立审查，只审不改。"))
        for path, expected in cases:
            with self.subTest(core=path.name):
                self.assertEqual(self.builder.summary_of(path), expected)

    def test_description_over_limit_raises(self) -> None:
        """摘要 + 指针 + 附加行超过 2000 字时必须报 ValueError，不能静默写出超长 description。"""
        path = self.write_core("超长.md", "## 超长\n\n职责：" + "字" * 2100 + "\n")
        with self.assertRaises(ValueError):
            self.builder.check_role_size(path)


@unittest.skipIf(not GIT, "需要 git 才能构造临时仓库")
class ValidateCliTest(CliTestCase):
    """仓内自检脚本的回归。"""

    def copy_repo_inputs(self) -> Path:
        """复制自检所需的仓库输入到临时目录。"""
        root = self.tmp / "copy"
        root.mkdir()
        for name in ("skills", "scripts"):
            shutil.copytree(REPO_ROOT / name, root / name)
        shutil.copy(REPO_ROOT / "README.md", root / "README.md")
        shutil.copy(REPO_ROOT / "TEMPLATE-roles.md", root / "TEMPLATE-roles.md")
        shutil.copy(REPO_ROOT / "TEMPLATE-AGENTS.md", root / "TEMPLATE-AGENTS.md")
        return root

    def rewrite_skill(self, root: Path, name: str, old: str, new: str) -> Path:
        """改写临时仓库里某个技能的 SKILL.md，返回该文件路径。"""
        target = root / "skills" / name / "SKILL.md"
        text = target.read_text(encoding="utf-8")
        self.assertIn(old, text)
        target.write_text(text.replace(old, new, 1), encoding="utf-8")
        return target

    def test_repository_passes_strict(self) -> None:
        code, out = self.run_cli(VALIDATE, REPO_ROOT, "--strict")
        self.assertEqual(code, 0, out)
        self.assertIn("verify: 通过", out)

    def test_crlf_worktree_file_is_error(self) -> None:
        """工作区 CRLF 会让 `diff -r` 与安装副本出现假差异：非 .bat/.cmd/.ps1 一律报 error。"""
        root = self.tmp / "crlf"
        root.mkdir()
        (root / "notes.md").write_bytes(b"a\r\nb\r\n")
        (root / "run.bat").write_bytes(b"@echo off\r\n")
        problems = load_validate().check_line_endings(root)
        self.assertEqual([item.severity for item in problems], ["error"])
        self.assertIn("行尾必须是 LF", problems[0].message)
        self.assertIn("notes.md", problems[0].message)
        self.assertNotIn("run.bat", problems[0].message)

    def make_git_dir(self) -> Path:
        """建一个最小 git 仓库目录（行尾门禁只在有 .git 的目录生效）。"""
        root = self.tmp / f"git-{self._testMethodName}"
        root.mkdir()
        subprocess.run([GIT, "init", "-q", str(root)], check=True)  # noqa: S603
        return root

    def git_add_all(self, root: Path) -> None:
        """把临时目录的文件纳入跟踪清单（`tracked_files` 靠 `git ls-files` 取清单）。"""
        subprocess.run([GIT, "-C", str(root), "add", "-A"], check=True)  # noqa: S603

    def test_fix_eol_rewrites_crlf_text(self) -> None:
        """`--fix-eol` 就地修好行尾：CRLF 的文本文件变 LF，随后检查 0 error。"""
        root = self.make_git_dir()
        note = root / "notes.md"
        note.write_bytes(b"a\r\nb\r\n")
        self.git_add_all(root)
        module = load_validate()
        self.assertEqual(module.fix_line_endings(root), ["notes.md"])
        self.assertEqual(note.read_bytes(), b"a\nb\n")
        self.assertEqual(module.check_line_endings(root), [])

    def test_fix_eol_leaves_windows_scripts(self) -> None:
        """`.bat` 必须保留 CRLF：修复不能碰它，也不能报错。"""
        root = self.make_git_dir()
        bat = root / "run.bat"
        bat.write_bytes(b"@echo off\r\n")
        self.git_add_all(root)
        module = load_validate()
        self.assertEqual(module.fix_line_endings(root), [])
        self.assertEqual(bat.read_bytes(), b"@echo off\r\n")
        self.assertEqual(module.check_line_endings(root), [])

    def test_repository_worktree_has_no_crlf(self) -> None:
        """本仓自身的行尾门禁也是干净的：这条失败就说明工作区被写回了 CRLF。"""
        code, out = self.run_cli(VALIDATE, REPO_ROOT, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("行尾必须是 LF", out)

    def test_false_invocation_is_labelled_pointed(self) -> None:
        """`false` 不是「可自动触发」：清单必须标「点名唤醒」，否则收窄过的技能看起来没被收窄。"""
        root = self.copy_repo_inputs()
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 0, out)
        for name in ("ccccc", "change-linter", "code-review-expert", "yyyyy"):
            with self.subTest(skill=name):
                lines = [line for line in out.splitlines() if f"name={name}" in line]
                self.assertEqual(len(lines), 1, f"{name} 未出现在清单里：{out}")
                self.assertIn("点名唤醒", lines[0])
                self.assertNotIn("可自动触发", lines[0])

    def test_unrecognized_invocation_value_warns(self) -> None:
        """`disable-model-invocation: yes` 语义不确定，必须告警而不是静默当成「可自动」。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ppppp" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8").replace(
                "disable-model-invocation: true", "disable-model-invocation: yes"
            ),
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertIn("取值存疑(yes)", out)
        self.assertIn("语义不确定", out)
        strict_code, _ = self.run_cli(
            root / "scripts" / "validate.py", root, "--strict"
        )
        self.assertEqual(code, 0)
        self.assertEqual(strict_code, 1)

    def test_unknown_frontmatter_field_warns(self) -> None:
        """拼错的字段名会被静默忽略：`disable-model-invocationn` 会把仅手动技能变成「可自动」。"""
        root = self.copy_repo_inputs()
        self.rewrite_skill(
            root,
            "ppppp",
            "disable-model-invocation: true",
            "disable-model-invocationn: true",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("disable-model-invocationn", out)
        self.assertIn("未识别", out)

    def test_block_scalar_description_is_error(self) -> None:
        """`description: >-` 会被单行解析器读成字面量 `>-`，长度校验随之失效，必须报错。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        rewritten = []
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.startswith("description:"):
                rewritten.extend(["description: >-", "  学习最近 5 次提交的格式"])
            else:
                rewritten.append(line)
        target.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("块标量", out)

    def test_compatibility_over_limit_is_error(self) -> None:
        """`compatibility` 的 500 字符上限写在 CONTRIBUTING 里，超了必须报错。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "change-linter" / "SKILL.md"
        line = next(
            item
            for item in target.read_text(encoding="utf-8").splitlines()
            if item.startswith("compatibility:")
        )
        self.rewrite_skill(
            root, "change-linter", line, 'compatibility: "' + "x" * 501 + '"'
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("compatibility 长度 501 超过 500", out)

    def test_license_field_warns(self) -> None:
        """本仓库约定不写 license（根 LICENSE 兜底），出现即提醒，且不重复报成未知字段。"""
        root = self.copy_repo_inputs()
        self.rewrite_skill(root, "ccccc", "metadata:", "license: MIT\nmetadata:")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 0, out)
        self.assertIn("不要写 license 字段", out)
        self.assertNotIn("未识别", out)
        strict_code, strict_out = self.run_cli(
            root / "scripts" / "validate.py", root, "--strict"
        )
        self.assertEqual(strict_code, 1, strict_out)

    def test_compatibility_block_scalar_is_error(self) -> None:
        """`compatibility: >-` 与 description 一样会绕过 500 上限，必须报错。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "change-linter" / "SKILL.md"
        rewritten = []
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.startswith("compatibility:"):
                rewritten.extend(["compatibility: >-", "  " + "x" * 600])
            else:
                rewritten.append(line)
        target.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("compatibility 疑似 YAML 块标量", out)

    def test_empty_invocation_value_warns(self) -> None:
        """`disable-model-invocation:` 空值会被静默当成「可自动」，必须告警并在清单里标出。"""
        root = self.copy_repo_inputs()
        self.rewrite_skill(
            root,
            "ppppp",
            "disable-model-invocation: true",
            "disable-model-invocation:",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 0, out)
        self.assertIn("是空值", out)
        self.assertIn("取值存疑(空值)", out)
        strict_code, strict_out = self.run_cli(
            root / "scripts" / "validate.py", root, "--strict"
        )
        self.assertEqual(strict_code, 1, strict_out)

    def test_markdown_link_dead_pointer_is_error(self) -> None:
        """`[x](references/missing.md)` 这类链接形态同样要查，不能只看反引号。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n见 [坏链接](references/missing.md)。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("references/missing.md", out)
        self.assertIn("不存在", out)

    def test_template_placeholder_pointers_are_ignored(self) -> None:
        """模板里的 `<name>` 占位符不是真引用：照模板新建技能后，自检不能因此判红。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n详细规则 → `references/<name>.md`\n辅助脚本 → `scripts/<name>.py`\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("不存在", out)

    def test_frontmatter_comment_line_is_ignored(self) -> None:
        """模板里 `# disable-model-invocation: true` 是注释，不能报成未知字段。"""
        root = self.copy_repo_inputs()
        self.rewrite_skill(
            root,
            "ccccc",
            "metadata:",
            "# 注释行：metadata 说明\nmetadata:",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("未识别", out)

    def test_trailing_comment_after_value_is_ignored(self) -> None:
        """行尾注释不能混进字段值：`version: "X.Y.Z"  # 递增` 仍应通过格式校验。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        text = target.read_text(encoding="utf-8")
        line = next(item for item in text.splitlines() if item.startswith("  version:"))
        target.write_text(
            text.replace(line, line + "   # 随内容改动递增"), encoding="utf-8"
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("必须写成 X.Y.Z", out)

    def test_comment_only_metadata_value_keeps_subkey(self) -> None:
        """`metadata:   # 主数据` 仍是空值：下一层子键必须保留，不能误报缺 version。"""
        root = self.copy_repo_inputs()
        self.rewrite_skill(root, "ccccc", "\nmetadata:", "\nmetadata:   # 主数据")
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("缺少 metadata.version", out)

    def test_comment_only_description_is_reported_missing(self) -> None:
        """`description:   # TODO 待补` 等于没写描述，必须报缺失而不是放过。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        rewritten = [
            "description:   # TODO 待补" if line.startswith("description:") else line
            for line in target.read_text(encoding="utf-8").splitlines()
        ]
        target.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("缺少非空 description", out)

    def test_quoted_value_with_gt_prefix_is_not_block_scalar(self) -> None:
        """单行引号串以 `>=` 开头是合法的，不能判成块标量反过来要求改写。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "change-linter" / "SKILL.md"
        text = target.read_text(encoding="utf-8")
        line = next(
            item for item in text.splitlines() if item.startswith("compatibility:")
        )
        target.write_text(
            text.replace(line, 'compatibility: ">= Python 3.11; requires uv"'),
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("块标量", out)

    def test_pointer_anchor_is_normalized(self) -> None:
        """`references/x.md#L10` 的锚点不参与文件判定，两种写法都不许误报。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "change-linter" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n分级见 [规则](references/lint-levels.md#L10) 与 `references/lint-levels.md#L10`。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("不存在", out)

    def test_dot_slash_pointer_is_checked(self) -> None:
        """`./references/...` 是等价写法，死链同样要报。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n见 [死链](./references/missing.md)。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("references/missing.md", out)
        self.assertIn("不存在", out)

    def test_dot_slash_existing_pointer_passes(self) -> None:
        """`./references/...` 指向真实文件时，不得误报。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "change-linter" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n见 [规则](./references/lint-levels.md)。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)
        self.assertNotIn("不存在", out)

    def test_dead_file_pointer_is_error(self) -> None:
        """SKILL.md 引用了不存在的 references/ 文件时必须报错，不能让 --strict 全绿。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n详细规则见 `references/missing.md`。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("references/missing.md", out)
        self.assertIn("不存在", out)

    def test_bad_version_format_is_error(self) -> None:
        """`metadata.version` 必须是 X.Y.Z；不绑定具体版本号，只改格式。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        text = target.read_text(encoding="utf-8")
        line = next(item for item in text.splitlines() if item.startswith("  version:"))
        target.write_text(text.replace(line, '  version: "1.0"'), encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("metadata.version", out)

    def test_missing_version_warns(self) -> None:
        """缺失只告警：非 strict 退 0；--strict 下 warning 仍按失败处理。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        text = target.read_text(encoding="utf-8")
        line = next(item for item in text.splitlines() if item.startswith("  version:"))
        target.write_text(text.replace(f"metadata:\n{line}\n", ""), encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 0, out)
        self.assertIn("缺少 metadata.version", out)
        strict_code, strict_out = self.run_cli(
            root / "scripts" / "validate.py", root, "--strict"
        )
        self.assertEqual(strict_code, 1, strict_out)

    def test_duplicate_description_quoted_then_block_scalar_is_error(self) -> None:
        """重复 description：先合法引号串、后裸块标量，不能被前一处标记放过。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        rewritten = []
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.startswith("description:"):
                rewritten.extend(
                    [
                        'description: "第一行正常描述"',
                        "description: >-",
                        "  第二行块标量",
                    ]
                )
            else:
                rewritten.append(line)
        target.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("块标量", out)

    def test_duplicate_description_block_scalar_then_quoted_is_error(self) -> None:
        """反向顺序同样要报：任一处是裸块标量即记录，后一处合法也救不回来。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        rewritten = []
        for line in target.read_text(encoding="utf-8").splitlines():
            if line.startswith("description:"):
                rewritten.extend(
                    [
                        "description: >-",
                        "  第一行块标量",
                        'description: "第二行正常描述"',
                    ]
                )
            else:
                rewritten.append(line)
        target.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("块标量", out)

    def test_block_scalar_on_non_text_fields_has_no_length_hint(self) -> None:
        """metadata / allowed-tools 的裸块标量要报，但不能建议「加引号」或提长度上限。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "change-linter" / "SKILL.md"
        text = target.read_text(encoding="utf-8")
        text = text.replace("metadata:", "metadata: >-", 1)
        text = text.replace("allowed-tools:", "allowed-tools: >-", 1)
        target.write_text(text, encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("metadata 疑似 YAML 块标量", out)
        self.assertIn("allowed-tools 疑似 YAML 块标量", out)
        self.assertNotIn("绕过长度校验", out)
        self.assertIn("按映射或清单写成单行", out)

    def test_template_skill_name_is_error(self) -> None:
        """TEMPLATE-AGENTS.md 必须自包含：出现活跃技能名即 ERROR。"""
        root = self.copy_repo_inputs()
        template = root / "TEMPLATE-AGENTS.md"
        template.write_text(
            template.read_text(encoding="utf-8") + "\n- 详见 yyyyy 的验收规则。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("TEMPLATE-AGENTS.md", out)
        self.assertIn("活跃技能名 yyyyy", out)

    def test_template_output_style_and_read_skill_are_errors(self) -> None:
        """模板里回引已删除的 output-style 或复活「按需读 Skill」都要被拦。"""
        root = self.copy_repo_inputs()
        template = root / "TEMPLATE-AGENTS.md"
        template.write_text(
            template.read_text(encoding="utf-8")
            + "\n- 输出风格见 references/output-style.md。\n- 重复流程按需读 Skill。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("output-style", out)
        self.assertIn("按需读 Skill", out)

    def test_template_allowed_tool_names_and_internal_refs_pass(self) -> None:
        """允许工具名 / 内部 § 自指 / AGENTS.md 对象 / skill(s) 字样，不能误杀。"""
        root = self.copy_repo_inputs()
        template = root / "TEMPLATE-AGENTS.md"
        template.write_text(
            template.read_text(encoding="utf-8")
            + "\n- 经 npx skills add/update 或 install_local_skill 同步 ~/.agents/skills/**，"
            "见 §4/§5；skill 与 skills 字样可用，AGENTS.md 是约定文件。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)

    def test_agent_rule_reference_in_skill_is_error(self) -> None:
        """活跃 SKILL 里出现 `AGENTS §N` 规则引用即 ERROR，并给出 file:line。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8") + "\n按 AGENTS §3 执行。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("skills/ccccc/SKILL.md:", out)
        self.assertIn("AGENTS 规则引用", out)

    def test_template_agents_section_reference_is_error(self) -> None:
        """`TEMPLATE-AGENTS.md … §N` 的规则引用同样要拦（flow / 角色 / TEST 都扫）。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "role-factory" / "references" / "flow.md"
        target.write_text(
            target.read_text(encoding="utf-8") + "\n以 TEMPLATE-AGENTS.md §4 为准。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("TEMPLATE-AGENTS.md … §N", out)

    def test_description_type_enumeration_and_delivery_pointer_pass(self) -> None:
        """文档类型枚举与工作区 AGENTS.md 交付指针照旧放行，不扩大清理。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "ccccc" / "SKILL.md"
        target.write_text(
            target.read_text(encoding="utf-8")
            + "\n完整规则见工作区 AGENTS.md；文档类型含 AGENTS.md / README.md。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root, "--strict")
        self.assertEqual(code, 0, out)

    def test_output_style_reference_in_active_skill_is_error(self) -> None:
        """活跃 role / flow / TEST 不得回引 references/output-style。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "role-factory" / "references" / "roles" / "QA.md"
        target.write_text(
            target.read_text(encoding="utf-8") + "\n见 references/output-style.md。\n",
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("output-style", out)

    def test_readme_skill_count_mismatch_is_error(self) -> None:
        """README「除本仓库 N 个技能外」的 N 必须等于磁盘技能数。"""
        root = self.copy_repo_inputs()
        readme = root / "README.md"
        text = readme.read_text(encoding="utf-8")
        self.assertIn("除本仓库 8 个技能外", text)
        readme.write_text(
            text.replace("除本仓库 8 个技能外", "除本仓库 7 个技能外"), encoding="utf-8"
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("磁盘技能数 8 不一致", out)

    def test_install_inventory_missing_name_is_error(self) -> None:
        """install-toolchain references/skills.md 第 8 步清单漏掉活跃技能即 ERROR。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "install-toolchain" / "references" / "skills.md"
        text = target.read_text(encoding="utf-8")
        self.assertIn("`aaaaa`（外部专家咨询编排，仅手动）、", text)
        target.write_text(
            text.replace("`aaaaa`（外部专家咨询编排，仅手动）、", "", 1),
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("漏了: aaaaa", out)
        self.assertIn("不一致", out)

    def test_install_inventory_extra_name_is_error(self) -> None:
        """第 8 步清单多出磁盘上不存在的技能名也要报。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "install-toolchain" / "references" / "skills.md"
        text = target.read_text(encoding="utf-8")
        self.assertIn("`install-toolchain`（本安装流程，仅手动）", text)
        target.write_text(
            text.replace(
                "`install-toolchain`（本安装流程，仅手动）",
                "`install-toolchain`（本安装流程，仅手动）、`ghost`（不存在）",
                1,
            ),
            encoding="utf-8",
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("多出: ghost", out)

    def test_install_inventory_wrong_declared_count_is_error(self) -> None:
        """「含 N 个技能」的数字与名单 / 磁盘不一致即 ERROR。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "install-toolchain" / "references" / "skills.md"
        text = target.read_text(encoding="utf-8")
        self.assertIn("含 8 个技能：", text)
        target.write_text(
            text.replace("含 8 个技能：", "含 7 个技能：", 1), encoding="utf-8"
        )
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("含 7 个技能", out)

    def test_install_inventory_missing_clause_is_error(self) -> None:
        """第 8 步没有「含 N 个技能：…」句（或出现多句）即 ERROR。"""
        root = self.copy_repo_inputs()
        target = root / "skills" / "install-toolchain" / "references" / "skills.md"
        text = target.read_text(encoding="utf-8")
        new_text = re.sub(
            r"含 8 个技能[：:][^。\n]+。", "含技能清单见仓库 README。", text, count=1
        )
        self.assertNotEqual(new_text, text)
        target.write_text(new_text, encoding="utf-8")
        code, out = self.run_cli(root / "scripts" / "validate.py", root)
        self.assertEqual(code, 1, out)
        self.assertIn("第 8 步需恰有一句", out)


def main(argv: list[str] | None = None) -> int:
    """运行全部用例：无相关改动早退，慢测默认跳过并显式计数。"""
    args = list(sys.argv[1:] if argv is None else argv)
    force = "--force" in args
    unknown = [arg for arg in args if arg != "--force"]
    if unknown:
        print(f"忽略未知参数: {' '.join(unknown)}（只支持 --force）", flush=True)
    if not force and not CS_SLOW:
        reason = skip_if_nothing_changed()
        if reason is not None:
            print(reason, flush=True)
            return 0
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    slow = count_slow_tests(suite)
    skipped_slow = 0 if CS_SLOW else slow
    if skipped_slow:
        print(f"已跳过 {skipped_slow} 条慢测，用 CS_SLOW=1 全跑", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(
        f"跳过 {len(result.skipped)} 条"
        f"（慢测 {skipped_slow} 条，环境跳过 {len(result.skipped) - skipped_slow} 条）",
        flush=True,
    )
    if not result.wasSuccessful():
        return 1
    head_proc = _git("rev-parse", "HEAD")
    if head_proc is not None and head_proc.returncode == 0:
        record_passed_run(head_proc.stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
