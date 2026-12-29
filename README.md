# coding-skills

个人编码工作流技能集，面向 Claude Code 等支持 Agent Skills 格式的工具，通过 `npx skills add` 分发。

[![skills.sh](https://skills.sh/b/ClericPy/coding-skills)](https://skills.sh/ClericPy/coding-skills)（徽章页由安装遥测触发收录，收录前显示 404 属正常）

## 仓库结构

| 路径 | 作用 | 随技能分发 |
| --- | --- | --- |
| `skills/<name>/` | 技能本体：`SKILL.md` + 可选 `references/`、`scripts/`，平铺一层 | 是 |
| `TEMPLATE-SKILL.md` | 新技能起点，复制为 `skills/<name>/SKILL.md` 再填 frontmatter | 否 |
| `TEMPLATE-AGENTS.md` | 作者在用的全局工程规范成稿，可整份采用 | 否 |
| `TEMPLATE-roles.md` | 六角色模板（作者团队预设，不是跨团队最佳实践；仅无现成结构且只说搭团队时作为兜底；已有团队 / 结构优先并做最小调整、不自动重造；点名开发团队只取 Leader / DevOps / QA）的 core 提示词，由 role-factory 技能的 references 生成（勿手改）；可选补充见该技能的 `references/roles/extended/` | 否 |
| `scripts/validate.py` | 仓库自检：frontmatter、目录层级、引用存在性、README 索引、模板自包含、AGENTS 规则引用、技能清单对账 | 否 |
| `tests/` | 回归测试（`test_verify.py` 脚本行为，`test_uv_workspace_init.py` CBSD / uv workspace 脚手架与集成，`test_install.py` 安装行为） | 否 |
| `evals/` | 离线人工评测：36 条静态用例、手动记录模板与协议；人工按需执行，不是 `validate.py` / `tests/` 自动门禁 | 否 |
| `CONTRIBUTING.md` | 新增/修改技能的硬规则与 frontmatter 字段表 | 否 |
| `CHANGELOG.md` | 按时间倒序的变更记录 | 否 |

## 安装

```bash
npx skills add ClericPy/coding-skills --list                               # 只预览，不安装
npx skills add ClericPy/coding-skills -g -a <agent> -y                    # 全局安装全部技能
npx skills add ClericPy/coding-skills -a <agent> --skill change-linter -y  # 只装一个
```

`<agent>` 是 harness 名（`claude-code` / `codex` / `opencode` 等，全部取值见 `npx skills add --help`）；要装进多个 harness 就重复 `-a`；项目级安装去掉 `-g`。装好后用 `/技能名` 调用，例如 `/ccccc`。

**别用 `--all`**：实测它会把技能散进多个 agent 目录、落点取决于本机检测到哪些 agent，不稳定；要可预测就显式指定 `-a`。**安装落点**有两种：命令式 `-g -a <agent>` 直接落进该 agent 自己的 skills 目录；交互式或多 agent 时实体统一放 `~/.agents/skills/<name>/`，各 agent 目录里放链接（Windows 上是 JUNCTION，无需开发者模式）。两者都是**快照**，不跟随本仓库更新。

## English

A personal coding-workflow skill collection for Claude Code and any tool that reads the Agent Skills format, distributed via `npx skills add` (commands above). Installed copies are snapshots: refresh a skill with `npx skills update <name> -g -y` (a global update of everything is an explicit opt-in, not the default), remove with `npx skills remove <name>`.

## 技能

| 技能 | 用途 | 调用名 | 调用方式 |
| --- | --- | --- | --- |
| [**aaaaa**](./skills/aaaaa/SKILL.md) | 外部专家咨询编排：把卡点、DevOps 与 QA 分歧、待澄清需求、待找资料、困难取舍整理成可直接发给外部专家模型的提示词，要求按「编号｜判定｜依据｜理由」作答，回流后按四类归档；低频，只在用户手动输入 `/aaaaa` 时用 | `/aaaaa` | 仅手动 |
| [**ccccc**](./skills/ccccc/SKILL.md) | 按公司严格规范生成并创建 Git 提交：先取当前用户最近 5 次提交学格式、复用已有 ID 字段、描述 ≤200 字不换行、单次新增 ≤500 行、绝不 push；点名唤醒，DevOps 提交时按角色指令可直接调用 | `/ccccc` | 点名唤醒 |
| [**ppppp**](./skills/ppppp/SKILL.md) | 提示词调制器：从 11 个启发式模板中选一个主模板，必要时少量互补、删去无关段或按真实目标融合，填入占位符；只输出调制后的提示词，不回答原问题 | `/ppppp` | 仅手动 |
| [**yyyyy**](./skills/yyyyy/SKILL.md) | 验收进行中的变更（spec 变更或 openspec change；先判定对象，多个未归档 change 由用户指定）：文档代码对齐、测试全过、闸门检查，通过后只报告可归档（不自动改 / 删 / 归档文件）；归档另由有权限方执行。只做闸门，深审请点名 `[[code-review-expert]]` | `/yyyyy` | 点名唤醒 |
| [**code-review-expert**](./skills/code-review-expert/SKILL.md) | 资深架构师级 Code Review 与文档审验：代码走七维度，提示词文档走文本与提示词判据；按可核查证据门禁只报有证据的确认问题（高风险疑点标待确认），分 Blocker/Major/Minor 三档，只给改法、不动手 | `/code-review-expert` | 点名唤醒 |
| [**change-linter**](./skills/change-linter/SKILL.md) | 改动 Python / Shell 后判定并执行 L1–L4 分级后置校验：L2–L4 默认只跑单一主类型检查器（ty/pyrefly/pyright/mypy），第二工具只在 `--cross-check` 或策略声明时叠加；复杂度默认 8/12 阻断、可经策略或 CLI 配置（放宽须理由）；另可叠加源码安全扫描与依赖漏洞审计两个正交轴，并如实报告工具缺失导致的未校验缺口；仅在 `[[change-linter]]` 点名，或角色指令明确写了按 `[[change-linter]]` 加载时触发 | `/change-linter` | 点名唤醒 |
| [**role-factory**](./skills/role-factory/SKILL.md) | 建 Bot / 改角色指令 / 搭团队时出角色提示词、initialMessage（如 backend 要求）与角色绑定/分步调用清单：作者团队预设且不是跨团队最佳实践；已有团队 / 结构优先并做最小调整（不自动重造六角色），仅无现成结构且只说搭团队时以预设兜底（点名开发团队只给 Leader / DevOps / QA，否则总管 + 助理 + BotBuilder，先建 BB 再由它建其余；原生预设 / AgentTeams 插件无 BB 路径）、通用与项目分组（`name` 通用裸名 `<Role>`、项目副本 `<Role> · <project>`，同角色多实例 `<Role> · <后缀> · <数字>`，旧身 `<Role> · 待下线`；`title` 为 ≤6 汉字职责短句）、分组名与角色名随对话语言翻译、严格命名与退休名、查重、备份旧指令、按项目裁剪；默认不建频道；默认通用，Openbot / DSH Bot（DS Bot）/ DSH 原生预设 / DSH AgentTeams 插件 / Multica / Orca 按 backend 引用（原生预设的 bundle 与 `agent_preset`、AgentTeams 插件的 captain + 成员与团队引用块、Multica 的字段与团队表达、Orca 的 chat 隔离与 SOUL 落点见各自 backend）；各 backend 能力 / 状态 / 未核对见 [references/backends/matrix.md](./skills/role-factory/references/backends/matrix.md)；只出文本，建 Bot 由有权限的调用方做 | `/role-factory` | 可自动触发 |
| [**uv-workspace-init**](./skills/uv-workspace-init/SKILL.md) | 初始化 CBSD 的 Python monorepo：用纯 uv workspace 管理独立 component 构件包与 project 交付组合，显式 workspace source、共享 uv.lock、分成员 wheel；生成项目内 README、AGENTS.md 与 docs/uv-workspace-cbsd.md 规范以便不装技能也能接手；先确认再写、不覆盖、不自动 sync / build / commit；仅手动，仅用户显式 `/uv-workspace-init` 时使用，不自动加载 | `/uv-workspace-init` | 仅手动 |
| [**install-toolchain**](./skills/install-toolchain/SKILL.md) | 按清单批量安装 / 更新 AI 技能、MCP server 与 CLI 工具链：先问绑定哪些 agent，再逐项检查已装项、按类型安装并汇报；仅手动 | `/install-toolchain` | 仅手动 |

**仅手动** = 只能由你在 `/` 菜单里主动调用；**点名唤醒** = `disable-model-invocation: false`，但 `description` 限定为只有消息里出现 `[[技能名]]` 形式的点名（或直接写出全名），或角色指令明确写了按该名加载时才调用，其余情形不主动使用；**可自动触发** = 模型也会在合适时机自己调用。

上面的调用方式图例描述的是 Claude Code 语义：`disable-model-invocation` 与 `argument-hint` 是 Claude Code 扩展字段，其它 harness 不保证识别，可能忽略字段而自动触发技能。有副作用的动作靠真实用户确认、权限或门禁兜底，不把 `description` 或扩展字段当安全边界；分层见 [CONTRIBUTING.md](./CONTRIBUTING.md) 的「可移植性分层」。

## 批量安装工具链（可选）

[`skills/install-toolchain/`](./skills/install-toolchain/) 是一份**手动调用**的安装清单：先问你把技能绑到哪些 agent，再按条目分别用 `npx skills add`（skill 类）、MCP 配置（MCP 类）、包管理器（系统工具类）安装，不会把 skill 装成 MCP。除本仓库 9 个技能外，还覆盖几套常用第三方 skill、MCP server 与 CLI 工具（repomix、chrome-devtools、anysearch、codegraph、agent-browser 等），用不到的条目删掉即可。主文件只留总流程与安全门，条目细则按类放在 [skills](./skills/install-toolchain/references/skills.md)、[mcp](./skills/install-toolchain/references/mcp.md)、[cli-tools](./skills/install-toolchain/references/cli-tools.md)、[sync](./skills/install-toolchain/references/sync.md) 四个参考文件里，处理对应条目（或用户明说本地同步）时才读，避免长文一次加载。

首次使用先单独装它，再在 agent 里调用：

```bash
npx skills add ClericPy/coding-skills --skill install-toolchain -g -a <agent> -y
```

装好后用 `/install-toolchain` 调用。

## 采用同款全局规范（可选）

[`TEMPLATE-AGENTS.md`](./TEMPLATE-AGENTS.md) 是作者在用的全局工程规范（自带可执行检查口径，不依赖外部技能），可整份采用：复制到 harness 的全局指令位置（如 `~/.claude/AGENTS.md` 或项目根 `AGENTS.md`）再按项目裁剪；用作项目级时按 [agents.md](https://agents.md) 标准补构建/测试命令与安全注意事项。**已有配置先对比合并，不要直接覆盖**。

## 更新与卸载

技能是快照式安装，不跟随本仓库更新：

```bash
npx skills remove <技能名>        # 卸载（按提示选作用域）
```

默认**按技能名升级**（先 `npx skills list -g` 核对已装条目与版本，展示技能名 / 版本 / 范围 / 回滚后再执行）：

```bash
npx skills update <技能名> -g -y
```

`npx skills update -g -y`（升级全局全部已安装技能）是明确的**显式可选项、默认不跑**：会改动全部全局已装技能，执行前先展示包名 / 当前版本 / 影响范围 / 回滚方式，并经用户逐项确认。

只想刷新单个技能或 `update` 报失败时，重跑一次 `npx skills add` 即可——幂等覆盖，不会产生重复。

## 依赖工具

`change-linter` 需要 ruff 与 git/uv；类型检查按主检查器策略在 ty / pyrefly / pyright / mypy 中选一个，`--cross-check` 才加第二个；`shellcheck` 存在时自动对 `.sh` 加跑、缺失只提示（`bash -n` 只做语法）；bandit / pip-audit 按 `--security` / `--deps` 轴可选。逐项安装命令见 [references/lint-levels.md](./skills/change-linter/references/lint-levels.md)，工具缺失时的处理见其 SKILL.md「缺失工具的处理」；缺工具时该技能只报告缺口并询问一次，**不会静默安装**。其余 8 个技能不依赖这些工具。

## 离线人工评测（可选）

[`evals/README.md`](./evals/README.md) 给出离线、无费用的人工评测协议；[cases.md](./evals/cases.md) 有固定 36 条用例（9 技能 × 正向 / 负向 / 边界 / 失败或停止），[record-template.md](./evals/record-template.md) 是手动记录模板。由人在现有 harness 里按需逐条执行，填写结果默认留在本地、不入库。不自动调用模型、不联网、不产生费用，也**不是** `validate.py` / `tests/` 的自动门禁。

## 贡献

新增或修改技能前先读 [CONTRIBUTING.md](./CONTRIBUTING.md)，改完必须通过自检与测试：

```bash
uv run --no-project scripts/validate.py     # 结构、frontmatter、README 索引一致性
uv run --no-project tests/test_verify.py    # change-linter 与自检脚本的回归用例
uv run --no-project --python 3.13 tests/test_uv_workspace_init.py  # CBSD / uv workspace 脚手架与真实 uv 集成（离线优先）
uv run --no-project tests/test_install.py   # 安装行为回归（需 npx + 网络，离线自动跳过）
```

`tests/test_uv_workspace_init.py` 测试门禁要求 Python ≥3.13（兼容 3.14），命令已固定 `--python 3.13`，与生成项目的 `requires-python`（≥3.13）一致。

新增技能时在技能表加一行，链接指向 `./skills/` 下该技能目录的 `SKILL.md`（写法见 CONTRIBUTING 第 4 步）——自检靠它核对索引。仓库变更按日记录在 [CHANGELOG.md](./CHANGELOG.md)。

## License

[MIT](./LICENSE)
