"""Offline and real-uv regression tests for the CBSD workspace scaffold."""

import ast
import contextlib
import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCAFFOLD = ROOT / "skills" / "uv-workspace-init" / "scripts" / "scaffold.py"
SKILLS_REF = ROOT / "skills" / "install-toolchain" / "references" / "skills.md"
LINTER_DEPENDENT = frozenset({"change-linter"})
COMPONENTS = ("component-a", "component-b", "component-c")
PROJECTS = {
    "project-a": ("component-a", "component-b"),
    "project-b": ("component-a", "component-c"),
}
LEGACY_TERM = "po" + "ly" + "li" + "th"
UV_PATH = shutil.which("uv")
UV = UV_PATH or "uv"


def expected_files():
    files = {
        ".gitignore",
        "AGENTS.md",
        "README.md",
        "docs/uv-workspace-cbsd.md",
        "pyproject.toml",
    }
    for name in COMPONENTS:
        package = name.replace("-", "_")
        files.update(
            {
                f"components/{name}/pyproject.toml",
                f"components/{name}/src/{package}/__init__.py",
            }
        )
    for name in PROJECTS:
        package = name.replace("-", "_")
        files.update(
            {
                f"projects/{name}/pyproject.toml",
                f"projects/{name}/src/{package}/__init__.py",
                f"projects/{name}/src/{package}/__main__.py",
            }
        )
    return files


def run_scaffold(*args):
    # Fixed argv: invoke this repository's own scaffold with the current interpreter.
    return subprocess.run(  # noqa: S603
        [sys.executable, str(SCAFFOLD), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def run_uv(cwd, *args):
    # Fixed argv: uv subcommands with constants or test-created paths only.
    return subprocess.run(  # noqa: S603
        [UV, *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def snapshot(root):
    return {
        path.relative_to(root).as_posix(): path.read_bytes() if path.is_file() else None
        for path in sorted(root.rglob("*"))
    }


def read_toml(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def load_scaffold_module():
    spec = importlib.util.spec_from_file_location(
        "uv_workspace_scaffold_test", SCAFFOLD
    )
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load {SCAFFOLD}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def probe_uv_offline():
    """Return an environment reason if uv cannot resolve an independent known-good fixture offline."""
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "pyproject.toml").write_text(
            '[tool.uv.workspace]\nmembers = ["packages/*"]\n', encoding="utf-8"
        )
        package = root / "packages" / "probe"
        (package / "src" / "probe").mkdir(parents=True)
        (package / "pyproject.toml").write_text(
            '[project]\nname = "probe"\nversion = "0.1.0"\nrequires-python = ">=3.13"\n'
            'dependencies = []\n\n[build-system]\nrequires = ["uv_build>=0.11.3,<0.12.0"]\n'
            'build-backend = "uv_build"\n',
            encoding="utf-8",
        )
        (package / "src" / "probe" / "__init__.py").write_text("", encoding="utf-8")
        result = run_uv(root, "sync", "--offline", "--package", "probe")
        if result.returncode == 0:
            return None
        return (result.stderr or result.stdout).strip() or f"exit {result.returncode}"


class _TempCase(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp.cleanup)
        self.tmp = Path(self._temp.name)

    def generate(self, name="starter"):
        target = self.tmp / name
        result = run_scaffold("--target", str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        return target


class ScaffoldUnitTests(_TempCase):
    def test_help_lists_options_and_defaults(self):
        result = run_scaffold("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for option in ("--target", "--dry-run"):
            self.assertIn(option, result.stdout)
        self.assertIn("default: False", result.stdout)
        for option in ("--force", "--overwrite", "--sync", "--build"):
            self.assertNotIn(option, result.stdout)

    def test_dry_run_prints_plan_without_writing(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        missing = self.tmp / "missing"
        for target in (missing, empty):
            result = run_scaffold("--target", str(target), "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            for relative in expected_files():
                self.assertIn(relative, result.stdout)
            if target == missing:
                self.assertFalse(missing.exists())
            else:
                self.assertEqual(list(empty.iterdir()), [])

    def test_generates_exact_17_file_tree_without_lockfile(self):
        target = self.generate()
        actual = {
            path.relative_to(target).as_posix()
            for path in target.rglob("*")
            if path.is_file()
        }
        self.assertEqual(actual, expected_files())
        self.assertEqual(len(actual), 17)
        self.assertFalse((target / "uv.lock").exists())
        self.assertEqual(list(self.tmp.iterdir()), [target])

    def test_root_is_virtual_workspace_only(self):
        target = self.generate()
        root = read_toml(target / "pyproject.toml")
        self.assertEqual(
            root,
            {
                "tool": {
                    "uv": {"workspace": {"members": ["components/*", "projects/*"]}}
                }
            },
        )
        ignored = (target / ".gitignore").read_text(encoding="utf-8").splitlines()
        for entry in (".venv/", "__pycache__/", "dist/"):
            self.assertIn(entry, ignored)
        self.assertNotIn("uv.lock", ignored)

    def test_component_members_are_self_contained_library_packages(self):
        target = self.generate()
        for name in COMPONENTS:
            base = target / "components" / name
            package = name.replace("-", "_")
            config = read_toml(base / "pyproject.toml")
            self.assertEqual(config["project"]["name"], name)
            self.assertEqual(config["project"]["version"], "0.1.0")
            self.assertEqual(config["project"]["requires-python"], ">=3.13")
            self.assertEqual(config["project"]["dependencies"], [])
            self.assertEqual(
                config["build-system"],
                {
                    "requires": ["uv_build>=0.11.3,<0.12.0"],
                    "build-backend": "uv_build",
                },
            )
            self.assertNotIn("tool", config)
            self.assertEqual(
                [path.name for path in (base / "src").iterdir()], [package]
            )
            source = (base / "src" / package / "__init__.py").read_text(
                encoding="utf-8"
            )
            self.assertIn("def describe()", source)
            self.assertIn("__all__", source)
            self.assertFalse((base / "src" / package / "__main__.py").exists())

    def test_projects_compose_only_declared_components(self):
        target = self.generate()
        for name, dependencies in PROJECTS.items():
            config = read_toml(target / "projects" / name / "pyproject.toml")
            self.assertEqual(config["project"]["name"], name)
            self.assertEqual(config["project"]["version"], "0.1.0")
            self.assertEqual(config["project"]["requires-python"], ">=3.13")
            self.assertEqual(config["project"]["dependencies"], list(dependencies))
            self.assertEqual(
                config["tool"]["uv"]["sources"],
                {dep: {"workspace": True} for dep in dependencies},
            )
            self.assertEqual(
                config["build-system"],
                {
                    "requires": ["uv_build>=0.11.3,<0.12.0"],
                    "build-backend": "uv_build",
                },
            )
            src = target / "projects" / name / "src" / name.replace("-", "_")
            self.assertTrue((src / "__init__.py").is_file())
            self.assertTrue((src / "__main__.py").is_file())

    def test_entry_points_and_adaptation_live_only_in_project_src(self):
        target = self.generate()
        main_files = sorted(
            path.relative_to(target).as_posix() for path in target.rglob("__main__.py")
        )
        self.assertEqual(
            main_files,
            [
                "projects/project-a/src/project_a/__main__.py",
                "projects/project-b/src/project_b/__main__.py",
            ],
        )
        for path in target.rglob("*.py"):
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        for name, dependencies in PROJECTS.items():
            package = name.replace("-", "_")
            path = target / "projects" / name / "src" / package / "__main__.py"
            text = path.read_text(encoding="utf-8")
            self.assertIn("def main()", text)
            self.assertIn('if __name__ == "__main__"', text)
            tree = ast.parse(text)
            imported = {
                node.module
                for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom) and node.module
            }
            self.assertEqual(imported, {dep.replace("-", "_") for dep in dependencies})
        for name in COMPONENTS:
            package = name.replace("-", "_")
            path = target / "components" / name / "src" / package / "__init__.py"
            tree = ast.parse(path.read_text(encoding="utf-8"))
            imports = [
                node
                for node in ast.walk(tree)
                if isinstance(node, (ast.Import, ast.ImportFrom))
            ]
            self.assertEqual(imports, [])

    def test_generated_content_has_no_forbidden_legacy_terms_or_build_hooks(self):
        target = self.generate()
        text = "\n".join(
            path.read_text(encoding="utf-8")
            for path in target.rglob("*")
            if path.is_file()
        )
        self.assertNotIn(LEGACY_TERM, text.casefold())
        for name in (*COMPONENTS, *PROJECTS):
            folder = "components" if name in COMPONENTS else "projects"
            config = read_toml(target / folder / name / "pyproject.toml")
            self.assertEqual(config["build-system"]["build-backend"], "uv_build")
            if name in COMPONENTS:
                self.assertNotIn("tool", config)
            else:
                self.assertEqual(set(config["tool"]), {"uv"})
        readme = (target / "README.md").read_text(encoding="utf-8")
        for text_part in (
            "uv sync --package project-a",
            "uv tree --package project-a",
            "import project_a, component_a, component_b",
            "import component_c",
            "uv sync --package project-b",
            "uv tree --package project-b",
            "import project_b, component_a, component_c",
            "import component_b",
            "会安装全部 5 个成员",
            "不构建 / 不交付 component-c",
            "只含",
            "项目内规范单一真源",
            "[`docs/uv-workspace-cbsd.md`](docs/uv-workspace-cbsd.md)",
            "[`AGENTS.md`](AGENTS.md)",
        ):
            self.assertIn(text_part, readme)

    def test_generated_docs_agents_and_readme_are_self_explanatory(self):
        target = self.generate()
        docs = (target / "docs" / "uv-workspace-cbsd.md").read_text(encoding="utf-8")
        agents = (target / "AGENTS.md").read_text(encoding="utf-8")
        readme = (target / "README.md").read_text(encoding="utf-8")
        self.assertIn("不需要安装外部技能", docs)
        for text_part in (
            "CBSD（基于构件的软件开发）",
            "component（构件）",
            "project（交付组合）",
            "components/<name>/",
            "projects/<name>/",
            "[tool.uv.workspace]",
            'members = ["components/*", "projects/*"]',
            "根级 `[tool.uv.sources]`",
            "component-x = { workspace = true }",
            "只列本包实际使用的组件",
            "必须无环",
            "不得依赖 projects",
            "第三方依赖由各包自持",
            "入口与 `__main__.py` 只在 project 的 `src` 中",
            'build-backend = "uv_build"',
            "共享一个 `.venv` 与根 `uv.lock`",
            "`project-a` 依赖 `component-a`、`component-b`",
            "`project-b` 依赖 `component-a`、`component-c`",
            "`component-c` 属于 project-b，不属于 project-a",
            "新增 component",
            "新增 project",
            "uv sync --package project-a",
            "uv tree --package project-a",
            "uv run --package project-a --no-sync python -c",
            "import component_c",
            "uv sync --package project-b",
            "uv tree --package project-b",
            "uv run --package project-b --no-sync python -c",
            "import component_b",
            "会安装全部 5 个成员",
            "不能把它当作 project-a 的隔离证据",
            "uv build --package project-a",
            "三个独立 wheel",
            "不构建 / 不交付 component-c",
            "不是单个 project wheel 的自包含闭包",
            "不把 source 全量化",
            "开始修改前先读本文件",
            "不依赖安装任何技能",
        ):
            self.assertIn(text_part, docs)
        for text_part in (
            "开始前必读",
            "修改任何文件前，先阅读 `docs/uv-workspace-cbsd.md`",
            "`README.md`",
            "按需阅读受影响 component 的公共接口与代码",
            "不依赖安装任何技能",
            "不添加根级 `[tool.uv.sources]`",
            "只列本包实际使用的组件",
            "普通 `uv sync` 不能作为隔离证据",
        ):
            self.assertIn(text_part, agents)
        for text_part in (
            "项目内规范单一真源",
            "[`docs/uv-workspace-cbsd.md`](docs/uv-workspace-cbsd.md)",
            "[`AGENTS.md`](AGENTS.md)",
            "开始修改前先读规范文档与本文件",
        ):
            self.assertIn(text_part, readme)
        for text in (docs, agents, readme):
            self.assertNotIn(LEGACY_TERM, text.casefold())

    def test_invalid_target_and_args_are_rejected_without_writes(self):
        file_target = self.tmp / "existing-file"
        file_target.write_text("keep", encoding="utf-8")
        blocked = self.tmp / "blocker"
        blocked.write_text("keep-blocker", encoding="utf-8")
        missing_parent = self.tmp / "missing" / "target"
        before = snapshot(self.tmp)
        cases = [
            (),
            ("--dry-run",),
            ("--target", str(self.tmp / "unknown"), "--unknown"),
            ("--target", ""),
            ("--target", str(self.tmp / "force"), "--force"),
            ("--target", str(missing_parent)),
            ("--target", str(blocked / "child")),
            ("--target", str(file_target)),
            ("--target", str(file_target), "--dry-run"),
            ("--target", str(Path(self.tmp).anchor)),
        ]
        for args in cases:
            with self.subTest(args=args):
                result = run_scaffold(*args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse((self.tmp / "unknown").exists())
                self.assertFalse((self.tmp / "force").exists())
        self.assertEqual(snapshot(self.tmp), before)
        self.assertEqual(file_target.read_text(encoding="utf-8"), "keep")
        self.assertEqual(blocked.read_text(encoding="utf-8"), "keep-blocker")
        self.assertFalse((blocked / "child").exists())
        self.assertFalse(missing_parent.exists())
        self.assertFalse((self.tmp / "missing").exists())

    def test_existing_target_and_repeat_run_refused_unchanged(self):
        nonempty = self.tmp / "nonempty"
        nonempty.mkdir()
        (nonempty / ".hidden").write_bytes(b"hidden")
        before = snapshot(nonempty)
        self.assertEqual(run_scaffold("--target", str(nonempty)).returncode, 2)
        self.assertEqual(snapshot(nonempty), before)
        target = self.generate()
        generated = snapshot(target)
        self.assertEqual(run_scaffold("--target", str(target)).returncode, 2)
        self.assertEqual(snapshot(target), generated)

    def test_write_failure_mid_generation_rolls_back(self):
        for existed in (True, False):
            with self.subTest(existed=existed):
                target = self.tmp / f"rollback-{existed}"
                if existed:
                    target.mkdir()
                module = load_scaffold_module()
                original = module._write_file
                calls = {"count": 0}

                def failing_write(
                    destination, content, created, state=calls, original_fn=original
                ):
                    state["count"] += 1
                    if state["count"] == 2:
                        raise OSError("simulated write failure")
                    original_fn(destination, content, created)

                module._write_file = failing_write
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    rc = module.main(["--target", str(target)])
                self.assertEqual(rc, 1)
                self.assertIn("simulated write failure", stderr.getvalue())
                if existed:
                    self.assertEqual(list(target.iterdir()), [])
                else:
                    self.assertFalse(target.exists())

        for existed in (True, False):
            with self.subTest(cleanup_existed=existed):
                target = self.tmp / f"cleanup-error-{existed}"
                if existed:
                    target.mkdir()
                module = load_scaffold_module()
                plan = module.build_plan()
                first_relative = sorted(plan)[0]
                blocked_file = target / first_relative
                original_write = module._write_file
                original_unlink = Path.unlink
                calls = {"count": 0}

                def failing_write(
                    destination,
                    content,
                    created,
                    state=calls,
                    original_fn=original_write,
                ):
                    state["count"] += 1
                    if state["count"] == 2:
                        raise OSError("simulated write failure")
                    original_fn(destination, content, created)

                def failing_unlink(
                    path,
                    *args,
                    state=blocked_file,
                    original_fn=original_unlink,
                    **kwargs,
                ):
                    if path == state:
                        raise PermissionError("simulated cleanup failure")
                    return original_fn(path, *args, **kwargs)

                module._write_file = failing_write
                stderr = io.StringIO()
                with mock.patch.object(Path, "unlink", failing_unlink):
                    with contextlib.redirect_stderr(stderr):
                        rc = module.main(["--target", str(target)])
                self.assertEqual(rc, 1)
                message = stderr.getvalue()
                self.assertIn("simulated write failure", message)
                self.assertIn("cleanup errors:", message)
                self.assertIn(f"{blocked_file}: simulated cleanup failure", message)
                self.assertEqual(
                    blocked_file.read_text(encoding="utf-8"), plan[first_relative]
                )
                self.assertEqual(
                    [path.relative_to(target).as_posix() for path in target.rglob("*")],
                    [first_relative.as_posix()],
                )

    def test_script_is_stdlib_only_without_network_or_subprocess(self):
        tree = ast.parse(SCAFFOLD.read_text(encoding="utf-8"))
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imports.add(node.module.split(".")[0])
        self.assertLessEqual(imports, set(sys.stdlib_module_names))
        forbidden = {
            "subprocess",
            "socket",
            "ssl",
            "urllib",
            "http",
            "ftplib",
            "smtplib",
            "requests",
            "httpx",
        }
        self.assertFalse(imports & forbidden)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and (
                node.attr in {"system", "popen", "startfile"}
                or node.attr.startswith(("exec", "spawn"))
            ):
                self.fail(f"external command attribute found: {node.attr}")


class UvIntegrationTests(_TempCase):
    @classmethod
    def setUpClass(cls):
        if UV_PATH is None:
            raise unittest.SkipTest("uv unavailable on PATH")
        failure = probe_uv_offline()
        if failure:
            raise unittest.SkipTest(
                f"uv offline fixture unavailable: {failure.splitlines()[-1]}"
            )

    def _sync(self, target, package):
        result = run_uv(target, "sync", "--offline", "--package", package)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def _python(self, target, package, *args):
        return run_uv(
            target,
            "run",
            "--offline",
            "--package",
            package,
            "--no-sync",
            "python",
            *args,
        )

    def _import(self, target, package, code):
        return self._python(target, package, "-c", code)

    def test_real_uv_project_a_environment_closure(self):
        target = self.generate()
        self._sync(target, "project-a")
        tree = run_uv(target, "tree", "--offline", "--package", "project-a")
        self.assertEqual(tree.returncode, 0, tree.stderr)
        self.assertIn("project-a", tree.stdout)
        self.assertIn("component-a", tree.stdout)
        self.assertIn("component-b", tree.stdout)
        self.assertNotIn("component-c", tree.stdout)
        self.assertNotIn("project-b", tree.stdout)
        ok = self._import(
            target, "project-a", "import project_a, component_a, component_b"
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)
        bad = self._import(target, "project-a", "import component_c")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("ModuleNotFoundError", bad.stderr)
        entry = self._python(target, "project-a", "-m", "project_a")
        self.assertEqual(entry.returncode, 0, entry.stderr)
        self.assertEqual(entry.stdout.strip(), "component-a component-b")

    def test_real_uv_project_b_environment_closure(self):
        target = self.generate()
        self._sync(target, "project-b")
        tree = run_uv(target, "tree", "--offline", "--package", "project-b")
        self.assertEqual(tree.returncode, 0, tree.stderr)
        self.assertIn("component-a", tree.stdout)
        self.assertIn("component-c", tree.stdout)
        self.assertNotIn("component-b", tree.stdout)
        self.assertNotIn("project-a", tree.stdout)
        ok = self._import(
            target, "project-b", "import project_b, component_a, component_c"
        )
        self.assertEqual(ok.returncode, 0, ok.stderr)
        bad = self._import(target, "project-b", "import component_b")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("ModuleNotFoundError", bad.stderr)
        entry = self._python(target, "project-b", "-m", "project_b")
        self.assertEqual(entry.returncode, 0, entry.stderr)
        self.assertEqual(entry.stdout.strip(), "component-a component-c")

    def test_plain_uv_sync_installs_all_members_not_isolation_proof(self):
        target = self.generate()
        sync = run_uv(target, "sync", "--offline")
        self.assertEqual(sync.returncode, 0, sync.stderr)
        all_members = self._import(target, "project-a", "import component_c")
        self.assertEqual(all_members.returncode, 0, all_members.stderr)
        self._sync(target, "project-a")
        after = self._import(target, "project-a", "import component_c")
        self.assertNotEqual(after.returncode, 0)
        self.assertIn("ModuleNotFoundError", after.stderr)

    def test_uv_build_wheels_only_own_package_and_delivery_set(self):
        target = self.generate()
        wheels = {}
        for name in (
            "project-a",
            "project-b",
            "component-a",
            "component-b",
            "component-c",
        ):
            out_dir = target / "dist" / name
            result = run_uv(
                target,
                "build",
                "--offline",
                "--package",
                name,
                "--out-dir",
                str(out_dir),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            produced = sorted(out_dir.glob("*.whl"))
            self.assertEqual(len(produced), 1)
            wheels[name] = produced[0]
        expected_tops = {
            "project-a": {"project_a", "project_a-0.1.0.dist-info"},
            "project-b": {"project_b", "project_b-0.1.0.dist-info"},
            "component-a": {"component_a", "component_a-0.1.0.dist-info"},
            "component-b": {"component_b", "component_b-0.1.0.dist-info"},
            "component-c": {"component_c", "component_c-0.1.0.dist-info"},
        }
        for name, wheel in wheels.items():
            with zipfile.ZipFile(wheel) as archive:
                tops = {entry.split("/", 1)[0] for entry in archive.namelist()}
            self.assertEqual(tops, expected_tops[name])
        self.assertNotIn(
            wheels["component-c"],
            {wheels["project-a"], wheels["component-a"], wheels["component-b"]},
        )


class RepoGuardTests(unittest.TestCase):
    def test_repo_inventory_docs_stay_in_sync(self):
        skills = sorted(
            path.name
            for path in (ROOT / "skills").iterdir()
            if path.is_dir() and not path.name.startswith((".", "_"))
        )
        self.assertEqual(len(skills), 9)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("除本仓库 9 个技能外", readme)
        self.assertIn(f"其余 {len(skills) - len(LINTER_DEPENDENT)} 个技能", readme)
        self.assertIn("./skills/uv-workspace-init/SKILL.md", readme)
        readme_rows = [
            line for line in readme.splitlines() if "uv-workspace-init/SKILL.md" in line
        ]
        self.assertEqual(len(readme_rows), 1)
        self.assertIn("仅手动", readme_rows[0])
        self.assertNotIn("可自动触发", readme_rows[0])
        skill = (ROOT / "skills" / "uv-workspace-init" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("disable-model-invocation: true", skill)
        self.assertIn('version: "1.1.2"', skill)
        self.assertIn("/uv-workspace-init", skill)
        self.assertIn("Manual-only", skill)
        self.assertIn("**仅手动**", skill)
        ref = SKILLS_REF.read_text(encoding="utf-8")
        rows = [line for line in ref.splitlines() if "含 9 个技能" in line]
        self.assertEqual(len(rows), 1)
        for name in skills:
            self.assertIn(f"`{name}`", rows[0])
        self.assertIn("`uv-workspace-init`（初始化 CBSD", rows[0])
        self.assertIn("仅手动）", rows[0])


if __name__ == "__main__":
    unittest.main()
