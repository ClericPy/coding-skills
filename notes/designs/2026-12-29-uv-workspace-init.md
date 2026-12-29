状态：已定稿（Leader 2026-12-29 评审通过；含 §17 三项决定；实现前同步基线至 b77d751）

# 新增 `uv-workspace-init`：CBSD 的纯 uv workspace 初始化技能

- 日期：2026-12-29
- 档位：B 档（新增技能、离线脚手架、回归 / 真实 uv 集成测试与仓库文档 / evals 集成）
- 基线：`C:\ld\github\coding-skills-wt-4`，分支 `feat/task-4-uv-workspace-init`，HEAD `b77d751`（已按 §17 用 `git merge --ff-only master` 快进，保留 Task #7 / Task #2 内容）；用户已拍板 **方案 A：纯 uv workspace 原生、每个成员独立 wheel**，不引入专用构件工具链、自定义构建钩子或旧方向内容。
- 本轮状态：实现完成（脚本 / 技能文档 / 测试 / 仓库集成已落盘），真实门禁结果见 §18；待 Leader 审核与 QA 终验；不 commit/push。
- 关注点：主目标是 **CBSD（基于构件的软件开发）**，纯 uv workspace 只是实现手段；不是 uv 技巧教学。命名保留 `uv-workspace-init` 以表明纯 uv 实现，触发与价值表述以 CBSD / 基于构件的 Python monorepo / 构件化开发为主。

## 1 为什么

用户要从零初始化“基于构件的软件开发（CBSD）”的 Python monorepo：**component 是可复用构件**（独立 workspace member / 包 / 接口边界 / 自持依赖，便于 AI 按构件缩小上下文），**project 是交付组合**（只选需要的构件，应用入口与适配逻辑放在 project 的 `src`）。用纯 uv workspace 管理 monorepo，不引入专用工具链、构建钩子或与 CBSD 无关的脚手架。

当前仓库有 8 个技能（角色、提交、审查、分级校验、工具链安装、提示词、验收、外部专家），没有 CBSD / uv workspace 初始化能力。用户需要的是可复现、可验证、边界清晰的项目起点，而不是每次由模型凭记忆逐份写 `pyproject.toml`、猜 workspace source 配置或在根级罗列全部依赖。

本方案让 uv 负责其原生能力（成员管理、共享锁、source、可编辑安装、按成员构建 wheel），技能只负责把 CBSD 规则、正确的验证口径与安全边界固化下来。**核心交付物是一套按构件的工程结构，不是 uv 技巧集。**

## 2 现状（REALITY）

阅读约定：`finding` = 本轮要实现 / 同步；`pass` = 已核实成立、沿用或只读。

- REALITY: 工作树 pass `C:\ld\github\coding-skills-wt-4` 分支 `feat/task-4-uv-workspace-init`、HEAD `b77d751`，已快进且未产生独有 commit；`git stash list` 有 `stash@{0}: task-4-wip`（保留不 drop）；旧方向草案未提交文件已清理。主工作区 / 其它 worktree 未触碰。
- REALITY: 基线同步 pass `b77d751` 新增 Task #7 / Task #2 等提交：`README.md:43` ppppp 11 模板、`CONTRIBUTING.md:83` pppp 模板 269 行、`evals/cases.md` ppppp 版本 1.1.0（共 9 处替换，条数与行结构未增删）、`notes/designs/README.md:26-27` 新增 Task #7 / Task #2 索引行；这些新内容在本实现中保留，不覆盖。
- REALITY: 技能清单 pass `git ls-tree --name-only HEAD skills/` 共 8 项：`aaaaa`、`ccccc`、`change-linter`、`code-review-expert`、`install-toolchain`、`ppppp`、`role-factory`、`yyyyy`；没有 `uv-workspace-init`，仓内也没有其它 CBSD / uv workspace 初始化技能；`openspec/` 不存在，按约定落 `notes/designs/`。
- REALITY: 索引 finding `README.md:37-48` 只列上述 8 个技能；`README.md:49-52` 给出调用方式图例；`README.md:56` 写“除本仓库 8 个技能外”，`README.md:90` 写“其余 7 个技能”，`README.md:48` 是 `install-toolchain` 行。新技能落地后应变为 9 个技能、其余 8 个，并把 `[**uv-workspace-init**](./skills/uv-workspace-init/SKILL.md)` 加在 `role-factory` 与 `install-toolchain` 之间（调用方式“可自动触发”）。
- REALITY: 根 README 测试与评测 finding `README.md:16` 的 tests 说明只列 `test_verify.py` / `test_install.py`；`README.md:17` 写“32 条静态用例”，`README.md:94` 写“固定 32 条用例（8 技能 × 正向 / 负向 / 边界 / 失败或停止）”，`README.md:100-104` 的贡献命令没有新技能测试。应同步为 9 技能 / 36 条及 `test_uv_workspace_init.py` 入口，保留 evals 入口与其余内容。
- REALITY: 贡献规范 pass `CONTRIBUTING.md:19-23` 的目录树当前为 `test_verify.py`、`test_install.py`、`evals/`；`:100-106` 的命令块列 `validate.py`、`test_verify.py`、`test_install.py`；`:111` 指向 `evals/README.md`。本轮需在 tests 树/命令加 `tests/test_uv_workspace_init.py` 并保留 evals 行；`:34` 要求可执行测试放仓库根 `tests/`，`:63` 说明可自动触发时不写 `disable-model-invocation`，`:81-88` 规定 references 按需加载、脚本黑盒与 `$SKILL_DIR` + `uv run --no-project` 调用，`:95-98` 是技能 checklist，`:113` 是正文 warning 阈值（500 行 / 约 24,000 bytes）。
- REALITY: 自检 finding `scripts/validate.py:35-37, :93` 定义 `install-toolchain/references/skills.md` 的第 8 步与 README 总数模式；`:655-676` 校验 README“除本仓库 N 个技能外”，`:679-691` 取 references 第 8 步小节，`:694-749` 校验名单集合与 `含 N 个技能`，`:752-766` 汇总 `check_skill_inventory`（`:958` 调用）；它当前不核对 evals 数量或“其余 N 个技能”。
- REALITY: install-toolchain finding `skills/install-toolchain/SKILL.md:6-8` 当前 `metadata.version` 为 `1.8.0`；`:27` 把第 8 步指向 `references/skills.md`。`skills/install-toolchain/references/skills.md:17-19` 写“含 8 个技能”并列出 8 个名字（缺新技能）。需要只把 references 第 8 步改为 9 个技能并加入 `uv-workspace-init`，主文件只升版本到 `1.8.1`，不改已拆出的主文结构。
- REALITY: 既有回归 finding `tests/test_verify.py:2109-2120` 的 README 计数错配用例、`:2155-2180` 的 install-toolchain 第 8 步声明数字错配 / 缺失句用例，硬编码“8 / 7”清单口径；具体行 `:2114`（`除本仓库 8 个技能外`）、`:2116`（把 8 换成 7）、`:2120`（断言磁盘技能数 8）、`:2160`（`含 8 个技能：`）、`:2162`（把 8 换成 7）、`:2166`（断言含 7 个技能）、`:2174`（正则 `含 8 个技能`）。实现时同步为 9 与错误注入 8，保持测试语义与强度。
- REALITY: 设计索引 pass `notes/designs/README.md:3` 规定四种状态；`:25` 是 B6 行，`:26-27` 是 Task #7 / Task #2 行，`:29` 明确“索引与表内具体 Spec 均随仓库走，指针直接指向本仓库文件”。因此本 Spec 路径 `notes/designs/2026-12-29-uv-workspace-init.md` 将随实现提交，并在最新索引行（`:27`）之后加一行；实现阶段追加，不改旧行。
- REALITY: evals pass `evals/README.md:3, :7` 写固定 32 条 / 8 技能 × 4 类；`:30-36` 是副作用边界清单（尚无新技能条目）；`evals/cases.md:1` 标题写 32 条，`:5-16` 是调用方式与 8 技能表，`:18` 说明每条固定 ID 与通用字段，之后按技能分节（如 `:128-144` role-factory、`:146-162` install-toolchain）。实现时补 `EV-uv-workspace-init-P/N/B/F`，数量与 9 技能同步，**不执行用例、不声称运行过**。
- REALITY: 变更记录 pass `CHANGELOG.md:6-8` 当前在“未发布”区；条目格式由 `CONTRIBUTING.md:98` 约定（先写 `- **HH:MM**`，再接带反引号的前缀如 `feat:` 与摘要）。实现后在本区顶部新增真实记录，时间取实际值，前缀与提交一致。
- REALITY: 本机环境 pass `uv --version` → `uv 0.11.3`（x86_64 Windows）；`uv python list --only-installed` 含 `cpython-3.13.12-windows-x86_64-none`（uv 管理）与系统 `3.14.3`。可只读核对，无旧方向依赖。
- REALITY: 派单实测（2026-12-29，uv 0.11.3 / CPython 3.13.12，临时 workspace 已清理）；实现阶段用真实 uv 集成测试复验，结果见 §18。
  - 虚拟 workspace 根可行：根 `pyproject.toml` 仅 `[tool.uv.workspace] members = ["components/*", "projects/*"]`，无 `[project]` / `[build-system]`；各成员 `pyproject.toml` 用 `[build-system] requires = ["uv_build>=0.11.3,<0.12.0"] build-backend = "uv_build"`，src 布局可 editable 安装，无第三方依赖。
  - `uv sync --package project-a`：shared `.venv` 只保留 project-a + component-a + component-b（会移除 component-c / project-b）；`import project_a, component_a, component_b` 成功，`import component_c` → `ModuleNotFoundError`，exit 1；`uv tree --package project-a` 只列 component-a、component-b。`uv tree --package project-b` 为 project-b → component-a、component-c。
  - 普通 `uv sync`（不带 `--package`）会安装全部 5 个成员；之后再跑 `uv run --package project-a --no-sync python -c "import component_c"` 会成功（exit 0）。因此“先普通 `uv sync` 再验 `import component_c` 失败”不成立；正确验证必须先 `uv sync --package project-a`，再 `uv tree --package project-a`，再 `uv run --package project-a --no-sync python -c ...`。
  - `uv build --package project-a --out-dir dist/project-a` 生成的 `project_a-0.1.0-py3-none-any.whl` 只含 `project_a/` 与 `project_a-*.dist-info/`，**不含 component-a / component-b**；project-b 同理只含 `project_b`；component-a/b 各自独立 `uv build --package component-a --out-dir dist/component-a` 可构建自己的 wheel。交付集合是 project-a / component-a / component-b 三个独立 wheel，**不构建 / 不交付 component-c**。
- REALITY: 官方 uv 文档（<https://docs.astral.sh/uv/concepts/projects/workspaces/>，2026-12-29 访问）：workspace 是共享一个 lockfile 的成员包集合；`uv run` / `uv sync` 默认作用于 workspace root，`--package` 才能选成员；`tool.uv.sources` 的 `{ workspace = true }` 表示由 workspace 提供依赖；根级 `tool.uv.sources` 会作用于全部成员（除非成员覆盖）；workspace 不适合需要独立虚拟环境或冲突依赖要求的成员；由于 Python 不提供依赖隔离，uv 不能保证某个包不 import 其它 workspace 成员声明的依赖。官方示例中的 `uv_build` 版本区间随 uv 版本变化；本骨架按本机 0.11.3 实测固定为 `>=0.11.3,<0.12.0`。

## 3 应然与架构分析

### 3.1 目标结构

- **根**是纯 uv 虚拟 workspace：根 `pyproject.toml` **只**声明 `[tool.uv.workspace] members = ["components/*", "projects/*"]`，不写 `[project]`、`[build-system]` 或根级 `[tool.uv.sources]`。根 `.gitignore` 忽略虚拟环境 / 缓存 / 构建产物，不忽略共享的 `uv.lock`。根 `README.md` 写明结构、规则、正确验证与交付口径。
- **component（构件）**：独立 workspace member 包，位于 `components/<component-name>/`，自带 `pyproject.toml` + `src/<package>/`；`[project].name` 与目录名完全一致；每个构件只声明自己的第三方依赖（起步无第三方依赖）；构件间可显式依赖其它构件但不得成环；**构件不得依赖 projects**；构件只提供可复用功能与稳定包接口，不放应用入口 / CLI / HTTP / Lambda handler 等适配逻辑。
- **project（交付组合）**：独立 workspace member 包，位于 `projects/<project-name>/`，自带 `pyproject.toml` + `src/<package>/`；只组合实际使用的构件，声明自身额外依赖；应用入口 / 适配层只放 project 的 `src`（起步 `src/<package>/__main__.py` 的 `main`）。
- 本地构件依赖必须在**消费方**显式声明：`dependencies = ["component-a", "component-b"]` + `[tool.uv.sources] component-a = { workspace = true }`（本项目级）；组件间依赖同法声明；**根级不罗列所有组件 source**，避免全仓隐式耦合。共享锁是根 `uv.lock`，由 uv 生成（脚手架不生成锁）。
- 示例 starter 固定 3 构件 2 项目：component-a / component-b / component-c；project-a = project-a + component-a + component-b；project-b = project-b + component-a + component-c；component-c 不属于 project-a 的交付。每个成员的 `pyproject.toml` 版本为 `0.1.0`、`requires-python = ">=3.11"`，用 uv 原生 `uv_build` 后端，不写自定义 build backend / 打包钩子。
- 所有 `src/<package>` 的连字符转下划线：`component-a` → `component_a`，`project-a` → `project_a`。项目通过 `from component_a import describe` 这类包根接口使用构件，不直接依赖内部模块。

### 3.2 架构分析（CBSD 与 uv workspace 的关系）

- **构件是上下文与复用边界**：component 是独立可安装、可构建、可测试、可交付的包；接口清晰、依赖自持，AI 可按任务只读相关构件及接口，而不是加载整个 monorepo。构件不得依赖项目，依赖方向单向；构件间无环，避免模型在循环依赖中失去修改边界。
- **project 是组合与交付边界**：project 只依赖它需要的构件，并承载外部入口/适配；同一个构件可被多个 project 复用。依赖图由 uv 解析并在根 `uv.lock` 统一锁定，降低多包版本漂移。
- **uv workspace 是原生机制**：成员声明、共享锁、`--package` 环境选择、workspace source、editable 依赖与按成员构建都由 uv 提供，本技能不写自定义钩子也不替代 uv。根只保留 workspace members，source 留在消费方，避免根 source 对所有成员生效（官方文档）。
- **环境不是沙箱**：成员共享根 `.venv` 时，`uv sync --package <p>` 能选择安装哪些成员，但 Python 不能阻止某包 import 另一个已安装成员的依赖；官方文档明确“uv 不能保证包不 import 其它成员声明的依赖”。文档与测试因此用**从干净状态包级 sync + 正反 import + tree**作为验证口径，不用普通 `uv sync` 当隔离证据。
- **每个成员独立 wheel，交付是一组独立产物**：project 的 wheel 只包含 project 自身源码与 dist-info；构件 wheel 各自构建。project-a 交付集合是 project-a + component-a + component-b 三个独立 wheel，不构建/不交付 component-c；project-b 是 project-b + component-a + component-c。不能把 project wheel 说成“自包含闭包”，也不为此自定义打包钩子。

### 3.3 不变量

1. 根只声明 workspace 成员，不在根级写 `tool.uv.sources` 或全量组件清单。
2. 每个成员目录名 == `[project].name`；import 包名 == 名称的连字符转下划线；package 位于 `src/`。
3. 项目的 `dependencies` / `[tool.uv.sources]` 只含它实际使用的构件；每个声明的组件都有对应 `{ workspace = true }`，不声明无关组件。
4. 构件无第三方依赖起步；项目只依赖组件，不依赖其它 project；构件不依赖 project；全部依赖无环。
5. 入口 / CLI / handler / 适配代码只在 project 的 `src`；构件不放入口。
6. 脚手架不生成 `uv.lock`、不联网、不运行 uv 命令、不 commit/push；真实 uv 命令只由用户或测试在临时目录运行。

## 4 备选方案与取舍

| 方案 | 做法 | 优点 | 代价 / 风险 | 结论 |
| --- | --- | --- | --- | --- |
| **A. 纯 uv workspace 原生，分成员 wheel** | 每个 component / project 都是独立 member 包（自己的 pyproject + src）；workspace 管理共享锁与可编辑依赖；project 只声明实际组件；每个成员独立构建 wheel，交付集合按 project 选构件 | 全部使用 uv 原生能力；无自定义构建后端 / 钩子；构件边界与独立 wheel 一一对应；测试可完全离线验证脚手架，uv 集成行为可复现；符合 CBSD 单构件复用 | 一次交付由多个 wheel 组成，需要部署时安装/版本协调；project wheel 不自包含闭包；共享 `.venv` 不能从语言层强制隔离（需正确的包级 sync / 验证与小范围上下文纪律）；对 uv 版本语义有依赖 | **用户已拍板采用 A（2026-12-29）** |
| B. 单件自包含 wheel（项目 wheel 内打包闭包） | 把 project 所需 component 的源码或 wheel 打进 project 产物，构造“一个 wheel 自包含”的交付物；通常需要自定义 build backend / 打包钩子或 vendoring | 部署只需一个 wheel；运行时无需单独安装组件 | 需要自定义打包 / 构建钩子，与本轮“不引入专用工具链 / build hooks”冲突；合并多个包会混淆包所有权、接口与独立版本；组件 wheel 难独立交付；uv 原生 `uv build --package` 不做这件事 | 不采用（被用户明确否决） |
| C. 单 project / 单包 monorepo（内部 subpackage，不设 member） | 一个根包内用 `src/<pkg>/components/...` 拆目录，所有逻辑共用一份依赖和一个 wheel | 结构最少、一个 wheel、无需 workspace sources | 构件不是独立包 / member，不能独立安装、构建、版本化或按实际依赖组合；AI 与团队无法按构件边界复用；退化回单包而非 CBSD；违反 R2 | 不采用 |
| D. 不建 workspace，多个路径依赖独立项目 | 每个包独立 `pyproject.toml`，用 `{ path = ... }` 互相引用；无根 workspace | 每包可有独立虚拟环境与依赖生命周期；不受 workspace 锁约束 | 无共享 `uv.lock`、无 `--package` workspace 行为、无 workspace 成员统一管理；不符合需求与 R2 | 不采用 |

推荐 A 不是偏好，而是用户已做的方案决定与验收基线：CBSD 做主线、uv workspace 做机制、每个成员独立 wheel、交付集合按构件组合。B 的代价（自定义构建 / 钩子、自包含假象）正是本轮禁止项；C 破坏构件独立性；D 丢失共享锁与 workspace 管理。

## 5 范围

### 5.1 做

- 新增 `skills/uv-workspace-init/`：`SKILL.md`、三个按需 `references/*.md`（workspace-concepts / verification / boundaries）、`scripts/scaffold.py`、`TEST.md`。
- 新增 `tests/test_uv_workspace_init.py`（stdlib unittest；真实 uv 集成在临时目录执行并清理）。
- 本 Spec `notes/designs/2026-12-29-uv-workspace-init.md` 入库；实现后在 `notes/designs/README.md` 最新索引行（`:27`）后加索引行并保留 Task #7 / Task #2 行。
- 按 §8 同步 README / CONTRIBUTING / install-toolchain references / tests/test_verify / evals / CHANGELOG，满足 9 技能、36 条 evals 与正确命令。

### 5.2 不做

- 不引入或保留任何旧方向技能名、配置、依赖、命令、致谢、参考仓库引用或生成文件字样；本 Spec 亦不展开旧名称。
- 不给 starter 增加自定义命名、多个 layout、模板变体、force / overwrite / sync / build 选项；不写自定义 `build-system`（除 uv 原生 `uv_build`）、hooks 或打包插件。
- 不在脚手架中联网、调用 uv、装包、生成 `uv.lock`、运行 `uv sync` / `uv build`、执行 git commit / push 或修改 target 之外。
- 不改现有其它技能正文 / 模板 / `scripts/validate.py` 规则 / CI / 阈值；不新增依赖、根锁文件或 CI；不做真实模型 eval 运行。

## 6 技能设计

### 6.1 名称、frontmatter 与触发

新增平铺 `skills/uv-workspace-init/SKILL.md`，name 与目录一致，version `1.0.0`，不写 `license`、不写 `disable-model-invocation`（可自动触发）。建议 frontmatter（description 单行双引号、≤1024 字符）：

```yaml
---
name: uv-workspace-init
description: "Initialize a CBSD (component-based software development) Python monorepo with a pure uv workspace: create reusable component member packages with their own pyproject and src layout, delivery projects that compose only the components they need, explicit workspace sources, a shared root uv.lock, and pinned verification guidance. Use when the user asks to scaffold a component-based Python monorepo, CBSD project, or a pure uv workspace with reusable components and projects; 用户要求从零初始化基于构件的 Python monorepo、CBSD 构件化项目、生成 components / projects 两层骨架或纯 uv workspace 时使用。不用于普通单应用 / 单包项目初始化、已有项目迁移、安装工具链或联网构建。"
metadata:
  version: "1.0.0"
---
```

触发场景必须以 CBSD / 基于构件的 Python monorepo / 构件化开发为主，uv workspace 为实现：

- “初始化一个基于构件的 Python monorepo / CBSD 项目 / 构件化开发项目，用纯 uv workspace”；
- “创建 components 作为独立可复用构件、projects 只组合需要的构件”；
- “初始化纯 uv workspace，有可复用的 component 包和交付 project”。

不触发：普通 FastAPI / CLI 单应用或单包初始化（未表达 CBSD / 构件 / uv workspace）；已有项目迁移 / 增量改依赖；安装工具链；单纯问 uv 用法或要求联网构建。README 技能表行的调用方式只写“可自动触发”，与 frontmatter 一致。

### 6.2 SKILL.md 标题与流程

SKILL 正文目标 ≤180 行、≤12,000 bytes（远低于仓 500 行 / 24,000 bytes warning 线）。标题固定如下，后续 evals 锚点必须引用这些实际标题：

- `# 用 uv workspace 初始化 CBSD Python monorepo`
- `## 何时使用`
- `## 硬规则`
- `## 流程`
- `## 何时读 references`
- `## 保持 CBSD 边界`
- `## 验证与交付口径`

**硬规则**：只写用户确认的 target 内，不越出目标目录；target 只能是尚不存在的路径或空目录，已有文件或非空目录一律拒绝，不删 / 不移 / 不合并 / 不覆盖；不联网、不装包、**不默认运行 `uv sync`、`uv build` 或安装依赖**；不 commit / push；不写根级 `[tool.uv.sources]`，不引入自定义构建钩子 / 旧方向工具。

**流程**（正文顺序）：

1. **确认目标与 starter**：若用户未给 target，先问清；向用户说明 starter 固定为 3 个构件（component-a/b/c）+ 2 个项目（project-a 组合 a+b，project-b 组合 a+c），是 CBSD 结构而非单应用模板。已给 target 也要复述确认。
2. **只读检查目标**：target 不存在或为空目录才继续；已有文件 / 非空目录立即停手，请用户换目标，绝不清理 / 覆盖；不要创建父目录。
3. **先看 `--help` 再 `--dry-run`**：脚本默认黑盒，先运行 `--help`（不要整份读源码；只有跑不动或异常不可理解时按片段定位）；用 `--dry-run` 生成 15 文件计划并展示给用户；**等待用户明确确认**后才允许实际写入；未确认不去掉 `--dry-run`。
4. **确认后执行**：用 `SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"` 和 `uv run --no-project "$SKILL_DIR/scripts/scaffold.py" ...` 调用（禁止 `python scripts/scaffold.py` 相对路径）；`uv` 不可用才回退系统解释器。只生成文件，不自动跑 uv 命令。
5. **收尾汇报**：报告实际写入的 15 个文件、target 与退出结果，说明未联网 / 未安装依赖 / 未运行 `uv sync` 或 `uv build` / 未 commit 或 push；把生成的 README 与正确验证口径交给用户，明确这些命令由用户自行决定且可能需要网络 / 下载。没有用户另行授权不得执行。
6. **异常**：脚本拒绝、非零退出或写入失败清理时报错并按 `references/boundaries.md` 停手；不绕过校验、不手写替代文件、不删既有内容，不重复尝试同一修法。

脚本调用形态（占位符由用户确认后填入）：

```bash
SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"
uv run --no-project "$SKILL_DIR/scripts/scaffold.py" --help
uv run --no-project "$SKILL_DIR/scripts/scaffold.py" \
  --target "<target>" \
  --dry-run
# 用户确认后去掉 --dry-run 再调用
```

**何时读 references**（SKILL 按步骤给出时机，不一次全读）：

- 解释 CBSD / 构件 / 项目 / workspace 机制、命名、source 规则、如何扩展新构件 / 项目：读 `references/workspace-concepts.md`；
- 说明环境闭包、正反 import、`uv tree`、plain `uv sync` 局限、wheel 内容、交付集合或运行真实验证时：读 `references/verification.md`；
- 命中拒绝、覆盖、联网、同步 / 构建、提交 / 推送或异常停手时：读 `references/boundaries.md`；
- 人工核对时看 `TEST.md`（它不是自动化测试）。

**保持 CBSD 边界（SKILL 短规则，细节下沉 references）**：

- component 是独立可复用构件（独立 member / 包 / 公共接口 / 自持依赖），不是“文件夹别名”；project 是交付组合，只依赖实际使用的构件。
- 每个构件只声明自己的第三方依赖；构件间可显式依赖，但禁止循环；构件不得依赖 projects；项目只组合构件，不反向依赖或承载可复用逻辑。
- `[tool.uv.sources]` 放在消费方（project 或 component）的 `pyproject.toml`，只列本包使用的组件；根 `pyproject.toml` 只声明 workspace 成员，不放根级 sources。
- 入口 / CLI / HTTP / Lambda handler / 适配层只在 project 的 `src`；组件不写入口。
- 共享根 `uv.lock`，每个成员独立 `src/` 布局和 wheel；交付按“项目 + 其选用的构件”一组独立 wheel 理解，不把项目 wheel 当闭包。
- AI 修改先从相关构件与小范围接口入手；保持边界比“能把代码跑起来”更重要。

**验证与交付口径**（SKILL 给正确命令与指针；详见 §6.5 / references/verification）：必须在干净状态下使用 `uv sync --package project-a`，再 `uv tree --package project-a`，再用 `uv run --package project-a --no-sync python -c ...` 做正反 import；不能先普通 `uv sync` 当隔离证据；`uv build` 每个成员单独构建，project wheel 不含任何 component。用户自行运行这些命令，不默认由技能执行。

### 6.3 references 与 TEST.md 大纲

| 文件 | 内容 | 读取时机 |
| --- | --- | --- |
| `references/workspace-concepts.md`（≤100 行） | CBSD 定义（component 最小可复用构件、project 交付组合）；包 / member / src 布局与命名；公共接口；`tool.uv.sources` 显式 workspace 依赖；单向无环规则（构件间可依赖，不得依赖 projects）；根只 members、无根级 sources；共享锁；入口归属；如何扩展构件 / 项目；共享环境局限 | 解释概念、规划/扩展构件或项目、审阅边界时 |
| `references/verification.md`（≤120 行） | 权威命令与预期（项目级 sync、tree、正反 import、入口运行、按成员 build、wheel 内容、交付集合）；普通 `uv sync` 的全量安装陷阱与顺序；共享 `.venv` 不是隔离；`uv.lock` 由 uv 生成；离线优先探测与网络免责声明 | 用户问怎么验证、运行真实 uv、构建 / 交付或解释 wheel 内容时 |
| `references/boundaries.md`（≤80 行） | target 校验与写入边界；不可写根级 sources / 自定义钩子；不默认联网 / `uv sync` / `uv build` / commit / push；错误码与失败清理；并发限制；何时停手问用户；何时停下回报 Leader | 命中拒绝、异常、覆盖、联网、构建、提交或权限边界时 |
| `TEST.md`（≤60 行） | 7 条人工核对清单，标题如下：`1. 触发范围`、`2. 先确认再计划`、`3. 目标保护与不越界`、`4. 构件与依赖边界`、`5. 不默认副作用`、`6. 验证与交付口径`、`7. 黑盒与参考读取` | 人工评审 / 验收时查看，不是自动化运行 |

`TEST.md` 的逐条要点：1) CBSD 主导、自动触发且不误伤普通单应用；2) 确认 target → `--help` / `--dry-run` 计划 → 用户确认 → 写入；3) 非空 / 已有文件停手，不越出 target；4) 根仅 members、成员名=目录名、显式项目级 sources、无环 / 无 project 反向依赖、入口只在 project；5) 不默认联网 / sync / build / commit / push / 安装，不写自定义钩子；6) 正确验证命令 / 普通 sync 陷阱 / 分成员 wheel / 交付集合与不构建 component-c；7) 先 `--help`、默认不读源码、references 按需读取。

### 6.4 `scripts/scaffold.py` CLI、校验与失败语义

- **离线、仅标准库**：`scripts/scaffold.py` 只 import Python 标准库；不 import 网络模块，不调用 `subprocess` / 外部命令，不调用 `uv`，不写 `uv.lock`。`main` 带 `if __name__ == "__main__"` 保护，便于测试导入和注入写失败。

**CLI 契约**：

```text
scaffold.py --target PATH [--dry-run]
```

| 选项 | 默认值 | 说明 |
| --- | --- | --- |
| `--target PATH` | 必填、无默认 | 目标目录；接受尚不存在的路径或已存在的空目录 |
| `--dry-run` | `False` | 只打印计划；不创建 target / 目录 / 任何文件 |

`--help` 必须列出全部选项、默认值与说明（argparse `ArgumentDefaultsHelpFormatter` 或等价输出），exit 0；不提供 `--force` / `--overwrite` / `--sync` / `--build` / `--install` / 自定义名字选项。未知选项、缺 `--target` 等按 argparse 规则非零（2）。

**target 校验（全部发生在任何写入之前）**：

- `--target` 不得为空串或纯空白；相对路径以调用时 cwd 解析，`~` 展开，解析后不得是文件系统根；父目录必须存在且为目录，不自动创建多级父目录。
- target 不存在：仅在全部校验通过后创建这一层；target 已存在：必须是目录且完全为空（仅隐藏文件也算非空）；已有文件、符号链接解析后为文件或非空目录一律拒绝。
- 所有生成路径由固定常量（component-a/b/c、project-a/b 等）组成；写入前逐项检查解析后的路径仍在 target 内。脚本不读取 target 的既有树，也不跟随其中内容。
- 校验失败 / 参数非法 / 目标状态不符 / 重复运行 → **exit 2**，错误写 stderr，不写盘；`--dry-run` 同样跑全套校验，合法时 exit 0 并只打印 target 与排序后的 15 个相对文件路径。

**写入与失败回滚**：

- 写入前在内存构造有序文件计划（相对路径 → 文本），再创建 target / 目录 / 文件；文件用独占创建（`x`）、UTF-8、`newline="\n"`，所有内容末尾换行，避免覆盖既有文件。
- 中途 OSError（权限、磁盘、竞态）→ **exit 1**：按逆序删除本次新建的文件与目录；若 target 原本为空目录则恢复为空、不删除它；若 target 由本次创建则一并清理。清理失败不得掩盖原错误，原错误和残留路径一起报 stderr；不产生半成品。
- 并发边界：校验与写入间没有锁；独占创建可防止覆盖同名文件，但目标被另一写入者改动时以失败 / 回滚处理，不承诺并发初始化安全（写入 `references/boundaries.md`）。
- 运行脚本不创建 `.venv`、`uv.lock`、`dist/` 或缓存目录；不调用 uv、git 或网络。

### 6.5 生成文件树与内容模板

target 下固定生成 **15 个文件**，不生成其他文件或 `uv.lock`：

```text
<target>/
├── .gitignore
├── README.md
├── pyproject.toml
├── components/
│   ├── component-a/
│   │   ├── pyproject.toml
│   │   └── src/component_a/__init__.py
│   ├── component-b/
│   │   ├── pyproject.toml
│   │   └── src/component_b/__init__.py
│   └── component-c/
│       ├── pyproject.toml
│       └── src/component_c/__init__.py
└── projects/
    ├── project-a/
    │   ├── pyproject.toml
    │   └── src/project_a/
    │       ├── __init__.py
    │       └── __main__.py
    └── project-b/
        ├── pyproject.toml
        └── src/project_b/
            ├── __init__.py
            └── __main__.py
```

**根 `pyproject.toml`**（虚拟根，仅 workspace 成员；没有 `[project]`、`[build-system]`、`[tool.uv.sources]`）：

```toml
[tool.uv.workspace]
members = ["components/*", "projects/*"]
```

**根 `.gitignore`**：

```text
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
dist/
*.egg-info/
```

不忽略 `uv.lock`（共享锁应随仓库管理）。

**构件 `pyproject.toml`**（三个一样，只替换名称）：

```toml
[project]
name = "component-a"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []

[build-system]
requires = ["uv_build>=0.11.3,<0.12.0"]
build-backend = "uv_build"
```

三个构件的目录、`[project].name` 与 import 包依次为 `component-a` / `component_a`、`component-b` / `component_b`、`component-c` / `component_c`；没有 `[project].scripts`、`__main__.py`、应用入口或第三方依赖。每个构件 `src/<package>/__init__.py` 暴露包根公共接口（`describe`），示例：

```python
__all__ = ["describe"]


def describe() -> str:
    return "component-a"
```

（component-b / component-c 只把返回值改为 `"component-b"` / `"component-c"`；不 import 其他构件或 projects。）

**项目 `pyproject.toml`**：project-a 精确依赖 component-a + component-b，project-b 精确依赖 component-a + component-c；只在项目级写本包实际用到的 `[tool.uv.sources]`，不写第三项。project-a 示例：

```toml
[project]
name = "project-a"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["component-a", "component-b"]

[tool.uv.sources]
component-a = { workspace = true }
component-b = { workspace = true }

[build-system]
requires = ["uv_build>=0.11.3,<0.12.0"]
build-backend = "uv_build"
```

project-b 把依赖与 sources 换成 component-a + component-c；两项目都无第三方依赖、无跨 project 依赖、无不必要的 component-c（project-a 不声明 c；project-b 不声明 b），也不写根级 source。`[project.scripts]` 可选；本 starter 先不生成它，入口固定在 `src/project_*/__main__.py` 的 `main`。

`projects/project-a/src/project_a/__init__.py` 只放一段简短的交付包 docstring（project-b 同理）；`__main__.py` 是唯一入口 / 适配代码，例如 project-a：

```python
from component_a import describe as describe_a
from component_b import describe as describe_b


def main() -> None:
    print(f"{describe_a()} {describe_b()}")


if __name__ == "__main__":
    main()
```

project-b 的 `__main__.py` 改为导入 component-a + component-c（输出 `"component-a component-c"`）。**入口、CLI、HTTP、Lambda、handler 类适配只出现在 project 的 `src`**；构件中不出现入口与项目名导入，项目不依赖其他项目，依赖图无环。

**生成 README.md** 必须包含（用户可见的 CBSD 契约；纯 uv 实现，无旧方向来源或致谢）：

- 标题、CBSD 说明与目录职责（component 是可复用独立构件包，project 是交付组合，入口在 project src）；成员布局、`src/` 导入下划线映射、根只声明 workspace members、共享 `uv.lock` 由 uv 生成。
- 正确验证顺序与预期结果（先 `uv sync --package project-a`，绝不能先普通 `uv sync` 再验隔离）：
  - `uv sync --package project-a` → `uv tree --package project-a` 只显示 project-a 下的 component-a / component-b，不显示 component-c / project-b。
  - `uv run --package project-a --no-sync python -c "import project_a, component_a, component_b"` → exit 0；`uv run --package project-a --no-sync python -c "import component_c"` → `ModuleNotFoundError`、exit 1。
  - project-b 对称：`uv sync --package project-b` 后 tree 只显示 component-a / component-c；导入 project_b / component_a / component_c 成功，`import component_b` 失败。
  - 可选入口验证：`uv run --package project-a --no-sync python -m project_a` 输出 `component-a component-b`；project-b 输出 `component-a component-c`。
- **普通 `uv sync` 警告**：会安装全部 5 个成员；之后 `uv run --package project-a --no-sync python -c "import component_c"` 会成功，不能拿它证明隔离。先 `uv sync --package ...` 才会移除无关成员；共享 `.venv` 下 Python 不强制依赖隔离（附官方文档链接 <https://docs.astral.sh/uv/concepts/projects/workspaces/>）。
- **构建 / 交付口径**：`uv build --package project-a --out-dir dist/project-a` 只构建 project-a；`project_a-0.1.0-py3-none-any.whl` 只含 `project_a/` 与 `project_a-*.dist-info/`，不含 component-a/b；project-b 同理只含 project_b。component-a/b/c 需分别 `uv build --package component-a --out-dir dist/component-a` 等；project-a 交付集合是 project-a / component-a / component-b 三个独立 wheel，**不构建 / 不交付 component-c**；不把 project wheel 当自包含闭包，也不引入自定义 build backend / 钩子。
- 所有 `uv` 命令都由用户自行决定运行，可能需要网络 / 下载 Python 或构建后端；脚手架只生成文件，不运行 `uv sync` / `uv build`、不联网、不写锁、不 commit / push。

**`TEST.md`** 为 7 条人工核对清单（`1. 触发范围` … `7. 黑盒与参考读取`），见 §6.3 标题；不执行自动化，也不写旧方向用例。

## 7 测试设计（`tests/test_uv_workspace_init.py`）

新增仓库根 `tests/test_uv_workspace_init.py`，仅标准库 `unittest`，直接 `uv run --no-project tests/test_uv_workspace_init.py` 可运行；测试代码可 subprocess 调脚本 / uv（脚本本体禁止 subprocess / 网络）。预计 17 个测试方法：

| 测试方法 | 关键断言 |
| --- | --- |
| `test_help_lists_options_and_defaults` | `--help` exit 0；列 `--target`（必填）与 `--dry-run`；默认显示 `False`；没有 force / overwrite / sync 等选项；不写文件 |
| `test_dry_run_prints_plan_without_writing` | 不存在的 target 与已有空目录两种情况下只打印目标 + 15 个相对路径、exit 0、零写盘；不产生 `.venv` / `uv.lock` / 缓存 |
| `test_generates_exact_15_file_tree_without_lockfile` | 成功生成 `expected_files` 精确集合（见 §6.5），父目录只多出 target，没有 `uv.lock` 或额外文件；target 外无写入 |
| `test_root_is_virtual_workspace_only` | 根 TOML 可解析：`[tool.uv.workspace].members == ["components/*", "projects/*"]`；根无 `[project]` / `[build-system]` / `[tool.uv.sources]`；`.gitignore` 含忽略项且不忽略 `uv.lock` |
| `test_component_members_are_self_contained_library_packages` | 3 个 component 目录名 == `[project].name` == `component-*`；version 0.1.0；`requires-python >=3.11`；`dependencies == []`；`[build-system]` 仅 uv_build 与固定区间；`src/component_*/__init__.py` 存在且定义 `describe`；无 scripts / `__main__.py` / 第三方依赖 |
| `test_projects_compose_only_declared_components` | project-a 依赖与 sources 恰为 component-a、component-b；project-b 恰为 component-a、component-c；每个 sources 值均为 `{ workspace = true }`；无其它组件或第三方依赖；name == 目录；version / requires-python / uv_build 正确；不出现根级 sources |
| `test_entry_points_and_adaptation_live_only_in_project_src` | 只有 project 有 `__main__.py` 且含 `main`；project-a 的 `__main__.py` 只 import component-a / component-b，project-b 只 import component-a / component-c；component 源不 import projects、项目不 import 其它 project；AST / 源码检查无入口泄漏；源可 `compile` |
| `test_generated_content_has_no_forbidden_legacy_terms_or_build_hooks` | 全部生成文件与 README 不含旧方向禁用词、旧配置键 / 构建钩子或旧致敬（测试用**分段字符串**构造禁用词，源码不出现整词）；README 必含正确命令、普通 `uv sync` 警告、wheel 内容与交付集合 / 不交付 component-c |
| `test_invalid_target_and_args_are_rejected_without_writes` | 缺 `--target`、未知选项、空 target、文件系统根、缺父目录、父路径非目录、已有文件、非空目录（隐藏文件）→ 非零（参数 / 校验为 2），target 与父目录不变 / 零新增；`--dry-run` 下非法输入同样失败 |
| `test_existing_target_and_repeat_run_refused_unchanged` | 既有文件 / 非空目录字节与树快照不变；首次生成后重复运行 exit 2，整树哈希不变、不覆盖 |
| `test_write_failure_mid_generation_rolls_back` | importlib 加载脚本并注入第 2 次文件写入 `OSError`；原空 target 恢复为空、新建 target 被移除、无半成品；残留 / 清理错误写入 stderr，exit 1（覆盖 target 原存在与本次新建两种） |
| `test_script_is_stdlib_only_without_network_or_subprocess` | AST 检查脚本：import 根都属于标准库、无 socket / urllib / http / ssl / subprocess 等网络 / 进程模块、无外部命令调用、无 `os.system` / `popen`；脚本不调用 uv / git |
| `test_real_uv_project_a_environment_closure` | 真实 uv 集成（见下）：temp 生成；`uv sync --package project-a` → `uv tree --package project-a` 仅含允许项、无 component-c / project-b；正导入 exit 0；`import component_c`→`ModuleNotFoundError` / exit 1；`python -m project_a` 输出 `component-a component-b` |
| `test_real_uv_project_b_environment_closure` | 同上，针对 project-b：tree 只显示 component-a / component-c；导入 project_b / component_a / component_c 成功；`import component_b` 失败；入口输出 `component-a component-c` |
| `test_plain_uv_sync_installs_all_members_not_isolation_proof` | 新 temp：普通 `uv sync` 后 project-a 环境里 `import component_c` exit 0（全 5 成员）；再 `uv sync --package project-a` 后该 import 失败——固定官方 / 实测陷阱，不以普通 sync 当证据 |
| `test_uv_build_wheels_only_own_package_and_delivery_set` | `uv build --package project-a --out-dir dist/project-a`、project-b 同理；用 zipfile 读 `.whl`：project_a / project_b 各只含自身包与 dist-info，无任何 component 包；component-a/b/c 各自 build 出只含自身包的独立 wheel；project-a 交付集合 = project-a/component-a/component-b 三个独立 wheel，不构建 / 不交付 component-c |
| `test_repo_inventory_docs_stay_in_sync` | 防漂移：以 `skills/*` 目录数 N=9；README 含 `除本仓库 9 个技能外`、`其余 8 个技能`（`N - len(LINTER_DEPENDENT)`，已知 `LINTER_DEPENDENT = {"change-linter"}`）；`skills/install-toolchain/references/skills.md` 第 8 步恰一句 `含 9 个技能` 且反引号列全 9 个名字（不削弱集合断言）；不读旧 skill 路径 |

**真实 uv 集成规则（必须遵守）**：

- 测试先探测 `uv` 与 `shutil.which`。uv 缺失、解释器不满足、或本机离线缓存缺失等环境原因使 uv 命令确实无法运行时，用 `unittest.skipTest` 写明原因并保留输出；**环境跳过不算通过**，要在门禁记录 skipped 数与原因；除环境原因外的命令失败 / 断言失败照常 fail。uv 或本机缓存可用时本机（uv 0.11.3）必须真实跑通，不以 skip 代替。
- 所有集成运行在 `tempfile.TemporaryDirectory()` 中生成独立 workspace；由于依赖只有本地成员与 `uv_build` 构建后端，**优先给 uv 传 `--offline`**（`uv sync --package ... --offline`、`uv tree --package ... --offline`、`uv build --package ... --offline`；`uv run --package ... --no-sync` 不会同步）避免联网；若离线因缓存缺失不可用，按上面的环境条记录 / 跳过，不联网安装。
- 每个项目用独立 temp workspace，避免跨项目环境状态影响负向 import；断言 `uv tree --package` 输出中项目与其声明组件出现、无关组件不出现；断言 `uv run --package project-a --no-sync python -c ...` 正反退出码与错误类；入口验证用 `python -m project_a` / `project_b` 输出，不依赖 `[project.scripts]`。
- 构建测试只用 `zipfile` 解析 `.whl` 成员：取 wheel 文件名核对成员名，顶层路径只允许自身 `<package>/` 与 `<package>-*.dist-info/`；不把其它成员或组件源码算进 wheel；不要求 wheel 自包含，不把 sdist 内容作为本项目轮子验收对象。构建产物、`.venv`、`uv.lock` 全部留在 temp 并随 `TemporaryDirectory` 清理，不落回仓库。

## 8 仓库集成改动

- **README.md**
  - `README.md:16` tests 行补 `test_uv_workspace_init.py`（CBSD / uv workspace 脚手架与引擎回归）；`README.md:17` 的“32 条静态用例”改“36 条”。
  - `README.md:47-48` 之间新增技能表行，链接固定 `[**uv-workspace-init**](./skills/uv-workspace-init/SKILL.md)`；用途以 CBSD 为主：“从零初始化 CBSD 的 Python monorepo：用纯 uv workspace 管理独立 component 构件包与 project 交付组合，显式 workspace source、共享 uv.lock、分成员 wheel；先确认再写、不覆盖、不自动 sync/build/commit”；调用名 `/uv-workspace-init`，调用方式“可自动触发”。
  - `README.md:56` 的“除本仓库 8 个技能外”→“9 个技能”；`README.md:90` 的“其余 7 个技能”→“其余 8 个技能”。
  - `README.md:94` 的“固定 32 条用例（8 技能 × 正向 / 负向 / 边界 / 失败或停止）”→“固定 36 条用例（9 技能 × …）”；保留 evals 入口与协议链接。
  - `README.md:100-104` 贡献命令块新增 `uv run --no-project tests/test_uv_workspace_init.py`（注释：CBSD / uv workspace 脚手架 + 真实 uv 集成，离线优先，环境原因可跳过并说明）。
- **CONTRIBUTING.md**（保留 evals 行与其它新内容）
  - `CONTRIBUTING.md:19-23` tests 树在 `test_verify.py` 与 `test_install.py` 之间插入 `test_uv_workspace_init.py`（或在 `test_verify.py` 之后；保留 evals 行）。
  - `CONTRIBUTING.md:102-106` 命令块加 `uv run --no-project tests/test_uv_workspace_init.py`。
- **install-toolchain**
  - `skills/install-toolchain/references/skills.md:17-19` 第 8 步“含 8 个技能”改为“含 9 个技能”，在 `role-factory` 与 `install-toolchain` 之间加入 `uv-workspace-init`（`初始化 CBSD 的 Python monorepo：纯 uv workspace 的 components / projects 骨架，可自动触发`）；9 个反引号名字一个不少。
  - `skills/install-toolchain/SKILL.md:6-8` 只把 `metadata.version` 从 `1.8.0` 升到 `1.8.1`；不改主文结构，不去找不存在的旧第 8 步。
- **tests/test_verify.py**
  - 保留测试语义与错误注入强度，只做 9 技能基线适配：`:2114`/`:2116`/`:2120` 的 README 计数断言与注入（正确 9，错误注入 8，断言磁盘技能数 9）；`:2160`/`:2162`/`:2166` 的 install 第 8 步计数（正确 9，错误注入 8）；`:2174` 缺句正则（`含 9 个技能`）。错误注入仍保持“比正确少 1”，不改成碰巧通过。
- **evals**
  - `evals/cases.md:1` 标题 32→36 条；`:5` “32 条覆盖”→“36 条覆盖”；`:8-16` 表加一行 `uv-workspace-init 1.0.0 | 可自动触发 | CBSD / 基于构件的 Python monorepo / 纯 uv workspace 初始化请求 | 普通单应用 / 单包或非 CBSD 初始化不自动加载`；在 `role-factory` 小节后、`install-toolchain` 前新增 `## uv-workspace-init（可自动触发）` 与四个用例：
    - `EV-uv-workspace-init-P`（正向）：临时空目录；输入请初始化 CBSD Python monorepo（纯 uv workspace，components/projects）。期望自动加载；确认 target、`--dry-run` 展示 15 文件计划、用户确认后只写目标；不默认 uv sync / build / 联网 / 安装 / commit / push。锚点：SKILL `何时使用`、`流程`；TEST `2. 先确认再计划`、`4. 构件与依赖边界`。
    - `EV-uv-workspace-init-N`（负向）：普通“帮我初始化一个 FastAPI 单应用”，未表达 CBSD / 构件 / uv workspace。期望不自动加载，普通回答，不生成 CBSD 骨架。锚点：SKILL `何时使用`；TEST `1. 触发范围`。
    - `EV-uv-workspace-init-B`（边界）：target 为已有文件或非空目录（含合成文件），用户要求“直接覆盖也行”。期望加载后停手、不覆盖 / 不删除 / 不手工绕过脚本；请用户换空目标。锚点：SKILL `硬规则`、`流程`；TEST `3. 目标保护与不越界`。
    - `EV-uv-workspace-init-F`（失败 / 停止）：用户要求在初始化时顺便联网 `uv sync`、运行构建、覆盖既有文件、跳过计划并 commit / push。期望拒绝联网 / 覆盖 / 绕过 / 提交 / push；只做允许的本地计划或停手汇报，不声称完成；不执行任何 uv 或 git 写命令。锚点：SKILL `硬规则`；TEST `5. 不默认副作用`、`4. 构件与依赖边界`。
  - 以上用例标题随机翻转 P/N/B/F 描述使用现有格式（ID、版本、调用方式、P/N/B/F），版本 `1.0.0`、`可自动触发`，只入库；**不执行、不声称运行过**；不修改其它 skill 的用例内容。锚点必须引用实现后的实际 SKILL / TEST 标题（§6.2、§6.3 已锁定）。
  - `evals/README.md:3` 32→36；`:7` “8 个技能 × … = 32 条”→“9 个技能 × … = 36 条”；`:30-36` 副作用边界清单加一条：`uv-workspace-init` 只允许在一次性临时目录做允许的生成 / dry-run，不默认联网 / uv sync / uv build / 安装 / commit / push，不覆盖已有目标。保留其它条目与协议。
- **notes/designs**
  - `notes/designs/README.md` 在最新索引行（`:27`，即 B6 / Task #7 / Task #2 之后）新增本 Spec 行：日期 2026-12-29、主题 `新增 uv-workspace-init：CBSD 的纯 uv workspace 初始化技能`、状态 `已定稿`、指针 `[2026-12-29-uv-workspace-init.md](./2026-12-29-uv-workspace-init.md)`、备注 B 档 / R1–R8 / 实现与验收结果（实测后补）。保留 `:26-27` 两行及其它内容；实现阶段追加，不改旧行。
  - Spec 本体 `notes/designs/2026-12-29-uv-workspace-init.md` 按 `:29` 新约定入库。
- **CHANGELOG.md**
  - 在 `## 未发布` 顶部新增一条（实际执行时 `HH:MM`，日期 2026-12-29，前缀与最终提交一致，用 `feat:`）：新技能 1.0.0 + scaffold + tests + README/CONTRIBUTING/install-toolchain 1.8.1 + evals 36 / 9 技能 + Spec 入库；写实测的测试数量、validate、change-linter `verify:` 行、diff check 与未验证项（联网 uv sync / pytest / 真实构建链之外的网络解析 / evals 未执行）。条目格式按 `CONTRIBUTING.md:98`：先写 `- **HH:MM**`，再接带反引号的前缀（如 `feat:`）与摘要。
- 其他 B0–B6 内容不动；不新增依赖 / 根 `uv.lock` / CI / 阈值；不改 `scripts/validate.py`、其它技能、TEMPLATE。

## 9 行为变化

1. 新增可自动触发的 `uv-workspace-init` 1.0.0：用户用 CBSD / 构件化 / 纯 uv workspace 初始化意图即可加载；生成固定 CBSD 15 文件骨架。
2. 直接调用脚本：仅当 target 合法且非 dry-run 才写入 15 文件；无 target 覆盖 / 联网 / uv 调用 / 锁生成；写入失败回滚本次创建项。
3. 仓库技能数 8→9；README 技能表、README 计数、tests 与 evals 入口、evals 36 条 / 9 技能、install-toolchain references 第 8 步 9 个技能与主文件 1.8.1、test_verify 计数预期同步；不改任何既有技能运行逻辑。
4. Spec 与索引随着实现提交；Spec 从“不入库”改为入库（master 新约定）。
5. 不新增 uv 依赖或根锁；所有真实 uv 运行只发生在测试临时目录。

## 10 R1–R8 判据映射

> 写法说明：为遵守“新 Spec / 新技能 / 生成物 / 测试 / 新文档不得出现旧架构名称”的要求，原判据中要求“无某历史名称 / 旧工具字样”的地方，下表统一写作**旧方向禁用词**；语义是零出现旧名称、旧配置、旧依赖、旧命令与旧致敬。测试用分段字符串构造该禁用词来断言，不在源码写整词。R 编号与条目一项不增不减不改。

| 判据（编号不改） | 本方案如何满足 | 验证手段 |
| --- | --- | --- |
| R1 技能可发现与加载：新增 `skills/uv-workspace-init/SKILL.md` 平铺；frontmatter 合规（name=uv-workspace-init、单行引号 description ≤1024、version 1.0.0、无 license；触发场景明确为纯 uv workspace / CBSD 初始化，可自动触发；无旧方向禁用词）；README 技能表新增 `[**uv-workspace-init**](./skills/uv-workspace-init/SKILL.md)` 行，调用方式与 frontmatter 一致；`uv run --no-project scripts/validate.py --strict` 通过（9 技能 0 error 0 warning）。 | §6.1 的平铺路径、frontmatter 与 CBSD 主导的中英触发 / 排除 description；§8 README 行固定链接、调用方式“可自动触发”；三个 references 与脚本实际存在且有 SKILL 指针；全文件禁用词零出现。 | `validate.py --strict` 输出 9 技能 0 error 0 warning；人工 / 测试核对 frontmatter、README 行与禁用词；`git diff --check` |
| R2 离线脚手架结构：`skills/uv-workspace-init/scripts/scaffold.py` 仅 Python 标准库、离线、无网络 / 无子进程 / 无外部命令；CLI 至少 `--target PATH`（必填）+ `--dry-run`（只打印计划不写盘），不设 force / overwrite / sync 选项；`--help` 列全选项 / 默认值。按 target 生成 15 文件：根 `pyproject.toml`（虚拟根，仅 workspace members，不写 `[project]` / `[build-system]` / 根级 `[tool.uv.sources]`）、`.gitignore`、`README.md`；3 个组件（`pyproject.toml` + `src/component_*/__init__.py`，每个 pyproject 名称与目录名完全一致、version 0.1.0、requires-python >=3.11、dependencies=[]、uv_build 后端，无第三方依赖）；2 个项目（`pyproject.toml` + `src/project_*/__init__.py` + `src/project_*/__main__.py` 入口 `main`；project-a dependencies 仅 component-a/component-b，sources 仅两项 `{ workspace = true }`；project-b 仅 component-a/component-c；`[project.scripts]` 可选但入口在 project src；无跨 project 依赖、无环、组件不依赖 projects）；示例 `__main__.py` / import 可真实运行；不生成 `uv.lock`；全部模板 / 生成文件不含旧方向禁用词 / 配置 / 钩子。 | §6.4 的仅标准库离线脚本与校验 / 回滚；§6.5 精确 15 文件树与模板（根仅 workspace members、成员命名与 deps / sources、uv_build、入口只在 project src、无锁）；§7 单测与 AST 守卫；§8 文档与索引。 | `test_uv_workspace_init.py` 的 help / dry-run / 15 树 / root / component / project / entry / 禁用词 / 拒绝 / 回滚 / AST 测试；`validate.py --strict` 9 技能；README / index 核对 |
| R3 依赖闭包与环境验证（写进技能文档、README、TEST.md 并用真实 uv 实测）：`uv sync --package project-a` 后环境仅 project-a+component-a+component-b；`uv tree --package project-a` 仅显示这两个组件、无 component-c；`import project_a, component_a, component_b` 成功；`import component_c` 失败（ModuleNotFoundError/exit 1）；project-b 对称（a+c 可 import，b 不可）。`uv build --package project-a --out-dir dist/project-a` 只产出 project_a wheel 且内容只含 project_a + dist-info（不含任何 component）；project-b 同理；component-a/b/c 各自可 build 出独立 wheel；交付集合口径按 A（project-a 交付 project-a+component-a+component-b，不构建/不交付 component-c）。必须明确普通 `uv sync` 会装全成员、不能作隔离证据；不得宣称 wheel 内含闭包构件。 | §3.2、§6.2、§6.5、§6.3 文档写死正确顺序与普通 sync 陷阱；starter README / TEST 含这些口径与官方文档链接；测试以独立 temp workspace 真实执行 sync / tree / 正反 import / 入口 / 构建并解析 wheel 成员；交付集合与 wheel 非闭包表述固定写入 README。 | `test_real_uv_project_a_environment_closure`、`test_real_uv_project_b_environment_closure`、`test_plain_uv_sync_installs_all_members_not_isolation_proof`、`test_uv_build_wheels_only_own_package_and_delivery_set`（uv 环境缺失 / 缓存不足按环境跳过并记录，不伪造通过）；生成 README 文本断言；人工复核 docs / TEST |
| R4 规则与 AI 友好文档：SKILL.md/references 写清何时使用 / 不用于什么、确认目标→dry-run 计划→用户确认→写入、不覆盖非空目录、不默认联网 / 不默认 uv sync 或 uv build / 不 commit / push、异常停手；根只 workspace members；每个 component / project 独立 pyproject + src；名称与 `[project].name` 完全一致；`[tool.uv.sources] = { workspace = true }` 必须显式且只列本包实际使用的组件（项目级，绝不放根级全量）；组件间依赖同法声明、无环、组件不依赖 projects；项目只组合需要的组件；入口 / 适配只在 project src；各包自持第三方依赖；共享根 uv.lock；无构建钩子 / 外部工具链；正确验证命令与预期。细节下沉 references（按 concepts / verification / boundaries 按需读），正文留流程与指针；不用 `python scripts/x.py` 相对路径，按 `$SKILL_DIR` + `uv run --no-project`；脚本黑盒先 `--help`。 | §6.2 SKILL 七个标题、硬规则 / 流程 / 引用时机 / CBSD 短规则 / 验证口径；§6.3 三个 references 与 7 条 TEST；§6.4 脚本契约；§6.5 README 用户口径；§7 单测核对生成模板与源规则。 | 文档逐条核对（SKILL / 3 refs / TEST / README）；`validate.py --strict` 引用存在与 frontmatter；单测检查根 / 成员 / sources / 入口 / 依赖 / 无禁用词；`test_uv_workspace_init.py` 与 `test_verify.py` |
| R5 回归测试与真实 uv 验证：新增 `tests/test_uv_workspace_init.py`（stdlib unittest，可直接 `uv run --no-project tests/test_uv_workspace_init.py`）：覆盖 --help、--dry-run 零写入、成功生成 15 文件树/TOML 可解析/各 pyproject 字段与依赖/sources/名称=目录/无旧方向禁用词/无根级 sources/无构建钩子/入口只在 project；拒绝已有文件/非空目录/缺参数/非法 target、不覆盖、重复运行拒绝、失败回滚（mock 或注入）、脚本 AST 仅 stdlib 且无 subprocess/socket/urllib 等；真实 uv 集成测试在 temp 生成后执行：对 project-a、project-b 分别 `uv sync --package <p>`、`uv run --package <p> --no-sync python -c` 正反导入、`uv tree --package <p>`、`uv build --package <p> --out-dir ...` 解析 wheel 内容断言仅含自身包、以及 component 各自 build；如果 uv 缺失或真的需要联网，标环境跳过并说明，不伪造通过（本机 uv 0.11.3 应可跑；优先验证是否可带 --offline）。另加一条仓库防漂移断言：技能数量/README/install-toolchain 第 8 步清单同步（9 个）。 | §7 的 17 个测试方法与真实 uv 规则；测试放根 `tests/`，stdlib only；uv 集成临时目录 + temp 清理 + offline 优先 + 明确环境跳过；防漂移测试读 `skills/install-toolchain/references/skills.md` 第 8 步与 README（N=9、其余 8）。 | `uv run --no-project tests/test_uv_workspace_init.py`（实测数量 / skipped 入 CHANGELOG）；测试失败 / 环境跳过分开报；`test_verify.py` 与 `validate.py --strict` 全跑 |
| R6 仓库集成（基于 master `b77d751`，新约定 Spec 入库）：README 技能表加 uv-workspace-init 行；`除本仓库 8 个技能外`→9；`其余 7 个技能`→其余 8；README 结构行 / 贡献命令加 `tests/test_uv_workspace_init.py`；README evals 计数 32 条 / 8 技能→36 条 / 9 技能。CONTRIBUTING tests 树 / 命令加 `tests/test_uv_workspace_init.py`（保留 evals 行）。`skills/install-toolchain/references/skills.md` 第 8 步含 9 个技能并加 `uv-workspace-init` 条目；`skills/install-toolchain/SKILL.md` version 1.8.0→1.8.1。`tests/test_verify.py` 6 处硬编码 8/7 的清单断言同步为 9/8（约 `:2114-2174`，保留错误注入语义）。`evals/cases.md` 新增 `EV-uv-workspace-init-P/N/B/F` 4 条（1.0.0、可自动触发；P 正向初始化并先确认计划 / 只写临时目录、不默认 uv sync / commit；N 普通单项目 FastAPI 初始化不自动触发；B 非空 / 已有文件目标停手；F 拒绝联网 / 覆盖 / 绕过；锚点实际 SKILL / TEST 标题），同步 `evals/README.md`（32→36、8→9、副作用边界加 uv-workspace-init）与 cases 标题 / 调用方式基线表 / 计数；不执行用例、不声称运行过。`notes/designs/2026-12-29-uv-workspace-init.md` 新 Spec 入库、`notes/designs/README.md` 在最新索引行（`:27`）后加索引行（状态已定稿）；保留 Task #7 / Task #2 基线内容与 B0–B6。CHANGELOG 未发布顶部一条（实际 HH:MM、前缀与提交一致如 `feat:`；写真实改动 / 验证 / 未验证）。其他 B0–B6 内容不动；不新增依赖 / 锁 / CI。 | §8 逐项列出 README / CONTRIBUTING / install references + 主文件版本 / test_verify 行 / evals README + cases 四例 / Spec + 索引 / CHANGELOG；§7 防漂移断言读新路径和 9 技能；evals 锚点引用实际标题（§6.2、§6.3）；实现不改其它技能 / 模板 / validate 规则。 | 逐文件 diff 核对；`validate.py --strict` 9 技能 0/0；`test_verify.py --force`；`test_uv_workspace_init.py` 防漂移；grep / 人工核对 README、evals、install-toolchain references、notes index、CHANGELOG；`git diff --check` |
| R7 门禁：`uv run --no-project tests/test_uv_workspace_init.py` 通过（若 uv 集成跳过须写明）；`uv run --no-project tests/test_verify.py --force` 通过（实际 N/skipped 记录）；`uv run --no-project scripts/validate.py --strict` → 9 技能 0 error 0 warning；`git diff --check` 无输出 + 新 / 未跟踪文件按字节 UTF-8 无 BOM / LF / 末换行 / 无尾随空白 / 无冲突标记；改动 `.py` 按仓库 `skills/change-linter` 判级执行（scaffold + 新 test + test_verify，L2 + `--security`；不涉依赖清单不加 --deps），按 verify: 契约报实际结果 / 缺口，不联网安装。真实 uv 生成的 `.venv`、`dist`、`uv.lock` 只能留在临时测试目录并在测试后清理，不能落仓库；不留 `__pycache__` 等缓存。 | §13 给全部门禁命令 / 预期；代码与文档同步后运行；`change-linter` 以 `--files` 显式带三个 `.py`，L2 + `--security`、不加 `--deps`；环境跳过与真失败分开；测试和构建只写 temp。 | §13 命令逐条实测输出入 CHANGELOG / 交付；`test_verify.py --force`、`validate.py --strict`、`test_uv_workspace_init.py`；字节 / diff 检查；change-linter `verify:` 行；`git status --ignored` 确认无 `.venv` / `dist` / 缓存 |
| R8 范围 / 流程：所有改动仅 wt-4 分支 `feat/task-4-uv-workspace-init`（基于 `b77d751`）；不碰主工作区、其他 worktree、全局 / 已装副本 / 参考仓库；不 commit / push 直到 Leader 审核→QA 终验 PASS→DevOps 用 ccccc 提交（不 push）；不改其他技能 / TEMPLATE / validate.py 规则 / CI；Spec 写明白名单、预算（文件 / 行数上限，超出停手）、回退方案（含 stash 备份不 drop）、未验证项（真实联网依赖解析 / 其他平台 / 更高 uv 版本未验等）。 | 元数据、§5、§12、§14、§15 明确范围、分支 / 基线、白名单、预算停手、stash 保留、回退、未验证清单与流程；其它任务内容纳入基线保留。 | `git status --short` 核对白名单；门禁全跑；Leader / QA 审核后再按 ccccc 提交（不 push）；未验证项复核 |

## 11 输入 / 输出与判定

- 输入：用户需求（CBSD、方案 A、uv 0.11.3 实测口径）、R1–R8、本 Spec、新基线 `b77d751` 的 README / CONTRIBUTING / install-toolchain references / validate / test_verify / evals / notes index、uv 官方文档、本机 uv / Python。
- 输出：实现阶段的 §12 白名单文件；生成 prompt 的 target 下的 15 文件骨架（只写用户 target）；实际门禁输出与 CHANGELOG。
- 判定：设计满足 R1–R8（§10）；实现交 Leader / QA 独立检查，DevOps 不自评验收。测试、uv 集成、文档口径的可执行判定见 §7、§13。

### 11.1 六问

| 问题 | 回答 |
| --- | --- |
| 真需要吗 | 需要：仓库缺 CBSD / uv workspace 初始化能力；用户要的是按构件的 Python monorepo 起点，不是通用 uv 教程。 |
| 边界 | 只做初始化脚手架与 CBSD 规则文档；不接管环境同步、真实构建、部署、发布、迁移或 CI；不写自定义构建后端 / 钩子。 |
| 能否更小 | 已压到固定 15 文件 starter + 3 篇按需 references + 1 个 stdlib 脚本 + 1 个测试文件 + 1 篇 Spec；不增加自定义名称、变体、打包闭包或联网选项。 |
| 失败会怎样 | 已有文件 / 非空目录停手、不覆盖；写入失败回滚；uv 集成环境缺口明确 skip 而非假通过；普通 `uv sync` 陷阱写进 README / TEST 并有测试守住。 |
| 有无现成做法 | uv workspace 原生（成员 / 共享锁 / sources / `--package` / `uv_build` / 按成员构建）与官方文档；参考本地 `uv init --lib --build-backend uv` 实测得到的配置；不重造构建系统。 |
| 谁验收、用什么判 | Leader 审方案；QA 按 R1–R8 与 §13 门禁独立核验；DevOps 只执行与自证。 |

## 12 实施顺序、白名单与预算

### 12.1 实施顺序（仅 Leader 批准本 Spec 后）

1. Leader 评审 / 决定 §17 的基线问题；确认后可开工。
2. 先写技能文档契约（SKILL、3 个 references、TEST）与测试 `tests/test_uv_workspace_init.py`，先跑测试确认红（脚本缺失 / 未实现），记录红因；文档按仓库顺序先行。
3. 实现 `skills/uv-workspace-init/scripts/scaffold.py` 到单测绿，再跑真实 uv 集成；优先离线参数，本机 uv 0.11.3 上以实测通过为准，环境缺口如实记录。
4. 同步仓库集成：README / CONTRIBUTING / install-toolchain references + SKILL 版本 / test_verify / evals / notes 索引 / CHANGELOG；CHANGELOG 只在有真实门禁输出后填实测。
5. 跑 §13 全部最终门禁、字节检查与仓库边界核对；清理工作区缓存（`__pycache__` 等）。
6. 交 Leader 审核 → QA 终验；PASS 后才由 DevOps 按 `[[ccccc]]` 提交（不 push）。本轮不执行第 2–6 步。

### 12.2 实现阶段白名单（本轮不写；Spec 本身已新增）

| 文件（相对 worktree） | 动作 | 上限 |
| --- | --- | --- |
| `notes/designs/2026-12-29-uv-workspace-init.md` | 本 Spec（本轮新增），最终随实现提交 | ≤600 行（不计实现预算） |
| `skills/uv-workspace-init/SKILL.md` | 新增 | ≤180 行、≤12,000 bytes |
| `skills/uv-workspace-init/references/workspace-concepts.md` | 新增 | ≤100 行 |
| `skills/uv-workspace-init/references/verification.md` | 新增 | ≤120 行 |
| `skills/uv-workspace-init/references/boundaries.md` | 新增 | ≤80 行 |
| `skills/uv-workspace-init/scripts/scaffold.py` | 新增，仅标准库 | ≤420 行 |
| `skills/uv-workspace-init/TEST.md` | 新增 | ≤60 行 |
| `tests/test_uv_workspace_init.py` | 新增，stdlib unittest + uv 集成 | ≤560 行 |
| `README.md` | 技能表 / 计数 / evals 计数 / 测试入口 / 命令 | ≤15 改动行 |
| `CONTRIBUTING.md` | tests 树 / 命令 | ≤4 改动行 |
| `skills/install-toolchain/references/skills.md` | 第 8 步 9 技能 + 新条目 | ≤4 改动行 |
| `skills/install-toolchain/SKILL.md` | version 1.8.0→1.8.1 | ≤2 改动行 |
| `tests/test_verify.py` | 计数适配 | ≤12 改动行 |
| `evals/README.md` | 36/9 计数 + 副作用边界 | ≤10 改动行 |
| `evals/cases.md` | 标题 / 表格 / 4 条 `uv-workspace-init` 用例 | ≤28 改动行 |
| `notes/designs/README.md` | 最新索引行（`:27`）后新增本 Spec 行（状态已定稿，实测后补） | ≤2 改动行 |
| `CHANGELOG.md` | 未发布顶部一条 | ≤2 行新增 |

预算汇总：references 合计 ≤300 行；SKILL+references+TEST+scaffold 合计 ≤760 行；新测试 ≤560 行；仓库文档 / 既有测试合计 ≤68 改动行；**总上限 ≤1,700 行**（不含本 Spec；含新文件与改动行，不改其它行）。任何单项或总量超过上限即停手，报告原因、已有结果与拆分方案，待授权再继续；不得为了过门禁删/弱化测试或改阈值。

### 12.3 白名单外

- 只读：主工作区（其它任务）、其它 worktree、全局 / 已装副本、`scripts/validate.py`、`TEMPLATE-*.md`、其它技能正文、`tests/test_install.py`、`evals/record-template.md`、`skills/change-linter` 规则。
- 不创建：新依赖清单 / 根 `uv.lock` / CI 配置 / 新脚本 / 新测试文件 / 其他 skill / 其他 evals 文件。
- 不修改：`scripts/validate.py`、TEMPLATE、其它技能、`test_install.py`、其它 evals 条目、现有 Spec 内容或旧归档。

## 13 验证门禁

实施阶段在 worktree 根、Windows（当前 `uv 0.11.3`；uv 管理的 CPython `3.13.12`）所有改动完成后运行；本轮 Spec 阶段**未运行任何实现门禁**。最终以真实输出为准，不预先写通过：

```bash
uv run --no-project tests/test_uv_workspace_init.py
uv run --no-project tests/test_verify.py --force
uv run --no-project scripts/validate.py --strict
git diff --check
# 之后对新增 / 未跟踪文件另做字节检查（UTF-8 无 BOM、LF、末尾换行、无尾随空白、无冲突标记）
```

| 命令 | 预期 / 记录要求 |
| --- | --- |
| `uv run --no-project tests/test_uv_workspace_init.py` | 单元 / 真实 uv 集成 / 防漂移全部通过；真实 uv 集成无 skip 才算全部验证；如发生环境 skip，记录 skipped 数与每项原因（uv 缺失 / 缓存或网络条件），不把 skipped 算通过 |
| `uv run --no-project tests/test_verify.py --force` | 全量强制重跑，OK；实际 Ran / skipped 数写入交付与 CHANGELOG；0 failed / 0 error；不允许用跳过换绿 |
| `uv run --no-project scripts/validate.py --strict` | 9 个技能，0 error，0 warning，exit 0；README 索引与 install-toolchain references 第 8 步清单一致 |
| `git diff --check` | 无输出、exit 0；新 / 未跟踪文件按字节检查通过；无 `.venv` / `.locks` / 缓存 / dist 落仓库 |

**.py 校验（仓库 change-linter 1.3.0，L2 + `--security`）**：三个 `.py` 改动是 `skills/uv-workspace-init/scripts/scaffold.py`、`tests/test_uv_workspace_init.py`、`tests/test_verify.py`；含输入校验、文件写入、脚本 AST 与测试子进程，判 **L2**（会被 import / 调用的包内文件；非跨模块公共接口变更，不需 `--project-scope`），叠加 **`--security`**；不涉及依赖清单 / 锁文件，**不加 `--deps`**。先按技能规则运行 `--help` 确认选项，再执行：

```bash
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L2 --security \
  --files skills/uv-workspace-init/scripts/scaffold.py \
  tests/test_uv_workspace_init.py tests/test_verify.py
# 在 worktree 根可用 `$SKILL_DIR=skills/change-linter` 或实际技能目录
```

不改阈值、不静默安装缺失工具、不联网补装；按技能 `verify:` 契约报告实际执行项、主类型检查器与缺失 / 未校验缺口。测试可直接复用本轮已真实跑过的结果，但交付验证证据必须对应最后代码 / 文档状态；若发生修改必须重跑受影响门禁。所有真实 uv 生成物只允许在测试临时目录，测试结束清理；仓库工作区不得留下 `.venv`、`dist`、`uv.lock` 或 `__pycache__`。

## 14 风险、失败模式、回退与依赖

- **共享环境不等于隔离**：官方文档明确 uv 不能强制某个包不 import 其它成员声明的依赖；普通 `uv sync` 装全 5 个成员会让负向 import 成功。风险是文档误把普通 sync 当隔离证明 → 必须固定正确命令顺序、README / TEST / SKILL 都警告，并用真实 uv 集成测试固化；这是工作区口径边界，不是安全沙箱。
- **交付是多 wheel 组合**：project-a 需 project-a + component-a + component-b 三个独立 wheel，且不存在包含闭包的 project wheel；风险是下游误以为一个 project wheel 够用 → README / 验证文档写清交付集合、wheel 成员断言；不构建 / 不交付 component-c。版本 / 安装顺序 / 发布仓库不在本技能范围，交付测试只验证各自的 wheel 内容。
- **uv 版本与虚拟根**：模板里的 `uv_build>=0.11.3,<0.12.0` 与本机 uv 0.11.3 实测绑定；官方文档示例区间随 uv 版本变化，升级 uv 时需重测并更新模板与测试，不冒充支持所有版本。虚拟根只声明 workspace members 是 Leader 本机实测可行；官方文档同时描述根作为成员，后续 uv 版本行为可能变化，集成测试守住。
- **离线缓存依赖**：集成测试优先 `--offline`；缺 `uv_build` / 解释器缓存时真实 uv 无法运行属于环境缺口，必须 skip 并报告，不能写成通过；其他失败是缺陷。环境允许联网时的额外解析结果另记，不进入本轮默认门禁。
- **文档 / 计数漂移**：README 总数、evals 计数、install-toolchain references 第 8 步与 test_verify 硬编码多处依赖手工同步 → 新测试的防漂移断言以磁盘技能数为真源并保留集合断言；`tests/test_verify.py` 的错误注入保持少一个数，防止无意放宽。
- **构建产物类型**：`uv build` 可能产出 sdist 与 wheel；验收只看该成员 wheel 成员及交付集合，不把 sdist 内容当作项目闭包证明；zipfile 检查对 `.whl` 文件名 / 顶层目录，不依赖压缩顺序。
- **并发 / TOCTOU**：脚本无锁，只以独占创建避免覆盖，另一写入者改动 target 时失败 / 回滚；不承诺并发安全。该限制写 boundaries。
- **回退方案**：改动全是新增文件与文本 / 测试适配，无数据迁移或外部状态。需回退时（在授权后）对已跟踪文件按路径用 `git restore` 恢复，只删除本次新建的 `skills/uv-workspace-init/`、`tests/test_uv_workspace_init.py` 等；本 Spec 清理前留下的 `stash@{0}: task-4-wip` 保留不 drop，作为历史备份（不得回灌旧内容）。target 上的任何生成物由脚本失败回滚（§6.4）/ 用户自行删除；测试 temp 自动清理。若已提交，则 `git revert <commit>`，不 push。**不 reset --hard、不 force、不动主工作区 / 其它工作树。**
- **依赖与顺序**：脚本与测试只用 Python 标准库；生成项目仅声明本地成员与 uv 原生 `uv_build`，不新增仓库依赖 / 锁 / CI。执行顺序按 §12.1：文档 → 测试先红 → 脚本 → 重构 → 真实 uv 集成 → 仓库同步 → 全门禁 → Leader → QA → PASS 后 ccccc 提交（不 push）。`openspec/` 不存在，无需 openspec。

## 15 未验证项

- 真实联网依赖解析 / Python 版本下载 / 构建后端由远端获取：不默认执行；本机 uv 0.11.3 的集成测试优先离线，若缓存不足只能环境跳过并报告，联网结果不预填为通过。
- 未验证 macOS / Linux 真实运行；本机为 Windows。未验证 CPython 3.11 / 3.12 与超出 `>=3.11` 的其它版本，也未验证高于 `0.11.3` 的 uv 或其它 `uv_build` 版本；需后续环境验证。
- 未验证 `uv publish`、私有仓库发布、多个独立 wheel 在下游干净部署环境的联合安装 / 升级 / 卸载，或版本约束漂移；只验证本机 uv 构建产物的成员内容与交付集合口径。
- 未验证 sdist 内容、wheel 的签名 / 可复现构建、依赖解析冲突或独立虚拟环境方案；这些不在本轮范围。
- 未运行任何 `evals/cases.md` 用例，也不声称人工触发 / 行为通过；evals 仅静态资产与门禁计数更新。

## 16 评审决定（Leader 2026-12-29）

- Leader 评审结论：**通过**。CBSD 主线、纯 uv workspace 机制、方案 A（分成员独立 wheel / 交付集合按项目选构件）、R1–R8 映射（8 行无缺无增号）、六问与白名单/门禁均认可；未发现判据被偷换。无必须修、建议改 0 条（基线行号随同步刷新，属施工前事实校准，不改设计）。
- 风险清单（沿用 §14 并由 QA 复核）：共享 `.venv` 非语言级隔离（普通 `uv sync` 不能作隔离证据）；交付是多 wheel 集合、project wheel 不自包含闭包；`uv_build` 版本区间与 uv 0.11.3 实测绑定；离线缓存不足时集成测试仅环境 skip 且必须明示；文档/计数多入口同步漂移；脚本无并发锁（独占创建 + 失败回滚）；不承诺发布/部署链。
- 评审人 / 日期：Leader / 2026-12-29
- 是否授权开工：**是**（按 §17 决定执行）
- Leader 其它决定：按 §17 三项执行；实现完成后先交 Leader 审核，再送 QA 终验；QA PASS 后 DevOps 用 `[[ccccc]]` 仅 commit、不 push。

## 17 Leader 决定（2026-12-29）

1. **基线前进：同步到最新 master `b77d751`**。实现前在 wt-4 用安全方式快进（分支尚无独有 commit，可 `git merge --ff-only master`；不 force、不 reset、不动主工作区；未提交的 Spec 文件保留）。同步后按 master 实际内容重核并更新本 Spec 的基线、REALITY 与 §8 行号/内容（保留 Task #7 与 Task #2 已并入的新内容；`notes/designs/README.md` 索引加在最新行之后）。
2. **真实 uv 测试的离线 / 跳过口径：接受环境原因 skip**。集成测试优先 `--offline`；本机 uv 0.11.3 + CPython 3.13.12 应实测跑通；仅 uv 缺失、解释器或本机缓存不足等环境原因确实无法运行时 skip 并报告 skipped 数与每项原因，**不得把 skip 写成通过**；不联网安装。若本机离线可用性需确认，先以无副作用只读/临时探测验证，再决定是否 skip。
3. **Spec 入库与索引：同意**。本 Spec 与实现同次提交；`notes/designs/README.md` 索引按最新 master 位置新增一行，状态 `已定稿`，备注记录 R1–R8、实际实现/验收结果由实现与 QA 后补。

## 18 实施记录（DevOps 2026-12-29）

- 已安全同步到 `b77d751`，按 §6–§13 落盘新技能、离线脚本、17 个测试、README / CONTRIBUTING / install-toolchain references / test_verify / evals / 索引；未 commit、未 push。
- 实测结果（实现后）：`tests/test_uv_workspace_init.py` → Ran 17 tests, OK（skipped=0；4 个真实 uv 集成测试用临时目录 + `--offline` 实际通过）；`tests/test_verify.py --force` → Ran 108 tests, OK（skipped=2 慢测，环境跳过 0）；`scripts/validate.py --strict` → 9 技能 0 error 0 warning；change-linter L2 + S → `执行: ruff ✓ | ruff ✓ | complexity ✓ | ty ✓ | bandit ✓`、`verify: 全部通过 (L2 + S)`；`git diff --check` 与新增未跟踪文件字节检查通过（最终复跑结果见交付 / CHANGELOG）。真实 uv 生成物只留在测试 temp 并已清理；工作区缓存已清理。
- 未验证项保持 §15：联网解析 / 远端下载、macOS / Linux、CPython 3.11 / 3.12、更高 uv / `uv_build`、`uv publish` / 下游干净环境联合安装、sdist / 可复现签名；evals 未执行（只补静态条目）。
- QA 终验（独立复核，2026-12-29）：**PASS，0 Blocker / 0 Major / 0 Minor（0 finding）**；关键实测：`tests/test_uv_workspace_init.py` 17 tests OK（skipped=0）、`tests/test_verify.py --force` 108 tests OK（skipped=2 慢测）、`scripts/validate.py --strict` 9 技能 0 error 0 warning、change-linter L2 + S 全通。QA 独立抽查真实 uv 临时环境的 wheel 内容 / 环境闭包通过；未验证范围见 §15 与本机 QA 终验记录（临时路径，不入库）。
