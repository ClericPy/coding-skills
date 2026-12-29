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

> 项目内规范单一真源：[`docs/uv-workspace-cbsd.md`](docs/uv-workspace-cbsd.md)。
> AI / 协作者入口：[`AGENTS.md`](AGENTS.md)，开始修改前先读规范文档与本文件。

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

预期：tree 根为 project-b，依赖为 component-a、component-c（无 component-b / project-a）；\
`import component_b` 失败；入口输出 `component-a component-c`。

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

AGENTS = """# AGENTS.md

本仓库是 CBSD（基于构件的软件开发）的纯 uv workspace Python monorepo。

## 开始前必读

修改任何文件前，先阅读 `docs/uv-workspace-cbsd.md`（仓库规范单一真源）与 `README.md`（结构、验证与交付口径）。
随后按需阅读受影响 component 的公共接口与代码；仓库内规范自包含，不依赖安装任何技能。

## 工作边界

- 只在受影响 component / project 范围内修改；跨构件变更先核对公共接口与全部消费方。
- 根 `pyproject.toml` 只声明 workspace members；不添加根级 `[tool.uv.sources]`，也不把全部组件 source 堆到根。
- 本地依赖在消费方 `[tool.uv.sources]` 显式声明 `{ workspace = true }`，只列本包实际使用的组件。
- 构件间依赖必须无环且不得依赖 projects；第三方依赖由各包自持；入口 / 适配只在 project 的 `src`。
- 改动后按 `docs/uv-workspace-cbsd.md` 的验证节验证受影响 project；普通 `uv sync` 不能作为隔离证据。

## 完成前

说明改了哪些构件 / 项目、运行了哪些验证及实际结果；未运行或失败的检查不得写成通过。细节以
`docs/uv-workspace-cbsd.md` 为准。
"""

CBSD_DOCS = """# uv workspace 中的 CBSD 规范

本文件是仓库内工程规范的单一真源，人与 AI 协作者都可直接阅读，不需要安装外部技能。
本仓库用纯 uv workspace 管理 CBSD（基于构件的软件开发）：component 是可复用构件，project 是交付组合。

## 1. CBSD 构件与交付边界

- **component（构件）**：可复用、独立可安装 / 可构建 / 可测试的 workspace member 包；
  它既是代码边界，也是公共接口边界和依赖边界。构件不提供应用入口。
- **project（交付组合）**：只选择并依赖实际使用的构件，提供应用入口与适配层；project 不是业务逻辑仓库。
- **workspace**：使用 uv 原生能力管理成员、共享根 `uv.lock`、`--package` 选择、editable workspace sources
  与按成员构建；不引入专用构件工具链或自定义构建钩子。同一构件可被多个 project 复用。

## 2. 目录、命名与 src 布局

```text
<repo>/
├── AGENTS.md                       # AI / 协作者入口：先读本规范与 README
├── README.md                       # 结构、验证与交付速查
├── docs/uv-workspace-cbsd.md       # 本规范（单一真源）
├── pyproject.toml                  # 仅 [tool.uv.workspace]
├── components/component-a/
│   ├── pyproject.toml              # name = "component-a"
│   └── src/component_a/__init__.py
├── components/component-b/         # 同上，导入包名 component_b
├── components/component-c/         # 同上，导入包名 component_c
├── projects/project-a/
│   ├── pyproject.toml              # name = "project-a"
│   └── src/project_a/{__init__.py,__main__.py}
└── projects/project-b/             # 同上，导入包名 project_b
```

- 成员目录名必须与 `[project].name` 完全一致；`src` 下导入包名把连字符换成下划线。
- component 放 `components/<name>/`，项目交付组合放 `projects/<name>/`；每个成员自带 `pyproject.toml`。
- 起步版本 `0.1.0`、`requires-python = ">=3.13"`；入口与 `__main__.py` 只在 project 的 `src` 中。

## 3. 根规则、依赖与构建

- 根 `pyproject.toml` 是虚拟根，只声明
  `[tool.uv.workspace]` 的 `members = ["components/*", "projects/*"]`；不写 `[project]`、`[build-system]`
  或根级 `[tool.uv.sources]`。
- 本地构件依赖必须同时出现在消费方自己的 `[project].dependencies` 与 `[tool.uv.sources]` 中，
  并显式写 `component-x = { workspace = true }`；只列本包实际使用的组件，不把全部组件 source 堆到根。
- 组件之间可以声明本地依赖，但依赖关系必须无环（DAG），且组件不得依赖 projects；
  组件的第三方依赖由各包自持并写在自己的 `pyproject.toml`，不要集中塞进根或其它包。starter 无第三方依赖。
- 各成员统一使用 uv 原生构建后端：`requires = ["uv_build>=0.11.3,<0.12.0"]`、
  `build-backend = "uv_build"`；不写自定义 build backend 或打包钩子。
- workspace 共享一个 `.venv` 与根 `uv.lock`；`uv.lock` 由用户运行 uv 时生成并共享，脚手架不生成锁。
- Python 不提供语言级依赖隔离：共享 `.venv` 不会自动阻止跨成员 import，正确验证方法见第 6 节。

## 4. 固定 starter 拓扑

- `project-a` 依赖 `component-a`、`component-b`，只列出这两个 workspace source；入口输出这两个组件。
- `project-b` 依赖 `component-a`、`component-c`，只列出这两个 workspace source；入口输出这两个组件。
- `component-a`、`component-b`、`component-c` 起步互不依赖，也都不依赖任何 project；
  `component-c` 属于 project-b，不属于 project-a，也不在 project-a 的交付集合中。

## 5. 新增构件或项目

新增 component：在 `components/<name>/` 创建 `pyproject.toml` 与
`src/<package>/__init__.py`，`name` 与目录一致、导入名用下划线；明确公共接口，第三方依赖写进本包。
若它依赖其它组件，先确认依赖图仍无环且不依赖 projects，再同时把依赖写进本包
`[project].dependencies` 与 `[tool.uv.sources]`（只列实际使用项）；不要在构件内放入口。

新增 project：在 `projects/<name>/` 创建 `pyproject.toml`、`src/<package>/__init__.py` 与
`src/<package>/__main__.py`；只声明实际使用的构件及 source，把应用入口和适配逻辑放在本项目 `src`。
新增或调整依赖后，逐一验证自身及所有受影响 project 的环境闭包与入口；不要改根配置来罗列全部组件。

## 6. 正确验证：从干净状态按包 sync

先按 project 同步，再查 tree，最后用 `--no-sync` 做正反 import 与入口验证。project-a 示例：

```bash
uv sync --package project-a
uv tree --package project-a
uv run --package project-a --no-sync python -c "import project_a, component_a, component_b"
uv run --package project-a --no-sync python -c "import component_c"
uv run --package project-a --no-sync python -m project_a
```

预期：tree 只显示 project-a 下的 component-a、component-b（无 component-c / project-b）；
正 import exit 0；`import component_c` 失败（`ModuleNotFoundError`，exit 1）；入口输出 `component-a component-b`。

project-b 对称执行：

```bash
uv sync --package project-b
uv tree --package project-b
uv run --package project-b --no-sync python -c "import project_b, component_a, component_c"
uv run --package project-b --no-sync python -c "import component_b"
uv run --package project-b --no-sync python -m project_b
```

预期：tree 根为 project-b，依赖为 component-a、component-c（无 component-b / project-a）；正 import exit 0；
`import component_b` 失败；入口输出 `component-a component-c`。

**陷阱**：必须先执行 `uv sync --package project-a`，不能先普通 `uv sync`。普通 `uv sync`（不带 `--package`）
会安装全部 5 个成员，之后 `import component_c` 也会成功，不能把它当作 project-a 的隔离证据；
`--no-sync` 运行不会重新同步，因此验证前要先在干净状态收敛到目标 project 的依赖。

## 7. 按成员构建 wheel 与交付集合

```bash
uv build --package project-a --out-dir dist/project-a
uv build --package project-b --out-dir dist/project-b
uv build --package component-a --out-dir dist/component-a
uv build --package component-b --out-dir dist/component-b
```

- 每个成员构建自己的独立 wheel；project-a 的 wheel 只含 `project_a/` 与 `project_a-*.dist-info/`，
  **不含 component-a / component-b**；project-b 同理只含 `project_b`；各 component wheel 只含自身包。
- project-a 的交付集合是 project-a、component-a、component-b 三个独立 wheel，
  **不构建 / 不交付 component-c**；project-b 的交付集合是 project-b、component-a、component-c。
  component-c 如需独立交付可单独 `uv build --package component-c --out-dir dist/component-c`。
- 交付集合不是单个 project wheel 的自包含闭包：部署时需同时安装该集合的全部独立 wheel，
  不要声称 project wheel 内含构件，也不要为此写自定义 build backend 或钩子。

## 8. AI / 协作者工作规范

- 开始修改前先读本文件、`README.md` 与 `AGENTS.md`；再读受影响 component 的公共接口及相关代码，按需扩读。
- 按构件缩小改动范围，不顺手改动无关成员；跨构件变更先确认接口与所有消费方。
- 不越权修改根 `pyproject.toml`，不添加根级 `[tool.uv.sources]`，不把 source 全量化。
- 保持依赖无环、组件不依赖 projects、第三方依赖各包自持、入口 / 适配只在 project `src`。
- 改动后按第 6 节验证受影响 project（含依赖它的 project），并在接口或结构变化时同步更新本文件与 README。
- 以本文件与 `README.md` 为仓库规范依据，不依赖安装任何技能；验证命令由使用者自行运行且可能需要网络，
  脚手架与规范本身不联网、不运行 `uv sync` / `uv build`、不 commit / push。
- 命令无法运行或失败时如实记录缺口与原因，不把未运行、跳过或失败写成通过。
"""

COMPONENT_PYPROJECT = """[project]
name = "%(name)s"
version = "0.1.0"
requires-python = ">=3.13"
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
requires-python = ">=3.13"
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
        Path("AGENTS.md"): AGENTS,
        Path("README.md"): README,
        Path("docs/uv-workspace-cbsd.md"): CBSD_DOCS,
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
