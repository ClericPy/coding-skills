#!/usr/bin/env python
"""技能安装的黑盒回归用例。

在临时项目里真跑 `npx skills add`，断言安装落点、产物完整性、幂等性与调用方式是否被保留。
需要 npx 与网络：任一不可用时整个类自动跳过（离线开发不受影响）。

放在仓库根 `tests/` 而不是技能目录内 —— 技能目录会被 `npx skills add` 整包分发。
运行：uv run --no-project tests/test_install.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
NPX = shutil.which("npx") or ""
GIT = shutil.which("git") or ""

CLI_TIMEOUT_SECONDS = 240


def _tracked_skill_names() -> tuple[str, ...]:
    """仓库跟踪的 skills/ 子目录名。

    运行时注入的未跟踪目录（如工作副本里的 `.pi/skills/`）不属于仓库技能源，
    拿整个工作副本当安装源会让 `npx skills add` 装出额外技能。
    """
    if not GIT:
        return ()
    proc = subprocess.run(  # noqa: S603
        [GIT, "ls-files", "-z", "--", "skills"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=CLI_TIMEOUT_SECONDS,
        check=False,
    )
    if proc.returncode != 0:
        return ()
    names = {
        Path(entry).parts[1]
        for entry in proc.stdout.split("\0")
        if entry and len(Path(entry).parts) > 2
    }
    return tuple(sorted(name for name in names if (SKILLS_DIR / name).is_dir()))


# 以跟踪清单为准：技能目录增减时用例自动跟随，不再手工同步清单
ALL_SKILLS = _tracked_skill_names() or tuple(
    path.parent.name for path in sorted(SKILLS_DIR.glob("*/SKILL.md"))
)

# 安装目标 harness：用一个 CLI 认的 agent 键做黑盒回归，落点即该 agent 自己的 skills 目录
AGENT = "claude-code"
AGENT_DIR = ".claude"


def _skills_cli_available() -> bool:
    """探测 skills CLI 是否可用；无 npx 或离线时返回 False。"""
    if not NPX:
        return False
    try:
        proc = subprocess.run(  # noqa: S603
            [NPX, "-y", "skills", "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=CLI_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return proc.returncode == 0


@unittest.skipIf(not GIT, "需要 git 才能构造临时项目")
class InstallCliTest(unittest.TestCase):
    """`npx skills add` 的安装行为回归。"""

    source: Path

    @classmethod
    def setUpClass(cls) -> None:
        if not _skills_cli_available():
            raise unittest.SkipTest("skills CLI 不可用（缺 npx 或离线），跳过安装测试")
        # 安装源只放仓库跟踪的技能目录，工作副本里的其他内容（`.pi/skills/` 等）不参与
        cls.source = Path(tempfile.mkdtemp(prefix="coding-skills-source-"))
        cls.addClassCleanup(lambda: shutil.rmtree(cls.source, ignore_errors=True))
        (cls.source / "skills").mkdir()
        for name in ALL_SKILLS:
            shutil.copytree(
                SKILLS_DIR / name,
                cls.source / "skills" / name,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="coding-skills-install-"))
        # 传零参可调用对象：addCleanup 的 *args/**kwargs 转发会让类型检查器误判 rmtree 签名
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def new_project(self, name: str = "proj") -> Path:
        """建一个临时 git 项目。"""
        project = self.tmp / name
        project.mkdir()
        subprocess.run(  # noqa: S603
            [GIT, "init", "-q"], cwd=str(project), capture_output=True, check=True
        )
        return project

    def skills_cli(self, cwd: Path, *args: str) -> tuple[int, str]:
        """调用 skills CLI；参数由本测试构造，npx 为解析后的绝对路径。"""
        proc = subprocess.run(  # noqa: S603
            [NPX, "-y", "skills", *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=CLI_TIMEOUT_SECONDS,
            check=False,
        )
        return proc.returncode, proc.stdout + proc.stderr

    def add(self, cwd: Path, *args: str) -> tuple[int, str]:
        """从临时源目录（只含跟踪的技能目录）安装技能。"""
        return self.skills_cli(cwd, "add", str(self.source), *args, "-y")

    def test_list_reports_all_skills(self) -> None:
        code, out = self.skills_cli(self.tmp, "add", str(self.source), "--list")
        self.assertEqual(code, 0, out)
        for name in ALL_SKILLS:
            self.assertIn(name, out, f"--list 未列出 {name}")

    def test_single_agent_install_copies_all_skills(self) -> None:
        project = self.new_project()
        code, out = self.add(project, "-a", AGENT)
        self.assertEqual(code, 0, out)
        installed = project / AGENT_DIR / "skills"
        self.assertEqual(
            sorted(p.name for p in installed.iterdir()), sorted(ALL_SKILLS)
        )
        for name in ALL_SKILLS:
            skill_file = installed / name / "SKILL.md"
            self.assertTrue(skill_file.is_file(), f"{name}/SKILL.md 缺失")
            self.assertFalse(
                skill_file.is_symlink(), f"{name} 应为真实拷贝而非符号链接"
            )
        self.assertTrue(
            (project / "skills-lock.json").is_file(), "缺少 skills-lock.json"
        )

    def test_installed_files_match_source_byte_for_byte(self) -> None:
        """安装不得改写任何源文件（含 frontmatter）；Python 缓存不参与比对。"""
        project = self.new_project()
        code, out = self.add(project, "-a", AGENT)
        self.assertEqual(code, 0, out)
        for name in ALL_SKILLS:
            with self.subTest(skill=name):
                self.assert_same_tree(
                    SKILLS_DIR / name, project / AGENT_DIR / "skills" / name
                )

    def test_invocation_mode_survives_install(self) -> None:
        """装完后三种调用方式（仅手动 / 点名唤醒 / 可自动）必须原样保留。"""
        project = self.new_project()
        code, out = self.add(project, "-a", AGENT)
        self.assertEqual(code, 0, out)
        installed = project / AGENT_DIR / "skills"
        manual = (installed / "ppppp" / "SKILL.md").read_text(encoding="utf-8")
        automatic = (installed / "role-factory" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        pointed = (installed / "code-review-expert" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("disable-model-invocation: true", manual)
        self.assertIn("disable-model-invocation: false", pointed)
        self.assertNotIn("disable-model-invocation", automatic)

    def test_reinstall_is_idempotent(self) -> None:
        project = self.new_project()
        self.assertEqual(self.add(project, "-a", AGENT)[0], 0)
        code, out = self.add(project, "-a", AGENT)
        self.assertEqual(code, 0, out)
        installed = project / AGENT_DIR / "skills"
        self.assertEqual(
            sorted(p.name for p in installed.iterdir()), sorted(ALL_SKILLS)
        )

    def test_single_skill_install(self) -> None:
        project = self.new_project()
        code, out = self.add(project, "--skill", "ccccc", "-a", AGENT)
        self.assertEqual(code, 0, out)
        installed = project / AGENT_DIR / "skills"
        self.assertEqual([p.name for p in installed.iterdir()], ["ccccc"])

    @staticmethod
    def _source_files(root: Path) -> list[Path]:
        """列出参与比对的文件；跳过 __pycache__ 与 *.pyc（生成物不是源文件）。"""
        return sorted(
            path.relative_to(root)
            for path in root.rglob("*")
            if path.is_file()
            and "__pycache__" not in path.parts
            and path.suffix != ".pyc"
        )

    def assert_same_tree(self, source: Path, installed: Path) -> None:
        """逐文件字节级比对两个目录，忽略 Python 缓存。"""
        source_files = self._source_files(source)
        installed_files = self._source_files(installed)
        self.assertEqual(source_files, installed_files)
        for relative in source_files:
            self.assertEqual(
                (source / relative).read_bytes(),
                (installed / relative).read_bytes(),
                f"{relative} 内容与源不一致",
            )


def main() -> int:
    """运行全部用例。"""
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
