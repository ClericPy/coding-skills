"""Create an offline CBSD uv workspace starter."""

import argparse
import sys
from pathlib import Path

ROOT_PYPROJECT = """[tool.uv.workspace]
members = ["components/*", "projects/*"]
"""

GITIGNORE = """.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
dist/
*.egg-info/
"""

README = """# CBSD Python monorepo starter

本骨架用纯 uv workspace 管理 CBSD（基于构件的软件开发）：component 是可复用、独立包与接口的成员；
project 只组合实际需要的构件，并承载入口与适配。

## 结构与规则

- `components/<component-name>/` 是独立构件包，`src/<component_name>/__init__.py` 暴露包根公共接口；构件不写入口。
- `projects/<project-name>/` 是交付组合，只依赖实际使用的构件；
  入口与适配逻辑只在 `projects/<project-name>/src/<project_name>/__main__.py` 的 `main`。
- 根 `pyproject.toml` 只声明 workspace 成员，不写根级 `[tool.uv.sources]`；
  本地依赖在消费方的 `[tool.uv.sources]` 显式写 `{ workspace = true }`，只列本包用到的组件。
- 共享根 `uv.lock` 由 uv 生成；本脚手架只生成文件，不联网、不运行 uv、不写锁。

## 验证环境闭包（从干净状态开始）

项目级 `uv sync` 会按 project 安装依赖，`--no-sync` 运行不重新同步。
必须先执行 `uv sync --package project-a`（不能先普通 `uv sync`）：

```bash
uv sync --package project-a
uv tree --package project-a
uv run --package project-a --no-sync python -c "import project_a, component_a, component_b"
uv run --package project-a --no-sync python -c "import component_c"
uv run --package project-a --no-sync python -m project_a
```

预期：tree 只显示 project-a 下的 component-a、component-b（无 component-c / project-b）；
正向 import exit 0；`import component_c` 失败（`ModuleNotFoundError`，exit 1）；
入口输出 `component-a component-b`。

project-b 对称验证：

```bash
uv sync --package project-b
uv tree --package project-b
uv run --package project-b --no-sync python -c "import project_b, component_a, component_c"
uv run --package project-b --no-sync python -c "import component_b"
uv run --package project-b --no-sync python -m project_b
```

预期：tree 只显示 component-a、component-c；`import component_b` 失败；入口输出 `component-a component-c`。

**不要用普通 `uv sync` 当隔离证据**：普通 `uv sync`（不带 `--package`）会安装全部 5 个成员，
之后在 project-a 的运行环境里 `import component_c` 也会成功；
从干净状态执行 `uv sync --package project-a` 才会收敛到该项目所需成员。
共享 `.venv` 下 Python 不强制依赖隔离；参考官方文档 <https://docs.astral.sh/uv/concepts/projects/workspaces/>。

## 按成员构建与交付

```bash
uv build --package project-a --out-dir dist/project-a
uv build --package project-b --out-dir dist/project-b
uv build --package component-a --out-dir dist/component-a
uv build --package component-b --out-dir dist/component-b
```

`uv build --package project-a --out-dir dist/project-a` 产出的 `project_a-0.1.0-py3-none-any.whl`
只含 `project_a/` 与 `project_a-*.dist-info/`，不包含任何 component 源码；project-b 同理只含 `project_b`。
component-a/b/c 各自独立构建，各自 wheel 只含自身包
（component-c 如需独立交付可单独 `uv build --package component-c --out-dir dist/component-c`）。

**project-a 的交付集合是 project-a、component-a、component-b 三个独立 wheel，不构建 / 不交付 component-c**；
project-b 的交付集合是 project-b、component-a、component-c。
project wheel 不自包含闭包；部署时同时安装该集合的 wheel。
不要把 project wheel 说成含构件的单件产物，也不要为此写自定义 build backend / 钩子。

以上 uv 命令由使用者自行决定运行，可能需要网络或已安装的构建后端；脚手架没有执行它们。
"""

COMPONENT_PYPROJECT = """[project]
name = "%(name)s"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []

[build-system]
requires = ["uv_build>=0.11.3,<0.12.0"]
build-backend = "uv_build"
"""

PROJECT_DEPENDENCIES = {
    "project-a": ("component-a", "component-b"),
    "project-b": ("component-a", "component-c"),
}
PROJECT_MAIN_COMPONENTS = {
    "project-a": ("component_a", "component_b"),
    "project-b": ("component_a", "component_c"),
}


class ValidationError(Exception):
    """The requested target is invalid; nothing was written."""


class WriteError(Exception):
    """Writing failed and cleanup was attempted."""


def _component_pyproject(name: str) -> str:
    return COMPONENT_PYPROJECT % {"name": name}


def _component_init(name: str) -> str:
    return f'''__all__ = ["describe"]


def describe() -> str:
    return "{name}"
'''


def _project_pyproject(name: str, dependencies: tuple[str, ...]) -> str:
    deps = ", ".join(f'"{dependency}"' for dependency in dependencies)
    sources = "\n".join(
        f"{dependency} = {{ workspace = true }}" for dependency in dependencies
    )
    return f'''[project]
name = "{name}"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [{deps}]

[tool.uv.sources]
{sources}

[build-system]
requires = ["uv_build>=0.11.3,<0.12.0"]
build-backend = "uv_build"
'''


def _project_main(name: str) -> str:
    first, second = PROJECT_MAIN_COMPONENTS[name]
    return f"""from {first} import describe as describe_a
from {second} import describe as describe_b


def main() -> None:
    print(f"{{describe_a()}} {{describe_b()}}")


if __name__ == "__main__":
    main()
"""


def build_plan() -> dict[Path, str]:
    plan = {
        Path(".gitignore"): GITIGNORE,
        Path("README.md"): README,
        Path("pyproject.toml"): ROOT_PYPROJECT,
    }
    for name in ("component-a", "component-b", "component-c"):
        package = name.replace("-", "_")
        plan[Path(f"components/{name}/pyproject.toml")] = _component_pyproject(name)
        plan[Path(f"components/{name}/src/{package}/__init__.py")] = _component_init(
            name
        )
    for name, dependencies in PROJECT_DEPENDENCIES.items():
        package = name.replace("-", "_")
        plan[Path(f"projects/{name}/pyproject.toml")] = _project_pyproject(
            name, dependencies
        )
        plan[Path(f"projects/{name}/src/{package}/__init__.py")] = (
            f'"""Delivery package for {name}."""\n'
        )
        plan[Path(f"projects/{name}/src/{package}/__main__.py")] = _project_main(name)
    return plan


def validate_target(raw: str) -> tuple[Path, bool]:
    if not raw or not raw.strip():
        raise ValidationError("--target must not be empty")
    target = Path(raw.strip()).expanduser().resolve(strict=False)
    if target == target.parent:
        raise ValidationError("--target must not be a filesystem root")
    if not target.parent.is_dir():
        raise ValidationError("--target parent directory must already exist")
    if target.exists():
        if not target.is_dir():
            raise ValidationError("--target exists and is not a directory")
        if next(target.iterdir(), None) is not None:
            raise ValidationError("--target must be empty when it already exists")
        return target, True
    return target, False


def verify_plan(target: Path, plan: dict[Path, str]) -> None:
    for relative in plan:
        resolved = (target / relative).resolve(strict=False)
        if not resolved.is_relative_to(target):
            raise ValidationError("generated path escapes the target directory")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scaffold.py",
        description="Create an offline CBSD uv workspace starter.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--target",
        required=True,
        help="missing path or existing empty directory for the starter",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the plan without writing anything",
    )
    return parser


def prepare(args: argparse.Namespace) -> tuple[Path, bool, dict[Path, str]]:
    target, existed = validate_target(args.target)
    plan = build_plan()
    verify_plan(target, plan)
    return target, existed, plan


def print_plan(target: Path, existed: bool, plan: dict[Path, str]) -> None:
    state = "exists and is empty" if existed else "will be created"
    print(f"Target: {target} ({state})")
    print(f"Would create {len(plan)} files:")
    for relative in sorted(plan):
        print(f"  {relative.as_posix()}")


def _write_file(destination: Path, content: str, created: list[Path]) -> None:
    with destination.open("x", encoding="utf-8", newline="\n") as handle:
        created.append(destination)
        handle.write(content)


def _ensure_parents(target: Path, relative: Path, created_dirs: list[Path]) -> None:
    current = target
    for part in relative.parts[:-1]:
        current /= part
        if not current.exists():
            current.mkdir()
            created_dirs.append(current)


def _cleanup(created_files: list[Path], created_dirs: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in reversed(created_files):
        try:
            path.unlink()
        except OSError as cleanup:
            errors.append(f"{path}: {cleanup}")
    for directory in reversed(created_dirs):
        try:
            directory.rmdir()
        except OSError as cleanup:
            errors.append(f"{directory}: {cleanup}")
    return errors


def generate(target: Path, existed: bool, plan: dict[Path, str]) -> None:
    created_files: list[Path] = []
    created_dirs: list[Path] = []
    try:
        if not existed:
            target.mkdir()
            created_dirs.append(target)
        for relative in sorted(plan):
            _ensure_parents(target, relative, created_dirs)
            _write_file(target / relative, plan[relative], created_files)
    except OSError as error:
        cleanup_errors = _cleanup(created_files, created_dirs)
        detail = (
            f"; cleanup errors: {'; '.join(cleanup_errors)}" if cleanup_errors else ""
        )
        raise WriteError(f"write failed: {error}{detail}") from error


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        target, existed, plan = prepare(args)
    except ValidationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.dry_run:
        print_plan(target, existed, plan)
        return 0
    try:
        generate(target, existed, plan)
    except WriteError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Created {len(plan)} files in {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
