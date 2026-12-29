---
name: uv-workspace-init
description: "Initialize a CBSD (component-based software development) Python monorepo with a pure uv workspace: create reusable component member packages with their own pyproject and src layout, delivery projects that compose only the components they need, explicit workspace sources, a shared root uv.lock, and pinned verification guidance. Use when the user asks to scaffold a component-based Python monorepo, CBSD project, or a pure uv workspace with reusable components and projects; 用户要求从零初始化基于构件的 Python monorepo、CBSD 构件化项目、生成 components / projects 两层骨架或纯 uv workspace 时使用。不用于普通单应用 / 单包项目初始化、已有项目迁移、安装工具链或联网构建。"
metadata:
  version: "1.0.0"
---

# 用 uv workspace 初始化 CBSD Python monorepo

用纯 uv workspace 搭建基于构件的 Python monorepo：component 是可复用构件（独立 workspace member、独立包、接口边界、自持依赖），project 是交付组合（只选需要的构件，入口 / 适配放在 project 的 `src`）。目标是让 AI 和人都能沿构件边界缩小上下文、独立构建与交付，而不是收集 uv 技巧。

## 何时使用

- 用户要从零初始化基于构件的 Python monorepo / CBSD 项目 / 构件化开发项目，用纯 uv workspace 管理。
- 用户要生成 `components/` 与 `projects/` 两层：component 是独立可复用构件，project 只组合自己需要的构件。
- 用户要求“初始化纯 uv workspace，有可复用 component 包和交付 project”。
- 不用于：普通 FastAPI / CLI 单应用或单包初始化（未表达 CBSD / 构件 / uv workspace）；已有项目迁移或增量改依赖；安装工具链；单纯问 uv 用法或要求联网构建。

## 硬规则

- 只写用户确认的 target 内，不越出目标目录；target 只能是尚不存在的路径或空目录。已有文件或非空目录一律拒绝，**不删除、不移动、不合并、不覆盖**。
- 脚手架离线、仅标准库；不联网、不装包，**不默认运行 `uv sync`、`uv build` 或安装依赖**，不生成 `uv.lock`，不自动 commit / push。
- 根 `pyproject.toml` 只声明 `[tool.uv.workspace] members = ["components/*", "projects/*"]`；不写 `[project]`、`[build-system]` 或根级 `[tool.uv.sources]`。
- 每个 component / project 都是独立 member 包：自己的 `pyproject.toml` + `src/`；目录名等于 `[project].name`，导入包名是连字符转下划线。
- 本地构件依赖必须在消费方显式写进 `[project].dependencies` 与 `[tool.uv.sources] ... = { workspace = true }`，只列本包实际使用的组件；不自定义 build backend / 打包钩子（成员只用 uv 原生 `uv_build`）。
- 构件只提供可复用功能与包根接口，**不写应用入口**；构件可依赖其它构件但不得成环；**构件不得依赖 projects**；project 只组合构件，不依赖其它 project；第三方依赖各包自持。
- 未向用户展示 `--dry-run` 计划并取得明确确认前，只准 dry-run。

## 流程

1. **确认目标与 starter**：若用户未给 target，先问清；向用户说明 starter 固定为 3 个构件（component-a / component-b / component-c）与 2 个项目（project-a 组合 a+b，project-b 组合 a+c），这是 CBSD 结构而非单应用模板。已给 target 也要复述确认。
2. **只读检查目标**：target 不存在或为空目录才继续；已有文件 / 非空目录立即停手，请用户换目标，绝不清理 / 覆盖；不要创建父目录。
3. **先 `--help` 再 `--dry-run`**：把脚本当黑盒，先运行 `--help`（不要整份读源码；只有跑不动或异常不可理解时按片段定位）；运行 `--dry-run` 取得 15 文件计划并展示给用户；**等待用户明确确认**后才去掉 `--dry-run`。合法 dry-run exit 0 且不创建 target / 文件。
4. **确认后写入**：用 `SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"` 和 `uv run --no-project "$SKILL_DIR/scripts/scaffold.py" ...` 调用（禁止 `python scripts/scaffold.py` 相对路径）；`uv` 不可用才回退系统解释器（Windows `py -3`，其它 `python3`）。脚本只生成文件，不运行 uv、git、网络或外部命令。
5. **收尾汇报**：报告实际写入的 15 个文件、target、使用的命令与退出结果，并明确“未联网、未安装依赖、未运行 `uv sync` / `uv build`、未 commit / push”。把生成的 README 与验证口径交给用户：这些命令由用户自行决定并运行，可能需要网络 / 下载。
6. **异常停手**：脚本拒绝、非零退出或清理失败时报错并按 `references/boundaries.md` 停手；不绕过校验、不手写替代文件、不删除既有内容，不重复尝试同一修法。

```bash
SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"
uv run --no-project "$SKILL_DIR/scripts/scaffold.py" --help
uv run --no-project "$SKILL_DIR/scripts/scaffold.py" \
  --target "<target>" \
  --dry-run
# 用户确认后去掉 --dry-run 再调用
```

## 何时读 references

- 解释 CBSD / 构件 / 项目 / workspace 机制、包名、source 规则或要扩展构件 / 项目：读 `references/workspace-concepts.md`。
- 说明环境闭包、正反 import、`uv tree`、普通 `uv sync` 陷阱、wheel 内容、交付集合或运行真实验证：读 `references/verification.md`。
- 命中拒绝、覆盖、联网、同步 / 构建、提交 / 推送或异常停手：读 `references/boundaries.md`。
- 人工核对时看 `TEST.md`（人工清单，不是自动化测试）。

## 保持 CBSD 边界

- component 独立 member / 包 / 公共接口 / 自持依赖，是 AI 修改的最小可读单元；不要把它当普通文件夹。
- project 是交付组合，只声明它实际使用的构件 + 自身额外依赖；不要往可复用构件里放入口 / 适配。
- `[tool.uv.sources]` 放在消费方（project 或 component）的 `pyproject.toml`，只列本包依赖；根只声明 workspace 成员，不放根级 sources。
- 构件间可依赖但必须显式且无环；构件不得依赖 projects；project 不依赖其它 project。
- 共享根 `uv.lock`；成员各自 `src/`、各自 wheel。入口 / CLI / HTTP / Lambda handler 等适配逻辑只在 project 的 `src`。
- 修改前先定位相关构件、读其包根接口与小范围代码；不要默认加载整个 monorepo。

## 验证与交付口径

文档 / README / TEST 必须写清：必须在**干净状态**下先 `uv sync --package project-a`，绝不能先普通 `uv sync` 再验隔离；然后 `uv tree --package project-a`，再 `uv run --package project-a --no-sync python -c ...` 做正反 import。普通 `uv sync` 会安装全部 5 个成员，之后 `import component_c` 也会成功，不能拿它当隔离证据。项目级环境验证：

```bash
uv sync --package project-a
uv tree --package project-a
uv run --package project-a --no-sync python -c "import project_a, component_a, component_b"
uv run --package project-a --no-sync python -c "import component_c"  # 预期失败：ModuleNotFoundError，exit 1
uv run --package project-a --no-sync python -m project_a
```

project-b 对称：`uv sync --package project-b` → `uv tree --package project-b`（只显示 component-a / component-c）→ 正导入 project_b / component_a / component_c 成功，`import component_b` 失败；入口输出 `component-a component-c`。共享 `.venv` 下 Python 不强制依赖隔离；详见 `references/verification.md` 与官方文档。

构建：`uv build --package project-a --out-dir dist/project-a` 只构建 project-a；`project_a-0.1.0-py3-none-any.whl` 只含 `project_a/` 与 `project_a-*.dist-info/`，**不含 component-a / component-b**；project-b 同理只含 project_b。component-a/b/c 各自 `uv build --package component-a --out-dir dist/component-a` 等独立构建。交付集合是 project-a / component-a / component-b 三个独立 wheel，**不构建 / 不交付 component-c**；不要把 project wheel 说成自包含闭包，也不写自定义 build backend / 钩子。`uv.lock` 由 uv 生成，不是脚手架产物；用户命令不默认由技能执行。
