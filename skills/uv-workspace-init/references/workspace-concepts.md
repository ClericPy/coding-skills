# CBSD 与纯 uv workspace：概念与边界

在解释 CBSD / 构件 / 项目 / workspace 机制、审阅结构或计划新增构件 / 项目时读本文件；日常生成流程不必预先整份阅读。

## CBSD 主线

- **component（构件）**：可复用、独立可安装 / 可构建 / 可测试的 workspace member 包。它既是代码边界，也是接口边界和依赖边界；AI 修改某个能力时，应先只读对应构件与它的公共接口，缩小上下文。
- **project（交付组合）**：选择实际使用的构件，声明自己的额外依赖，并提供应用入口与适配层。project 不是业务逻辑仓库；同一构件可被多个 project 复用。
- **workspace**：使用 uv 原生的 workspace 成员管理、共享根 `uv.lock`、`--package` 选择、editable 的 workspace sources 与按成员构建；不引入专用工具链或自定义构建钩子。

## 目录、成员与命名

```text
<target>/
├── AGENTS.md                      # AI 入口：先读 docs 与 README
├── README.md                      # 显眼链接 docs；完整口径
├── docs/uv-workspace-cbsd.md      # 项目内 CBSD 规范单一真源
├── pyproject.toml                 # 仅 [tool.uv.workspace]
├── components/component-x/
│   ├── pyproject.toml             # name = "component-x"
│   └── src/component_x/__init__.py
└── projects/project-y/
    ├── pyproject.toml             # name = "project-y"
    └── src/project_y/{__init__.py,__main__.py}
```

- 目录名必须与成员 `[project].name` 完全一致；`src` 下导入包名把连字符换成下划线。
- 每个成员自带 `pyproject.toml`；版本起步 `0.1.0`，`requires-python = ">=3.11"`。
- 生成后的项目不依赖本技能安装：规范全文在项目内 `docs/uv-workspace-cbsd.md`（单一真源），`AGENTS.md` 要求修改前先读 docs 与 README，README 显眼链接 docs；新 AI / 协作者直接从仓库接手。
- 根 `pyproject.toml` 是虚拟根，仅声明：

```toml
[tool.uv.workspace]
members = ["components/*", "projects/*"]
```

不写 `[project]`、`[build-system]`、根级 `[tool.uv.sources]`。成员统一使用 uv 原生后端：`requires = ["uv_build>=0.11.3,<0.12.0"]`、`build-backend = "uv_build"`；不写自定义 build backend / 打包钩子。

## 依赖与 source 规则

- 本地构件依赖必须在消费方的 `[project].dependencies` 里列出，并在同一文件的 `[tool.uv.sources]` 中显式声明 `component-a = { workspace = true }`；只列本包实际使用的组件。
- 根级 `tool.uv.sources` 作用于所有成员（成员覆盖除外）；本骨架禁止根级罗列所有组件，保持每个 project / component 的依赖自解释。
- 构件之间可依赖（同样写依赖与 sources），但**不能成环**；**构件不能依赖 projects**；project 只依赖构件，不能依赖另一个 project。
- 每个包只声明自己的第三方依赖。starter 的构件与项目均无第三方依赖；新增时放到真正使用它的消费方，不集中到根。
- 项目只组合它需要的构件：project-a → component-a + component-b；project-b → component-a + component-c。
- 共享根 `uv.lock` 由 uv 在 sync / lock 时生成，不提交脚手架预造的锁。

## 入口与公共接口

- 构件通过包根 `__init__.py` 暴露公共接口（如 `describe`）与 `__all__`；消费方从包根 import，不依赖内部模块。
- 应用入口、CLI、HTTP / Lambda handler、参数适配、协议转换都放 project 的 `src`（starter 在 `__main__.py` 的 `main`）；构件不写入口。
- 可后续在 project 层添加 `[project.scripts]`，目标仍应指向 project 自己的入口；本 starter 不生成它。

## 扩展与共享环境边界

- 新增构件：创建 `components/<name>/pyproject.toml` + `src/<package>/__init__.py`，写明自己的依赖与 sources；需要它的 project 在自己的 `dependencies` / `sources` 显式加入。不要改根配置去罗列全部构件 source。
- 新增项目：创建 `projects/<name>/pyproject.toml` + `src/<package>/`，只声明实际使用的构件与自己的依赖；入口留在该项目 `src`。
- uv workspace 共享一个 `.venv` 与根锁；`uv sync --package <p>` 可选择安装哪些成员，但 Python 不提供语言级依赖隔离：不能从运行时强制某包不 import 另一个已安装成员的依赖。正确验证见 `verification.md`；官方文档：<https://docs.astral.sh/uv/concepts/projects/workspaces/>。
- 本技能只初始化和说明规则；`uv sync` / `uv build` / 发布 / 部署由用户自行决定，不默认执行；完整可独立阅读的规范见生成项目内 `docs/uv-workspace-cbsd.md`（单一真源）。
