状态：已定稿（Leader 2026-12-28 评审通过；含 6 项决定）

# B3 change-linter 工具策略与仓库机械检查（P1-5 / P2-8 / P2-9 / P2-10 + B0 D6 / B2 P2-2）

- 日期：2026-12-28（Asia/Shanghai）
- 档位：B 档（单仓技能脚本 / 文档 / 测试与仓库自检；不改产品运行时）
- 基线：`master` @ `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`（`origin/master` 前 2，未 push）；**19:06 快照时工作区另有 B0 / B1 / B2 已实施但未提交的改动**；起草末尾复核发现工作区仍在被其他批次并发写入（§0.1），实施前必须重新取快照，不以本稿行号为冻结状态。
- 依据：交接文档 §1 / §5.3；评估计划 `C:\Users\lidon\AppData\Local\Temp\skill-library-review-assessment-20261227.md` 的 P1-5 / P2-8 / P2-9 / P2-10 与逐技能建议；B0 Spec（`notes/designs/2026-12-27-b0-agents-selfcontained.md`）D6 / §7；B2 Spec（`notes/designs/2026-12-27-b2-install-boundaries.md`）R3 / §7 决定 3；W63 crossrefs §7。
- 实施时所处基线（2026-12-28 19:44–20:10）：`master` @ `d09b0c77`（ahead 2，未 push），工作区含 B0 / B1 / B2 / B4 未提交改动；B4 已落盘 ppppp / role-factory / matrix / README / CONTRIBUTING / CHANGELOG 改动。B3 只在文本锚点处增量修改本批白名单文件，未回退前批内容。
- 用户已确认的方向：P1-5 部分采纳（类型工具策略）；P2-8 部分采纳（默认黑盒 + 按需只读片段）；P2-9 保留 8/12 默认阻断并增加可配置 / 例外开关；P2-10 文档明确 Shell 检查强度；B0 D6 与 B2 P2-2 的机械检查放在 B3。不在 B3：P2-3 无费用 Evals 归 B6；P2-1 不改名；P1-3 只报告可归档；P1-1 先文档分层、不新增适配文件。
- 本轮性质：Leader 2026-12-28 评审通过并按推荐批准 §11 六项决定；实施按 §8 子批顺序 B3a-1 → B3a-2 → B3b 串行执行，不中途 commit / 送 QA，不 push、不联网、不改全局与已装副本。实施前已重取工作区（含 B4 已落盘改动）并做 B3 前快照；实施记录见 §13。

## 0. 基线（当前工作区实测，不是理论基线）

### 0.1 2026-12-28 19:06 (+08:00) 快照

- `git rev-parse HEAD` = `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`；分支状态 `## master...origin/master [ahead 2]`。
- `git status --short --branch`：32 条路径项 = **27 个已跟踪改动（26 M + 1 D）+ 5 个未跟踪设计稿**；`git diff --stat` = `27 files changed, 166 insertions(+), 152 deletions(-)`。已跟踪改动均来自 B0 / B1 / B2；`git diff --name-only -- scripts tests skills/change-linter` 为空——B3 目标脚本 / 测试尚未被这些批次改过。`skills/change-linter/scripts/verify.py` 实测 1280 行，`tests/test_verify.py` 1231 行，`scripts/validate.py` 770 行。
- 19:06 快照时 `notes/designs/README.md:19-21` 显示 B1、B2、B0 均为「已定稿」且备注「已实施，待统一最终 QA（以 CHANGELOG 为准）；未单独 commit / 未经 QA」。当时三批 Spec 与两份既有未跟踪设计稿均在 `notes/designs/` 未跟踪；B0/B1/B2 无各自已提交 commit。
- 19:06 快照时的既有状态：B0 / B1 / B2 已落地且与 B3 有关的当前状态：`TEMPLATE-AGENTS.md` 93 行 / 22,984 bytes（B0 完整纠偏稿，自包含已清）；role-factory `1.28.2`；code-review-expert `1.4.8`；yyyyy `1.1.3`；install-toolchain `1.7.1`；aaaaa `1.0.1`；ccccc `1.3.1`；change-linter `1.2.1`；ppppp `1.0.2`。B2 的 README 技能总数 8、install-toolchain 第 8 步 8 个名字已落地（见 §2）。
- 当前策略配置 / 声明：受跟踪文件里没有 `pyproject.toml`、`ruff.toml`、`mypy.ini`、`pyrightconfig.json`、`ty.toml`、`pyrefly.toml` 或 `.change-linter.json`。本机只读 `Get-Command` / `--version` 探测到 ruff 0.17.7、ty 1.4.0、pyrefly 1.5.3、pyright 1.1.414、mypy 2.5.0、shellcheck 0.11.0；**这些探测不等于 B3 门禁结果**。B0 记录过其在实施轮得到 `validate.py --strict` 8 技能 0 error / 0 warning、`tests/test_verify.py` Ran 67 tests OK (skipped=3)；本起草轮未复跑，B3 新增用例后须以实施轮实测总数为准。
- 以下为实测 `git status --short --branch` 原文（Git for Windows 对非 ASCII 路径的转义保留；实施前重跑一次）：

```text
## master...origin/master [ahead 2]
 M CHANGELOG.md
 M CONTRIBUTING.md
 M README.md
 M TEMPLATE-AGENTS.md
 M TEMPLATE-SKILL.md
 M TEMPLATE-roles.md
 M notes/designs/README.md
 M skills/aaaaa/SKILL.md
 M skills/ccccc/SKILL.md
 M skills/code-review-expert/SKILL.md
 M skills/code-review-expert/references/dimensions.md
 M skills/code-review-expert/references/prompt-failure-modes.md
 M skills/code-review-expert/references/severity-calibration.md
 M skills/install-toolchain/SKILL.md
 M skills/role-factory/SKILL.md
 M skills/role-factory/TEST.md
 M skills/role-factory/references/flow.md
 D skills/role-factory/references/output-style.md
 M skills/role-factory/references/roles/BotBuilder.md
 M skills/role-factory/references/roles/DevOps.md
 M skills/role-factory/references/roles/Leader.md
 M skills/role-factory/references/roles/QA.md
 M skills/role-factory/references/roles/extended/QA.md
 M "skills/role-factory/references/roles/extended/\346\200\273\347\256\241.md"
 M "skills/role-factory/references/roles/\345\212\251\347\220\206.md"
 M "skills/role-factory/references/roles/\346\200\273\347\256\241.md"
 M skills/yyyyy/SKILL.md
?? notes/designs/2026-12-27-b0-agents-selfcontained.md
?? notes/designs/2026-12-27-b1-skill-review-alignment.md
?? notes/designs/2026-12-27-b2-install-boundaries.md
?? notes/designs/2026-12-27-bug-property-testing.md
?? notes/designs/2026-12-27-template-agents-v2-output-style.md
```

- **起草末尾再复核（19:29–19:30）**：状态确已变动——`git status --short --branch` 多出 `skills/ppppp/SKILL.md`、`skills/ppppp/references/templates.md` 等未提交改动，`skills/role-factory/` 的 SKILL / flow 等也有进一步未提交编辑；实测 role-factory `1.28.3`、ppppp `1.0.3`，`git diff --stat` 变为 `29 files changed, 222 insertions(+), 191 deletions(-)`（全部为其他批次的并发改动，不是本起草轮所写）。`git diff --name-only -- scripts tests skills/change-linter` 此时仍为空。该并发变更（疑似后续批次）显示不能把 19:06 快照当冻结基线；19:31 再看已变为 `30 files changed, 231 insertions(+), 197 deletions(-)`（仍在写入，含 `scripts` / `tests` / `skills/change-linter` 之外的批次改动；目标三目录在 19:31 复核仍无 diff）。**B3 实施必须等仓库写入者全部停下、重新读 `git status` 与目标原文；不得回退或覆盖这些新增改动**。本稿的 REALITY 行号取自 19:06–19:29 可直接核对的当前原文；实施以文本锚点重定位。

### 0.2 与 B0 / B1 / B2 的边界（实施前置，不能省略）

- **B0 已定稿且已实施**：`notes/designs/2026-12-27-b0-agents-selfcontained.md:56` 的 D6、`:109` 的「D6 检查未加」、`:114` 的 B3 待办；B0 §7 明确把「TEMPLATE-AGENTS 无 skill 名 / 无规则引用模式 + 技能数 / 清单核对」放到 B3。B0 当前 `TEMPLATE-AGENTS.md` 为 93 行 / 22,984 bytes，是机械检查 ① 的已定稿基准；B0 不对 `scripts/`、`tests/`（含 `tests/test_verify.py:568` 注释）做检查。
- **B2 已定稿且已实施**：`notes/designs/2026-12-27-b2-install-boundaries.md:63,70` 的 R3 与 `:155` 决定 3 把计数 / 清单机械核对留给 B3；当前 `README.md:40-47,55,89` 与 `skills/install-toolchain/SKILL.md:264` 的一致状态是机械检查 ③ 的起点。B2 的文档措辞 / 行号以后若再改，B3 用文本锚点重定位，不拿旧行号硬套。
- **B1 已定稿且已实施**：CRE 当前 1.4.8 且 `skills/code-review-expert/SKILL.md:27` 写「`validate.py` 只扫 `skills/`，TEMPLATE-AGENTS.md 不在其检查范围」；B3 在 validate 新增机械检查后这句会失真，需同步（§5 R8），版本随之补丁递增。B1 的 CRE 证据门禁 / 维度口径不改。
- **顺序**：B0 / B1 / B2 及起草末尾观察到的其他并发批次先停写并保持在当前工作区；B3 只在全部停写后串行实施。B3 不改 `TEMPLATE-AGENTS.md`、角色 / flow / TEST / `TEMPLATE-roles.md` 内容、`prompt-failure-modes.md`、B1 / B2 已落地的语义；动了这些已改文件时必须逐段保留其改动，不能整文件覆盖或回退。只允许对 `README.md` / `CONTRIBUTING.md` / `CHANGELOG.md` / `CRE SKILL.md` 做本节明确的局部编辑。
- **子批顺序**：B3a-1（P1-5）→ B3a-2（P2-8 / P2-9 / P2-10）→ B3b（机械检查）；B3b 依赖 B0 / B2 最终状态与 B3a 文档最终状态。详见 §8。

## 1. 为什么 / 应然 / 范围

**为什么**：当前 change-linter 把 L2–L4 固定成多类型检查器累加（L2 同时 ty + pyrefly，L3 再加 pyright，L4 再加 mypy --strict），会制造与项目配置无关的噪声并偏离仓库自己的主类型检查器；黑盒规则写死「源码只在跑不动时读」，挡住了维护、审计与安全排疑；复杂度 8/12 硬编码阻断，没有经明确授权的项目级调节 / 例外路径；Shell 只写 `bash -n`，容易被读者误当成完整质量检查；同时 B0 刚清理的 `AGENTS §N` / 外部 skill 名引用与 B2 的技能数清单靠人工核对，缺少回归机械检查（同类跨引用已出现三次）。

**应然**：每个 Python 校验级别按「一个主类型检查器」执行；第二工具只在 `--cross-check` 或项目策略明确要求时叠加；L3/L4 不靠堆工具，以项目范围、项目严格配置、消费者 / 测试证据提升；默认黑盒不禁止按需读相关片段；复杂度默认维持 8/12 阻断，任何仅报告 / 放宽必须显式且有理由，并在报告中透明呈现；Shell 文档说清 `bash -n` 只是语法、`shellcheck` 是可选项；仓库自检机械地守住 B0/B2 已清理的模板自包含、活跃文档不反向引 AGENTS 规则、技能数量清单一致；所有既有 CLI 入口、输出头、退出码语义与缺工具降级规则不破坏。

**范围（做）**：仅 §8 白名单内的 change-linter 脚本 / 测试 / 技能文档（SKILL、lint-levels、TEST）、`CONTRIBUTING.md` / `README.md` 必要处、`scripts/validate.py` 与 `tests/test_verify.py` 新增校验及测试、CRE SKILL 的 `validate` 覆盖说明、`CHANGELOG.md`、`notes/designs` 索引与落盘 Spec。
**范围（不做）**：不动 B0 / B1 / B2 已落地行为；不新增依赖 / 平台 / routine / CI 或外部服务；不改全局配置、已装技能副本、DS Bot、Vikunja；不改门禁默认阈值 / 超时 / worker 数 / CI；不删测试或改用例换绿；不做 B6 Evals；不改名；不改其他技能（CRE 仅一句覆盖面说明 + 版本）；不 commit / push。

## 2. 现状 REALITY（当前工作区 file:line）

| 项 | REALITY | 应然 / 影响 |
| --- | --- | --- |
| P1-5 类型工具堆叠 | `skills/change-linter/SKILL.md:48-50`（L2 = L1 + ty + pyrefly、L3 + pyright、L4 + mypy --strict）；`references/lint-levels.md:10-12,31-39`；`scripts/verify.py:60-65` 的 `LEVEL_TOOLS` 为累计表，`:445-480` 的 `_build_type_checks` 逐个构造，`:472-478` 的 mypy 固定 `--strict`；`:1010-1046` CLI 无主工具 / 交叉检查 / 配置参数；`:1263-1276` 对所有 `LEVEL_TOOLS` 探测并把缺失都记为降级 | 按仓库主工具只跑一个；`ty/pyrefly/pyright/mypy` 不能再被级别自动叠加；需要声明 / 识别与可观察的来源 |
| P1-5 项目配置 | 根目录没有 `pyproject.toml` / `pyrightconfig.json` / `mypy.ini` / `ty.toml` / `pyrefly.toml`（`git ls-files` 实测）；`verify.py:380-420` 只有 ruff 配置根探测；`tests/test_verify.py:334-371` 的 `test_project_scope_catches_downstream_breakage` 假设 L3 扫 pyrefly，`:340-345` 只在缺 pyrefly 时跳过；`:439-446` 的 `test_missing_type_checker_never_reports_full_pass` 只在缺 ty 时测，且在缺 ty 有 pyrefly 的机器上会把旧 L2 行为测歪 | 需要明确「CLI > 项目策略 > 能唯一识别的主检查器 > 可用性回退」的确定规则并补每个 level 的测试；不能用全重装或默认 ty 假装缺工具已通过 |
| P2-8 黑盒禁令 | `skills/change-linter/SKILL.md:19`「不要读源码（约 1400 行）…只有跑不动 / 报错看不懂才读片段」；`CONTRIBUTING.md:76`「脚本可以只执行、不读源码」、`:84`「源码只在它跑不动时读」；无审计 / 安全疑点 / 脚本自身改动例外；`SKILL.md:112` 全文 112 行、`verify.py` 当前 1280 行 | 改为默认黑盒、触发时只读相关函数 / 片段，仍不整份通读；保留上下文成本与 `--help` 优先 |
| P2-9 复杂度 | `skills/change-linter/SKILL.md:39,47`；`references/lint-levels.md:42-54`；`verify.py:9-10,138-142`（常量 8/12）、`:552-573`（ruff 固定阈值）、`:721-770`（二次分类 / 裁决）；`:1010-1046` 无报告 / 阈值 / 例外参数；`tests/test_verify.py:459-484` 三个默认阻断用例；当前报告通过时只有三段计数，没有策略 / 理由字段 | 默认阻断保持；加配置 / CLI / 仅报告 / 函数级例外且必须记录理由；输出明示模式、阈值与默认阻断原因 |
| P2-10 Shell | `references/lint-levels.md:9`（L1 Bash `bash -n`）、`:29`、`:112`（shellcheck 存在才跑、缺失仅提示）；`verify.py:483-494` 已实现 shellcheck 存在则加跑，`:1114-1117` 已打印缺失提示；`SKILL.md:47` 只列 `bash -n`；`tests/test_verify.py:423-437` 存在 shellcheck 时验证失败被抓；`README.md:89` 只总列可选工具 | 代码默认判定已正确，不需改判定；文档要明确语法 ≠ 质量、Shell 重仓在项目 CI 启用 ShellCheck、不新增依赖 |
| B0 D6 机械检查 | `TEMPLATE-AGENTS.md` 93 行已自包含（`:3,34,50` 无 skill 名）；活跃 `skills/**/*.md` 与 `TEMPLATE-roles.md` 当前无 `AGENTS §N` / `TEMPLATE-AGENTS.md…§N` / `references/output-style` 命中；`scripts/validate.py:525-554,603-673` 仅查 payload、TEST 编号、角色模板同源、README 索引，无引用 / 自包含检查；`tests/test_verify.py:568` 仍留一条 B0 未改的注释 `AGENTS §3`；`tests/test_verify.py:775-783` 的 `copy_repo_inputs` 未复制 `TEMPLATE-AGENTS.md` | 新增最小机械检查与回归测试；白名单只按 D1 保留工作区 AGENTS.md 指针 / 操作审查对象，不做全文件跳过；精确处理工具名与内部 § 自指 |
| B2 P2-2 机械核对 | `README.md:40-47` 8 行技能表；`:55`「除本仓库 8 个技能外」；`:89`「其余 7 个技能不依赖这些工具」（正确派生，不应被宽泛 `7 个` 误伤）；`skills/install-toolchain/SKILL.md:264`「含 8 个技能：`aaaaa`…`install-toolchain`」；`scripts/validate.py:649-673` 的 `check_readme_index` 已双向核对 README 链接与磁盘技能，但无总数句 / 第 8 步清单核对；B2 决定 3 延后 | 新增数量和清单（8 个名字集合）核对；复用既有 README 索引检查，不重复造；测试防止 7↔8 与漏 `aaaaa` 回归 |
| 文档覆盖面 | `skills/code-review-expert/SKILL.md:27` 说「`validate.py` 只扫 `skills/`，TEMPLATE-AGENTS.md 不在其检查范围」；`CONTRIBUTING.md:114` 逐项列 validate 覆盖但无新检查；`README.md:15` 结构表只写 frontmatter / 目录 / 引用 / README 索引 | 新增 validate 检查后须同步这三句；CRE 仅文档澄清，补丁版本递增 |

## 3. 备选方案与推荐

| 主题 | 备选方案 | 取舍 | 推荐 |
| --- | --- | --- | --- |
| 类型工具策略（P1-5） | **A. 单一主检查器 + 显式交叉检查**：L2–L4 都只跑一个主工具；`--cross-check` 或项目配置才加第二工具；L3/L4 用现有 `--project-scope`、项目严格配置、mypy 主工具 L4 `--strict` 与测试提升；**不自动改 scope** | 改动集中在选择与构造；现有 `--project-scope`、级别输出头、退出码、缺工具降级保持；多工具需求显式声明，噪声可预期 | **推荐**（最小兼容，符合「L3/L4 不机械堆工具」） |
| 同上 | B. A 再把 L3/L4 默认自动扩大到项目范围，并自动强迫所有主工具严格模式 | 覆盖面更强，但 L3/L4 同一条旧命令会突然扫存量、需要新 flag 退出，且 ty/pyright/pyrefly 的严格开关不统一，需要更多工具专属验证；超出「兼容」 | 不纳入本轮；如 Leader 要求，须单列行为变化并另改测试后批准 |
| 同上 | C. 保留旧堆叠，只加 `--skip-type-tools` / `--type-checker` 跳过 | 改动小但默认仍堆叠，违背 P1-5 的方向，及默认包内变更仍多处报错 | 否 |
| 复杂度策略（P2-9） | **A. 保留默认 8/12 阻断；项目 JSON 策略 + CLI 覆盖；`--complexity-report-only` / `--complexity-block`；放宽须非空理由；按文件+函数精确例外（须理由）** | 默认零变化；每项放宽可见、可回滚、可审核；多一个可选策略文件与解析校验 | **推荐**（符合用户已确认「保留默认阻断 + 可配置 / 例外」） |
| 同上 | B. 默认仅报告，项目显式开启阻断 | 报告不拦，违背用户已拍板口径，会让旧门禁静默放松 | 否 |
| 同上 | C. 只做 CLI 临时开关，不做仓库级持久配置 | 无需新增策略约定，但每次执行都要记住 flag，团队 CI 无法固定策略，例外难记录 | 否（留作仅临时覆盖的补充） |
| 配置载体 | **独立可选 `.change-linter.json`（JSON）** vs `pyproject.toml` 的 `[tool.change-linter]` vs 仅 CLI | JSON 复用现有 `json` 标准库，无 TOML 解析 / Python 版本门槛，schema 简单、缺失即无影响；pyproject 更符合 Python 习惯但要 TOML 读取与跨版本处理；仅 CLI 不可持久 | **独立 JSON 推荐**，需 Leader 确认这一约定 |
| 机械检查落点 | **A. `scripts/validate.py` 三个纯读检查 + `tests/test_verify.py` 回归** | validate 是仓库门禁主入口，贡献者 / CI 跑 validate 即拦住；测试验证误报 / 漏报；需同步 CRE / CONTRIBUTING 覆盖面说明 | **推荐** |
| 同上 | B. 只放 `tests/test_verify.py`，不改 validate | 不动 CRE 覆盖率句子，但 `validate.py` 单独跑看不到、发现更晚 | 否（仅作范围受限退路） |
| 同上 | C. 全局宽 grep / 文件级 whitelist | 仅需一行 grep，但会误杀 D1 允许的指针或漏报变体，白名单过宽会假绿 | 否 |
| P2-8 / P2-10 | **A. 仅文档口径调整** vs B. 改脚本强制 shellcheck / 加审计模式实现 | 现状代码已按「shellcheck 存在才跑」实现；文档修正足够且不增依赖 / 不改默认；审计读取是模型选择，不是新代码功能 | **A 推荐**（脚本相关测试为辅助，不改判定） |

## 4. R 判据与映射表

| 判据 | 本方案如何满足 | 验证手段 |
| --- | --- | --- |
| **R1 主类型检查器选择**：L2–L4 能识别 / 声明唯一主检查器；没有声明按明确规则选一个；声明的主工具缺失不得静默换成其他工具 | `.change-linter.json` 的 `type_checker` 与 `--type-checker` 优先；唯一项目配置标记其次；否则按 `ty > pyrefly > pyright > mypy` 的可用性顺序选第一个；声明缺失 → 该级降级退 1，不换工具 | 单元测选择表 / 来源标签；缺主工具降级用例；`--probe` 仍列全工具不误报缺口 |
| **R2 P1-5 去堆叠**：L2 默认只跑主工具；第二工具仅在 `--cross-check` 或项目 `cross_check` 时跑；L3/L4 不再自动加 pyright / mypy，通过 `--project-scope`、严格配置、消费者 / 测试证据提升 | `LEVEL_TOOLS` 累计表改为级别门控（仅 L2–L4 有类型检查）；`_needed_tools` 仅收已选主工具 + 显式 cross_check；L3/L4 仍以 `--project-scope` 显式扩围；mypy 在 L4 且被选为类型检查时沿用 `--strict`；其他主工具的严格度归项目配置并在报告注明 | 三 level 单工具断言；`--cross-check` 出现第二工具；原 `test_project_scope_catches_downstream_breakage` 改为不依赖 pyrefly 且验证 opt-in 语义；mypy L4 `--strict` 断言；旧 CLI 参数 / 输出头 / 退出码回归 |
| **R3 策略配置与失败边界**：配置和 CLI 覆盖有单一优先级，无隐含放宽；错误输入响亮失败，不破坏默认 / 降级 | 一个共享 schema 与 precedence；校验未知键、值域、类型、冲突；错误在工具栏执行前退 1「未校验」；执行失败 / 已声明缺失不冒充通过；报告打印策略路径 / 类型来源 / 是否交叉 / 复杂度模式 | 配置优先 / CLI 覆盖 / 坏 JSON / 缺 reason / 冲突用例；`validate --strict` 无常驻配置仍通过当前仓库 |
| **R4 P2-9 复杂度门禁**：默认 8/12 阻断不变；新增可配置 / CLI / 仅报告与函数级例外；报告说明默认阻断原因、生效阈值、模式、理由；不静默放松 | `complexity` 默认 constants 不改；`--complexity-report-only` / `--complexity-block`、limits、reason 与 JSON 策略；放宽 / 仅报告须非空理由；函数级例外精确 path+function+reason，不匹配只告警；report-only 只把已解析的 C901 命中记为 advisory（非阻断），ruff 自身错仍失败；报告头 / 明细 / verdict 明示 | 原 3 个复杂度阻断用例保持；新增 report-only、理由缺失、阈值、配置、例外命中 / 不命中 / 过期告警 / 不掩错用例；检查输出含默认阻断说明 |
| **R5 P2-8 黑盒口径**：默认黑盒；故障 / 异常 / 审计 / 安全疑点 / 脚本自身改动时只读相关函数片段；仍不整份通读；保留上下文成本意识 | 只改 SKILL.md:19、CONTRIBUTING.md:76,84 文字；明确触发条件与「不约束必要维护 / 审计」 | 文本断言 / grep 同义句；不新增脚本行为；保持 `--help` 优先 |
| **R6 P2-10 Shell 口径**：`bash -n` 只语法；`shellcheck` 可选增强（存在则跑、缺失仅提示）；Shell 重仓在项目门禁 / CI 明确启用；不新增依赖、不改默认判定 | SKILL / lint-levels / README 写清现有行为与边界；不改 verify shell 分支；不把 shellcheck 变必需 | 原 `test_shellcheck_runs_when_available` 不改仍验证现状；文档关键词 / 无语义回归；现有缺失提示保持 |
| **R7 机械检查 ①**：`TEMPLATE-AGENTS.md` 不含外部 skill 名 / 规则引用（以 B0 定稿 93 行为准）；工具 / 命令名 / 允许的 AGENTS.md 对象不误杀 | validate 扫描整份模板：动态 active skill 名整词、失效 `references/output-style` / `output-style.md`、「按需读 Skill」；不宽禁 `skill(s)`；允许内部 § 自指、`npx skills add/update`、`install_local_skill`、`~/.agents/skills/**`、`AGENTS.md` 约定对象 | 临时副本注入每条禁令须退 1 并指路径 / 词；保留基线的工具名 / 内部 § / AGENTS.md 对象通过；`test_repository_passes_strict` 对最终 B0 文件全绿 |
| **R8 机械检查 ②**：活跃 skill / 角色 / flow / TEST / TEMPLATE-roles 不含 `AGENTS §N` / `TEMPLATE-AGENTS.md…§N` 规则引用；白名单只为 D1 允许的交付指针 / 操作审查对象 | validate 精确正则扫 `skills/**/*.md` + `TEMPLATE-roles.md`；命中报错；无全文件 whitelist；不匹配裸 `AGENTS.md` 交付指针、文档审查对象、`TEMPLATE-AGENTS.md` 模板操作；另防 `references/output-style` 回归 | 注入 AGENTS §N / TEMPLATE-AGENTS.md §N / output-style 到 SKILL、flow、role、TEST、生成物须失败；最终仓库无命中；对现有 D1 行通过；CRE 覆盖说明同步 |
| **R9 机械检查 ③**：README 技能表 ↔ skills 目录 ↔ install-toolchain 第 8 步名单 ↔ README「除本仓库 N 个技能外」N 一致 | 复用 `check_readme_index` 双向索引；新增读 README 总数句（恰一处，数字 = 有效 skills 数）与解析 install-toolchain 第 8 步「含 N 个技能：…」的声明数、名字集合等于磁盘技能名集合；只在指定句取数，不把「其余 7 个」当总数 | 测 8↔7、漏 aaaaa、count 数字 / 名字集合 / 重复 / 5 个边界；现有 copy fixture 更新；仓库基线 8 个名字通过 |
| **R10 范围、版本、文档、兼容**：仅白名单；版本、CHANGELOG、README 索引 / Spec 落盘按仓规；保留 B0 / B1 / B2；不新增依赖 / CI / 平台 | 冻结 B0/B1/B2 后串行；子批控制行数；change-linter 1.2.1 → 1.3.0；CRE 1.4.8 → 1.4.9；不手改历史条目；Spec 落盘与索引；只改必要行 | `git diff --name-only` / `--numstat` 与预实施快照对照；旧行 / 哈希抽查 B0/B1/B2 保留；版本 / 索引 / CHANGELOG 审验；无新增依赖清单 |
| **R11 验证门禁**：全部门禁按实施轮实际执行，证据入交付块，失败 / 跳过如实归因 | §9 全部命令；不跑联网 / 不静默跳过 / 不删断言；工具缺失记缺口不算通过 | validate --strict；test_verify 退出码 / 计数；change-linter L4；git diff --check；范围核对 |

## 5. 文件级旧文→新文 / 接口设计

### R1–R3：类型工具策略、配置与命令行接口

**外部接口（新增，不动旧参数）**

| 接口 | 规格 |
| --- | --- |
| `--type-checker {ty,pyrefly,pyright,mypy}` | 本次运行显式主检查器；优先级最高；缺工具按主工具降级，不换其他工具。 |
| `--cross-check TOOL`（可重复） | 仅 L2–L4；显式指定额外类型检查器；每指定一个都必须真实执行，缺失降级退 1；与主工具重名 / 重复报配置错误。L1 上使用该 CLI 开关退 1 并说明 L1 不做类型检查；项目配置的 cross_check 在 L1 不生效（不执行类型检查）。 |
| `--config PATH` | 显式读取 JSON 策略（相对 cwd）；优先级覆盖自动发现；无则自动找 `.change-linter.json`。 |
| `.change-linter.json`（可选，不新增于本仓） | 首个字段 schema：`type_checker`（四选一字符串，可选）、`cross_check`（四选一字符串数组，可选，去重，不得等于解析出的主工具）。汇总 precedence 见下；未知顶层键 / 错类型 → 配置错误退 1。 |

**主工具解析（优先级从高到低）**

1. CLI `--type-checker`。
2. 策略文件 `type_checker`（`--config` 或自动发现）。
3. 项目类型检查器配置声明：从 cwd 向上，找不到再用 `--files` 的首个目标父目录向上（与 ruff 配置根探测同思路）；取最近的含声明目录。可识别的标记：
   - ty：`ty.toml` 文件，或 `pyproject.toml` 中 `[tool.ty]` / `[tool.ty.*]` 段；
   - pyrefly：`pyrefly.toml`，或 `pyproject.toml` 中 `[tool.pyrefly]`；
   - pyright：`pyrightconfig.json`，或 `pyproject.toml` 中 `[tool.pyright]`；
   - mypy：`mypy.ini` / `.mypy.ini`；`setup.cfg` 的 `[mypy]` 段；`pyproject.toml` 中 `[tool.mypy]`。
   仅按「存在的文件 / 真正的 section 标题」识别，不把注释 / 字符串里的字样当声明。**同一最近目录若出现 ≥2 种不同工具声明且无第 1/2 层声明，直接报冲突并退 1（列出标记与解决办法：`--type-checker` / 策略文件），不静默选第一个。** 只出现一种则它是主检查器；同一种的多个标记（如 `ty.toml` + `[tool.ty]`）不算冲突。
4. 无声明：按固定可用性顺序 `ty → pyrefly → pyright → mypy`，选本机安装中的第一个；报告标「未声明，按可用性回退」；四个都未安装时选名义 `ty` 并把这一个记缺失 / 降级退 1（不写全部通过）。
   声明的主工具缺失时**不回退**；仅自动回退阶段可以用可用性顺序选择。

**L1–L4 映射（旧 → 新）**

| Level | 旧 | 新 |
| --- | --- | --- |
| L1 | ruff + ruff format + complexity + Bash `bash -n` | **不变**（ruff 缺仍硬失败 + py_compile 底线；复杂度默认 8/12 阻断） |
| L2 | L1 + ty + pyrefly | L1 + **唯一主类型检查器**（变更文件）；必要时 `--project-scope`；只有显式 / 项目 cross_check 才跑第二个类型工具 |
| L3 | L1 + L2 + pyright | L1 + **唯一主类型检查器**；不自动加工具；涉及跨模块 / 公共接口时用现有 `--project-scope` 做消费者检查，加项目严格配置与测试证据；不自动扩大 scope |
| L4 | L1 + L2 + L3 + mypy --strict | L1 + **唯一主类型检查器**；若被选中的是 mypy 且为 L4，沿用 `--strict`；其他主工具的严格度由项目自身配置负责（报告注明「严格度由项目配置」）；不自动堆工具 / 不自动扩大 scope |

- `--project-scope` 语义不变：仍是 L2–L4 显式开启；类型检查目标从改动文件变为整个项目目录；ruff / bash 仍只改改动文件；只对已选主工具与 cross_check 生效；`--fast`、缓存隔离、超时、并发、退出码 0/1 语义保持。
- `--probe` 输出保持原样（列出全部工具，不因策略筛选）；`--install-missing` 仅在用户明确同意后安装「本次 needed」缺失工具（主工具 + 显式 cross_check + 原先 ruff / bash / 两轴规则不变），不静默安装。
- 缺工具规则保持：ruff 缺失硬失败 + py_compile 兜底；被选中的类型工具缺失 → 该级降级标注「未真正执行」，退 1；**未被选中的工具即使未安装也不构成该级缺口**（旧代码把所有 LEVEL_TOOLS 当缺失，新代码只报 selected）。
- 报告 / 输出：`后置校验 Lx` 头、`+ S + D` 轴标记、`verify:` 开头、退出码规则不变；新增模式行说明 `类型主检查器: <tool>（来源：--type-checker / 策略文件 / 项目配置 <marker> / 可用性回退）` 与 `交叉检查: <list，来源>（无则省略）`。`执行:` 行显示实际执行的工具（通常一个类型工具；显式 cross_check 才多出）。更新 SKILL.md 旧示例：L2 通过示例改为 `执行: ruff ✓ | ruff ✓ | complexity ✓ | ty ✓`；缺口示例以「策略声明主工具 ty 缺失」为例；去掉旧并列 `ty ✓ | pyrefly ✓` 的暗示（cross_check 场景另写）。
- 内部接口设计（不要求逐字实现名）：用一个小的只读策略结果（建议 `Policy` / `TypePlan` / `ComplexityPolicy` 数据类）先解析、验证，再传给需要它的纯构造函数；`_needed_tools` 改为只返回本次已选工具，`_build_type_checks` 按 `TypePlan` 构造，`mypy` 的 `--strict` 只有 L4 且 mypy 被选中时追加（`--cache-dir` 等隔离参数保持）；`_resolve_missing` / 报告主轴只消费已选清单。配置读取用现有 `json` + `pathlib`，不新增第三方包 / TOML 解析器，不改 Python 版本门槛。策略读失败 / 冲突在调用工具前处理，输出「策略配置无效 / 冲突…」并退 1，不得静默用默认值。

### R4：复杂度政策、例外与报告接口

**默认不变**：`COMPLEXITY_NEW_LIMIT = 8`、`COMPLEXITY_LEGACY_LIMIT = 12`，继续随 ruff 运行（L1 起，Python 改动），继续按 `git diff -U0 HEAD` 区分新代码 / 存量，没有 diff 时按存量 12；默认 8/12 阻断、旧三段文案 `新代码超限（>8）N 处` / `存量超限（>12）N 处` / `存量容忍（8~12）N 处` 必须保留以兼容旧测试。**默认阻断的理由写入报告**：报告模式行说明「默认沿用既有 8/12 门禁，不静默放松；放宽必须显式配置 / 开关并写明理由」。

**策略 schema（与 §5 R1–R3 共用同一个可选 `.change-linter.json`）**

```json
{
  "type_checker": "ty",
  "cross_check": ["pyrefly"],
  "complexity": {
    "mode": "block",
    "new_limit": 8,
    "legacy_limit": 12,
    "reason": "保留既有门禁",
    "exemptions": [
      {
        "file": "src/state_machine.py",
        "function": "dispatch",
        "reason": "集中状态分派，拆分后状态跳转更不可见"
      }
    ]
  }
}
```

- `complexity.mode`: `"block"`（默认）或 `"report-only"`；`new_limit` / `legacy_limit`: 正整数、且 `new_limit <= legacy_limit`（Python `bool` 不算整数；0、负数、超范围 / 错误类型即退 1）；缺省为 8 / 12。`reason`: 放宽时必填非空字符串。`exemptions`: 可省略 / 空数组；每项严格为 `{file, function, reason}` 三个非空字符串，未知键报错；`file` 是相对策略文件所在目录的规范化 POSIX 路径，`function` 是 ruff C901 concise 输出中的函数名，`reason` 必填；不做 glob / 目录 / 正则豁免。
- **放宽判据**：有效 `mode == report-only`，或有效 `new_limit > 8`，或有效 `legacy_limit > 12`。满足任一条件必须存在有效非空 `reason`（CLI `--complexity-reason` 优先于配置 `reason`）；否则在跑工具前报「放宽复杂度门禁必须写明理由」并退 1。收紧阈值不要求理由。`exemptions` 每项本身必须带理由。
- **CLI**（新增）：`--complexity-report-only` 与 `--complexity-block` 互斥，覆盖策略 `mode`；`--complexity-new-limit N`、`--complexity-legacy-limit N` 分别覆盖阈值；`--complexity-reason TEXT` 提供 / 覆盖理由。优先级：CLI 模式 / 阈值 / 理由 > 策略文件 > 默认阻断 8/12。CLI 只覆盖给出的字段。
- **匹配与例外**：扩展 C901 解析保留函数名（与 path / line / value 一同记录）；分类前把 finding 的路径按与现有改动区间同一基准解析为规范绝对路径比较；匹配 `(file, function)` 的 finding 归入「已豁免」，不算超限 / 不算失败（豁免也显示理由）；同一 finding 不由多个例外重复计；不匹配任何 finding 的例外在报告里告警「豁免未命中（可能是改名 / 已清理）」，不用它伪造失败。例外只影响 complexity 的 C901 命中，绝不能吞掉 ruff 其它规则错误、ruff 运行错误或缺失工具。
- **仅报告**：只对「已成功解析出的 C901 命中」改为 advisory；报告头 / 模式行 / `--- complexity（仅报告，不阻断） ---` 明细 / `verify:` 行都明示；当其它检查全过但有 advisory 命中时，报告用「通过 — 复杂度仅报告（N 处超限未阻断）」，**不写「全部通过」**，退出码 0；ruff 自身异常 / 缺失、其它规则失败仍按原退出码 1 处理；无 advisory 时维持原「全部通过」文案。
- 报告新增：模式与生效阈值（旧 8/12 默认出「默认阻断 → 新 >8 / 存量 >12」+ 理由提示；放宽出实际阈值 + 理由，如「仅报告（不阻断）；理由：…」；阈值比默认更严格时写实际阈值）。更新 `_build_complexity_check`（读取 policy.new_limit 传给 ruff，不改 `--select C901` / concise / 缓存规则）、`_classify_complexity` / `_render_complexity` / `_finalize_complexity` 及 `CheckOutcome`（仅对 C901 findings 的 advisory 状态）；不改现有 ruff 风格检查、diff 区间与存量容忍口径。

### R5：P2-8 黑盒口径（逐文件旧文→新文）

- `skills/change-linter/SKILL.md:19`
  - 旧：「**脚本当黑盒**：先跑 `--help` 看用法，**不要读 `scripts/verify.py` 的源码**（约 1400 行，读进来就占满了上下文）；只有它跑不动、或报错看不懂时才去读对应片段。」
  - 新：「**脚本默认黑盒**：先跑 `--help` 看用法，**不要整份通读** `scripts/verify.py`（上千行，整份读入会占满上下文）。只有故障 / 异常结果、行为不透明需要定位、审计、安全疑点，或正在修改脚本本身时，才按目标只读相关函数 / 片段，仍不要通读全文；黑盒约定只限制上下文加载方式，不禁止必要的维护与安全审计。」
- `CONTRIBUTING.md:76`（第三层表格的约束格）：旧「长度不设限；脚本可以只执行、不读源码」→ 新「长度不设限；脚本默认黑盒，仅在故障 / 异常 / 审计 / 安全疑点 / 改脚本时读相关片段」。
- `CONTRIBUTING.md:84`：旧「**脚本当黑盒**：SKILL.md 里必须写明「先跑 `--help`，源码只在它跑不动时读」…整份读进上下文就为了跑一条命令，是纯浪费。」→ 新「**脚本默认黑盒**：SKILL.md 里必须写明「先跑 `--help`，默认不读源码；故障、异常、审计、安全疑点或改脚本自身时只按需读相关函数片段，不整份通读」。自带脚本常上千行（`change-linter` 的 `verify.py` 约 <实施后实测值或「上千」> 行），整份读入只为跑一条命令是浪费；但维护 / 审计可按片段取证。」（数字用实施后实测值或取消精确数，避免再漂移。）
- 无 `.py` 行为变更；不新增审计功能 / 依赖。

### R6：P2-10 Shell 检查强度（逐文件旧文→新文）

- `skills/change-linter/SKILL.md:47` 的 L1 表格 Bash 格：`Bash 为 bash -n` → `Bash 为 bash -n（只查语法，不代表质量；shellcheck 存在则加跑，缺失仅提示）`；在级别表下方 / 流程中补一句：`Shell 默认：bash -n 只检查语法，不等于 Shell 质量通过。shellcheck 是可增强项：本机存在则对 .sh 加跑（发现即失败），缺失只提示、不影响通过与否、不自动安装；Shell 重的仓库应在自己的门禁 / CI 明确启用 ShellCheck（版本固定、退出码门禁），本技能不把它设为必需依赖。`
- `references/lint-levels.md:9` 的 L1 备注：加「仅语法」；`:29` 注释 `bash -n <SH_FILES>   # 仅语法检查`；`:112` 的 shellcheck 行保留现有「存在则加跑；缺失仅提示、不影响通过；不自动安装」，补「仅语法 ≠ 质量；Shell 重仓在项目 CI 启用 ShellCheck；补装命令示例保持」。可在「用法」附近加 2–3 行「Shell 检查强度」说明，不改变命令。
- `README.md:89` 依赖工具段：改为「`change-linter` 需要 ruff 与 git/uv；类型检查按主检查器策略在 ty / pyrefly / pyright / mypy 中选一个，`--cross-check` 才加第二个；`shellcheck` 存在时自动加跑、缺失只提示（bash -n 只做语法）；bandit / pip-audit 按 `--security` / `--deps` 轴可选。逐项命令见…；不静默安装。其余 7 个技能不依赖这些工具。」（保留 7 = 8 − change-linter 的既有正确表述。）
- `verify.py` 483-494 / 1114-1117 的现有 shellcheck 默认行为不动；`tests/test_verify.py:423-437` 保持；不新增 shellcheck 必装要求 / 测试网络。

### R7–R9：`scripts/validate.py` 新增机械检查（函数级接口）

新增为**纯读取的函数**，全部返回 `Problem(ERROR, …)`，在 `main()` 的现有检查后调用；不改 CLI 参数、默认 warning / `--strict` 语义、行尾修复或任何旧检查：

| 函数（名称可局部调整） | 输入 / 判定 | 允许 / 误报边界 |
| --- | --- | --- |
| `check_template_self_contained(repo_root, skills)` | 读 `TEMPLATE-AGENTS.md`（缺失报 ERROR）；由 `skills` 取活跃技能目录名集合，按整词检查模板不得出现任一活跃 skill 名；拒绝 `references/output-style` / `output-style.md` 与「按需读 Skill」等失效引用；一条命中一个 ERROR 并给行号 / 词 | 不宽禁 `skill` / `skills` / `Skill` 字样或命令名；允许内部 `§N` 自指（如 `§4/§5/§6`）、`AGENTS.md` 约定对象、`npx skills add/update`、`install_local_skill`、`~/.agents/skills/**`；不误杀工具 / 命令名 |
| `check_agent_rule_references(repo_root)` | 扫 `skills/**/*.md`（全部活跃 SKILL / references / TEST）与根 `TEMPLATE-roles.md`；对每一行匹配 `AGENTS(?:\.md)?\s*§\s*\d+(?:\.\d+)?` 与 `TEMPLATE-AGENTS\.md[^\n]*§\s*\d+(?:\.\d+)?`；另查失效 `references/output-style` 回归；每条命中报 file:line | **不做文件级白名单**；只按规则引用语义匹配。裸工作区 `AGENTS.md` 交付指针、`TEMPLATE-AGENTS.md` 模板 / 审查对象说明（后无 `§N`）、role-factory 的 `完整规则见工作区 AGENTS.md`、install-toolchain 同步操作、CRE 文档类型枚举均放行；不扫描历史 `CHANGELOG.md` / `notes/**` 或测试注释 |
| `check_skill_inventory(repo_root, skills)` | 1) README 恰有一处 `除本仓库\s*(\d+)\s*个技能外`，数字 == `len(skills)`；2) 解析 `skills/install-toolchain/SKILL.md` 的 `## 第 8 步` 段（到下一个二级 `## ` 标题前）中唯一 `含\s*(\d+)\s*个技能[：:]([^。\n]+)`：声明数字 == 提取的反引号技能名集合大小 == `len(skills)`，名字集合 == 磁盘技能名集合，报缺失 / 多余；无法解析（缺 section / 缺句 / 多个 / 非数字）报 ERROR | README 表 ↔ 磁盘仍复用 `check_readme_index:649-673`（已有双向检查，不重造）；不宽泛匹配所有「N 个技能」/「7 个技能」（`README:89`「其余 7 个」是正确派生，不能误抓）；install 段内其他命令 / 提示行不参与名单；名字用动态集合，不硬编码 8 仅报漂移 |

- `scripts/validate.py` 顶部加必要常量（模板名 / 安装 skill 路径 / 三个正则）；不改旧常量与 check 函数。`main()` 在 `check_test_numbering` 后调用三函数（顺序可保持上述），使 `validate.py --strict` 对违反者退 1、普通模式 ERROR 仍退 1。
- `tests/test_verify.py` 的 `copy_repo_inputs`（当前 `:775-783`）要补复制 `TEMPLATE-AGENTS.md`，否则所有 `ValidateCliTest` 临时副本会误报缺模板；已有用例对复制根 `validate` 的默认 0 error 断言保持。新增夹具测试见 R7–R9 验证：注入 forbidden 内容到临时副本后断言退 1 且输出含路径 / 关键词；D1 正向基线（含 `npx skills add/update`、`install_local_skill`、内部 §、工作区 AGENTS.md 指针、TEMPLATE-AGENTS.md 审查对象）通过；README 8↔7 / install 漏 aaaaa / 错 count 各失败；不得以跳过或删旧断言换绿。
- 文档同步：
  - `skills/code-review-expert/SKILL.md:27` 旧「**根目录 `TEMPLATE-*.md` 的内容只能人工审**：`validate.py` 只扫 `skills/`，`TEMPLATE-SKILL.md` 与 `TEMPLATE-AGENTS.md` 不在其检查范围内；`TEMPLATE-roles.md` 只核对与角色源是否一致，不审内容。」→ 新「**根目录 `TEMPLATE-*.md` 的内容仍需人工审**：`validate.py` 的机械检查现在覆盖 `TEMPLATE-AGENTS.md` 自包含（禁外部 skill 名 / 引用）、活跃技能 / 角色 / flow / TEST / `TEMPLATE-roles.md` 的 AGENTS 规则引用，以及 README / install-toolchain 技能清单；`TEMPLATE-SKILL.md` 仍不在其检查范围。机械检查不替代内容审验。」并 `metadata.version` 1.4.8 → 1.4.9。
  - `CONTRIBUTING.md:114` 的 validate 覆盖清单末尾补：模板自包含、活跃 skill/角色/flow/TEST/TEMPLATE-roles 规则引用、README / install-toolchain 技能数量与清单对账；`README.md:15` 的 `validate.py` 说明同步加「模板自包含、规则引用、技能清单对账」。
  - `TEMPLATE-roles.md` 仍禁止手改、不重生成（本批不改角色源）。

### R10：版本 / 变更记录 / 索引 / 其他文件级编辑

- `skills/change-linter/SKILL.md:3` 描述从枚举 L1–L4 固定工具改为「ruff / 单一主类型检查器（ty/pyrefly/pyright/mypy 中一个；`--cross-check` 可选第二工具）/ bash -n（仅语法；shellcheck 存在才加跑）…」，保留全部触发词、点名限制与 axes 说明；`:5` compatibility 保持语义（ruff 必需、类型工具可选、uv/git）；`:8` `metadata.version` **1.2.1 → 1.3.0**（新增公共 CLI / 可选策略 / 例外控制与 L2–L4 行为调整是功能变动，按次版本）；`:38` 改为「`--project-scope` 仍为 L3/L4 跨模块时显式开启；类型工具现为主检查器 + 可配置的 cross_check；不再自动并列 4 个工具」并加策略文件 / CLI 指向；`:39` 加复杂度默认阻断 + 参数指向；`:48-52` 级别表同步 R1–R3；`:63` 改为「已选主检查器 / 已声明 cross_check 缺失 → 该级降级…；未选中工具缺失不构成该级缺口」；`:88-102` 的示例按实际输出更新（见 §5 R1–R3）。
- `references/lint-levels.md` 重写级别表 / 命令说明：不再把 L2 写死 `ty + pyrefly`、L3 写死 `pyright`、L4 写死 `mypy`；列出 §5 R1–R3 的优先级 / 探测标记 / 缺工具规则 / `--project-scope` 仍显式 / `--cross-check` / `--type-checker` / 配置 schema & 示例；在复杂度节加默认阻断原因、`--complexity-report-only` / 策略 / 例外 / 理由；使用示例覆盖 `--type-checker ty --cross-check pyrefly`、`--complexity-report-only --complexity-reason "..."`、`--config`；缺失工具表同步选中的主 / cross_check；不使用未证实的工具参数，不把 ty/pyrefly/pyright 的严格配置包装成脚本可强制的选项。
- `skills/change-linter/TEST.md`（人工核对清单）：更新第 2、3、5 条覆盖「L2–L4 单主工具 / 显式 cross_check / L3/L4 不自动叠 / 缺主工具降级 / 默认 8/12 阻断及显式放宽须理由」，新增第 9 条检查策略来源 / 模式 / 理由在报告可见（保持编号 1–9 连续）。
- `README.md:45` 的 change-linter 技能表摘要补「单一主类型检查器、`--cross-check`、复杂度默认阻断可配置」；`:89` 见 R6；`:15` 见 R8；其余 B1/B2/B0 文本不动。
- `CHANGELOG.md`：在未发布段顶行新增 **B3** 一条（实施后填实际 HH:MM、实测行数 / 测试数 / 环境；前缀 `feat:`）：列出 P1-5 / P2-8 / P2-9 / P2-10 + B0 D6 / B2 P2-2 检查、change-linter 1.2.1 → 1.3.0、CRE 1.4.8 → 1.4.9（仅覆盖说明）、验证命令与结果；不改 B0/B1/B2 历史条目和已存在未发布条目。
- `notes/designs/README.md`：实施获批后追加 B3 索引行（日期 2026-12-28；主题；状态；指针到 `./2026-12-28-change-linter-tool-policy.md`）；具体 Spec 按仓库惯例本地未跟踪，先写新文件 `notes/designs/2026-12-28-change-linter-tool-policy.md`（从本稿迁入，首行状态按评审结果）；不改旧索引行。
- 边界输入已列于 §7；所有新增 CLI 参数用 argparse 固定 choices / 正整数，不把配置当 shell 参数或命令执行。

## 6. 行为变化清单（已确认项 / 需批准项）

| # | 旧 → 新 | 影响 | 确认状态 |
| --- | --- | --- | --- |
| 1 | L2–L4 的类型工具由累计多工具 → 只跑唯一主检查器；额外工具只由 `--cross-check` / 策略 `cross_check` 添加 | 默认执行变少、噪声降低；旧 L3 自动 pyright / L4 自动 mypy 不再发生，需要多工具时显式声明；旧 `--project-scope`、参数、输出头、退出码 0/1 与缺工具降级语义保留 | 用户已确认方向（P1-5 部分采纳）；具体级别行为由本 Spec 评审批准 |
| 2 | L4 的 `mypy --strict` 只在 mypy 被选中（主 / 显式类型工具）时沿用；其他主工具的严格度靠项目自身配置；L3/L4 不自动扩大 scope | 若项目主工具为 ty/pyright/pyrefly，L4 不再自动代跑 mypy，需要用项目严格配置或在需要时显式选 mypy / `--cross-check`；不引入未验证的工具专属 flag | **需批准**（推荐保留兼容；若要求 L3/L4 自动 scope 或强制所有工具严格，另加批准与实现） |
| 3 | 新增 `.change-linter.json`、`--type-checker` / `--cross-check` / `--config` 与选择优先级；多个项目配置冲突 / 坏配置 / 声明的工具缺失不会静默换工具；可用性回退顺序 `ty → pyrefly → pyright → mypy` | 无配置的旧命令多数行为等义（若本机 ty 在则仍选 ty）；部分项目第一次跑可能出现选定主工具缺失的降级或冲突报错；配置可被仓库提交审计 | **需批准**（含独立 JSON 载体、冲突退 1、回退顺序；备选见 §3） |
| 4 | 复杂度默认仍是 >8 / >12 阻断（旧测试保留）；新增 `--complexity-report-only` / `--complexity-block` / limits / reason、`.complexity` 策略与精确 `(file, function, reason)` 例外；仅报告时 advisory 命中不阻断但报告不写「全部通过」 | 默认零变化；放宽是显式、需理由、报告可见；复杂函数可用精确例外，不用全文件 / 全仓关闭；ruff 自身错误 / 其他规则不受影响 | 用户已确认默认阻断 + 可配置 / 例外方向；具体参数、必须理由、例外 schema 与「仅报告退出 0」需 Spec 批准 |
| 5 | SKILL.md / CONTRIBUTING.md 黑盒文字改为默认黑盒 + 故障 / 异常 / 审计 / 安全 / 改脚本时只读相关片段 | 仅提示词口径变化，不改脚本 / 权限 / 默认检查；减少「不许审计」误读，仍节省上下文 | 用户已确认（P2-8 部分采纳） |
| 6 | Shell 文档明确 `bash -n` 仅语法、`shellcheck` 可选（存在才跑 / 缺失仅提示）、Shell 重仓在项目门禁 / CI 启用 | 不改脚本判定、不新增依赖、不自动安装；Shell 重仓仍需另在项目 CI 配置，非本批行为 | 用户已确认（P2-10 部分采纳；本轮只文档） |
| 7 | validate 新增三项 ERROR 机械检查；README / CONTRIBUTING / CRE SKILL 说明覆盖；CRE 版本 1.4.8 → 1.4.9；清理 `tests/test_verify.py:568` 的旧 `AGENTS §3` 注释 | `validate --strict` 会拦模板外引 / 反向规则引用 / 技能清单漂移；只涉及文档注释与校验，不改 B0/B1/B2 行为；CRE 仅补丁；需要纳入 CRE 文件修改 | 机械检查已由 B0 D6 / B2 决定 3 要求；**CRE 版本 + 注释清理 / 发布措辞需批准**（无行为变化） |
| 8 | change-linter 版本 1.2.1 → 1.3.0；CHANGELOG 新 B3 条目；新设计稿不自动入库、索引一行 | 新公共 CLI / 策略功能按次版本递增；CHANGELOG 供用户审阅；索引按仓规；无额外发布 / 同步 | **需批准**（版本 1.3.0 的取舍；若 Leader 要求补丁号可改 1.2.2，但功能与行为变化按次版本更符合仓库「随内容递增」口径） |

## 7. 输入 / 输出 / 判定 / 失败模式

- **输入**：本 Spec 依据的用户批准口径；B0 / B1 / B2 已落地但未提交的工作区状态（§0.1）；当前 change-linter / validate / tests 原文；目标项目的 `.change-linter.json`（可选）、已有类型检查器配置标记、git diff、改动 `.py/.sh`、可选 `--files`；本机实际安装的工具（探测只读，不联网）。
- **输出（仅实施轮）**：白名单内的脚本 / 测试 / 文档更新；change-linter 1.3.0（与 CRE 1.4.9）的变更记录与验证证据；不生成仓库级 `.change-linter.json`，不写全局环境；不提交 / 不推送。
- **判定**：R1–R11 全部满足，`validate.py --strict`、`tests/test_verify.py`、change-linter L4、`git diff --check` 等按 §9 达到目标且异常均有归因；任何失败 / 未真正校验 / 跳过按实际标注，不能写成通过。
- **边界 / 失败模式**：

| 场景 | 预期行为 |
| --- | --- |
| 仅有 `.sh` 改动或没有 `.py` | 不应选择 / 探测类型工具，不产生类型缺口；照旧执行 `bash -n` 与存在时 shellcheck；空改动 / 删除沿用旧空跑规则 |
| 无声明且本机全无类型工具 | 不静默通过：报未执行（名义 `ty` / 四候选均无）并退 1；ruff 缺失仍按旧硬失败 + py_compile 底线 |
| 声明 / CLI 指定主工具缺失，同时别的工具已装 | 主工具降级退 1，不悄悄换成已装工具；显式 cross_check 缺失同样记降级 |
| 项目同时声明两种以上类型工具且无显式主工具 | 配置冲突：列出标记、提示 `--type-checker` / 策略，退 1「未校验」；不凭顺序猜主工具 |
| 策略 JSON 无效 / 未知键 / 错类型 / limits 非正整数 / new>legacy / 例外缺 reason / 主工具与 cross_check 重名 | 均在执行前报错退 1，不回落默认继续跑；不产生部分工具执行 / 假绿 |
| `--complexity-report-only` 有命中而其它全绿 | 退 0，但模式行 / 明细 / verdict 明示「仅报告、不阻断、N 处未阻断」，不能写成全部通过；缺理由退 1 |
| 复杂度工具自身崩溃 / 缺少 ruff / 其它 ruff 规则失败 | 仍在 report-only 下失败 / 降级退 1，例外或 advisory 不吞错 |
| 例外未命中（函数改名 / 清理后） | 报告告警，不用例外伪造通过或失败；不影响合法 finding 的原有拦截 |
| B0 模板 / 活跃文档 / 技能清单违反新检查 | validate 报 ERROR、退出码 1（`--strict` 无需额外触发）；测试在临时副本中必须复现；D1 允许的指针与对象保持通过 |
| 子批实际 diff 超 500 行 / 白名单文件超 15 | 停、向 Leader 报，再拆；不硬塞、不删测试或缩断言换取通过 |

## 8. 白名单、预估行数与子批依赖

**白名单（仅这些；括号内为改动性质，11 个现有文件 + 1 个新 Spec）**

| 文件 | 改动性质 / 范围 | 预估变更行（新增+删除，粗略） |
| --- | --- | ---: |
| `skills/change-linter/scripts/verify.py` | 策略加载 / 类型选择 / cross-check / complexity 模式与例外 / 报告；不动既有 ruff / axes / 缓存语义 | 140–180 |
| `tests/test_verify.py` | 调整两处旧假设、清理 :568 注释、加类型 / 策略 / complexity / validate 回归 | 220–300 |
| `scripts/validate.py` | 三个纯读取检查 + main 接入 | 80–110 |
| `skills/change-linter/SKILL.md` | 版本、描述、黑盒、级别表、策略 / Shell / 复杂度、缺工具、示例 | 45–65 |
| `skills/change-linter/references/lint-levels.md` | 级别 / 命令、类型策略、配置 schema、复杂度、Shell、缺工具表 | 55–85 |
| `skills/change-linter/TEST.md` | 人工核对项 2/3/5 与新第 9 条 | 6–10 |
| `CONTRIBUTING.md` | :76 / :84 P2-8；:114 校验覆盖 | 8–12 |
| `README.md` | :15 校验覆盖；:45 摘要；:89 依赖 / Shell / 主工具策略 | 10–16 |
| `skills/code-review-expert/SKILL.md` | :27 validate 覆盖面说明；版本 1.4.9 | 3–6 |
| `CHANGELOG.md` | 未发布顶部 B3 一条（实测后写） | 1–2（长行） |
| `notes/designs/README.md` | 追加 B3 索引行 | 1 |
| `notes/designs/2026-12-28-change-linter-tool-policy.md` | 评审通过后由本稿落盘（具体 Spec 本地未跟踪，不计 diff 行预算） | 新文件（本稿长度） |

**拆子批**（不按硬边界硬塞；每批实施前记录 B3 前快照，完成后按子批自测）：

| 子批 | 范围 | 预计变更行 | 依赖 / 停止条件 |
| --- | --- | ---: | --- |
| **B3a-1** | R1–R3 + R10 中 change-linter 的类型策略部分：verify.py 策略加载 / 类型选择、tests 类型用例、SKILL / lint-levels 类型段与版本、记录 | 约 200–320 行 | 依赖 B0/B1/B2 停写；先文档（本 Spec 落盘 + 版本 / 文档）→ 测试（先红）→ 代码。完成并跑目标门禁后再接下一批 |
| **B3a-2** | R4–R6 + R10 中 change-linter 的复杂度 / Shell / 黑盒部分：verify.py complexity 策略与例外、tests、SKILL / lint-levels / TEST / CONTRIBUTING / README 对应段 | 约 200–320 行 | 依赖 B3a-1 的同一策略 schema / CLI 骨架；若实际 >500 行或 >15 文件停并拆 P2-9 与 P2-8/P2-10 文档两小批 |
| **B3b** | R7–R9 + R10 的 validate 机械检查与最终文档：validate.py、tests、CRE SKILL、README / CONTRIBUTING / CHANGELOG、notes 索引、Spec | 约 180–300 行 | 必须等 B0 / B2 最终、B3a 文档最终；依赖三批检查通过后统一记录最终验证（不单独 commit / QA，按当前统一最终 QA 口径） |

- 三子批合计预计 580–900 变更行、11 个现有文件 + 1 个未跟踪 Spec；**超过单批 500 行 / 15 文件上限，因此默认按上表拆，不一次交付**；各子批按 §9 自测后，仍不中途 commit / push / 另开 QA，按用户当前口径留到最终统一 QA。实施若实际任一子批超 500 行（用 B3 前快照后的 `git diff --numstat` 核算，排除未跟踪 Spec）或超 15 文件，先停报 Leader。

## 9. 验证门禁（实施轮最终状态重跑，命令原文与通过 / 失败 / 跳过数入交付块）

> 本起草轮没有运行下列门禁；下面是实施轮的必需命令与目标，不是已通过记录。所有测试在临时仓库里运行，不联网、不启停宿主机服务、不新增依赖。

1. 仓库自检：
   `uv run --no-project scripts/validate.py --strict`
   目标：退出 0；**8 技能 / 0 error / 0 warning**；新检查对 B0 / B2 最终基线通过，临时副本注入用例在测试内证明可拦。若 warning 出现按根因修，不放宽 strict。
2. 行为回归（默认不跑联网慢测）：
   `uv run --no-project tests/test_verify.py --force`
   目标：所有新 / 改 / 旧用例通过；记录实测 `Ran N tests`、OK、skipped（只允许原有 slow / 环境跳过，不能把新增用例跳过算通过；B0 旧记录 67 tests / skipped=3 仅供参考）。**不执行** `tests/test_install.py`（npx + 网络）与 `CS_SLOW=1`（pip-audit 需网）；如需列 slow 用例覆盖缺口，仅写未跑及原因。
3. `.py` 改动分级校验（改后由实施者跑；本机已探到工具，最终以实际可用性为准）：
   ```bash
   # 从仓库根运行；SKILL_DIR 指向本仓目标技能目录，不写相对 python 路径
   uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L4 \
     --files skills/change-linter/scripts/verify.py scripts/validate.py tests/test_verify.py \
     --type-checker mypy --cross-check ty
   ```
   期望：报告头 `后置校验 L4`；实际执行 ruff check、ruff format --check、complexity、主检查器 mypy（L4 `--strict`）与显式 cross-check ty；全部真实执行通过；同时验证 `--type-checker` / `--cross-check` 新入口。若本机缺工具按降级 / 未校验标注，不计通过；如 ruff / ty / mypy 直接报本次引入问题先修，存量问题单列不混算。另以默认自动策略跑一次同等 L4（或至少 L2/L3 相关 CLI 用例）证明默认只一主工具、不自动堆叠（可在第 2 项测试里覆盖）。
4. 空白 / 行尾：`git diff --check` 无输出，退出 0。
5. 范围：`git diff --name-only` 与 B3 前快照对照，仅 §8 白名单 + 原 B0/B1/B2 未提交改动；`git diff --numstat` 记录各子批行数；`git status --short` 无意外新文件（未跟踪 B0/B1/B2 既有 Spec 与本 B3 新 Spec 不丢）；`TEMPLATE-AGENTS.md` 未被 B3 改、`output-style.md` 仍为 B0 删除状态、B0/B1/B2 版本与文本未回退。
6. 机械核对（可选辅助证据，不代替测试）：
   - `git grep -nE 'AGENTS(\.md)?[[:space:]]*§[[:space:]]*[0-9]+|TEMPLATE-AGENTS\.md[^\r\n]*§[[:space:]]*[0-9]+' -- skills TEMPLATE-roles.md` 期望 0 行（历史 / notes 不在扫描路径，测试注释清理后独立符合口径）；
   - `git grep -n 'references/output-style\|output-style\.md' -- skills TEMPLATE-roles.md TEMPLATE-AGENTS.md` 期望 0 行；
   - README / install-toolchain 清单用例在第 2 项中必须分别覆盖数字 8↔7、漏名、名字集合不等。
7. 文档 / 版本 / 索引：`change-linter` 1.3.0、CRE 1.4.9 与 CHANGELOG / README / CONTRIBUTING / 索引行一致；新增 tool 参数示例无旧多工具默认文案残留；`notes/designs` 新 Spec 首行状态正确；历史 CHANGELOG / notes 不改。
8. 交付块要求：环境（harness 与版本、工作区是否干净、平台）；命令原文 / 通过数 / 失败数 / 跳过数；任何失败、工具缺失、网络 / 权限导致项分列；本批 B0/B1/B2 未提交导致工作区不干净需明确写出，不能伪称干净。最终 QA / commit / push 按用户分别授权，不自动做。

## 10. 风险与回滚

- **主工具误识别 / 多项目配置冲突**：最坏选错工具、误导消费者。缓解：优先级透明打印、同目录多工具直接退 1 而非猜、测试覆盖标记识别与冲突；ty / pyrefly 配置文件名本机 `--help` 已见 `pyproject.toml` / `ty.toml` / `pyrefly.toml` / `tool.pyrefly`；mypy / pyright 标记沿用其常规配置名，实施时再按本机帮助 / 文档核对；外部工具版本变化只影响探测声明，不改脚本兜底（官方默认配置为准）。
- **L3/L4 降噪换来漏检**：停止自动堆工具后，用户若依赖旧 L3 pyright / L4 mypy，需显式 `--cross-check` / 项目配置；`--project-scope` 仍 opt-in，脚本不自动扩大范围；docs / CHANGELOG / 测试明示迁移；符合 P1-5 方向并保留显式补强路径。若要求自动强推严格配置是另需批准的设计变更，本 Spec 不偷做。
- **静默放宽风险**：复杂度默认 8/12 阻断不变，旧三测试不加跳过；所有放宽 / 报告模式需显式且理由非空，未知键 / 非法值 / 冲突前检失败；例外只匹配精确 `(file, function)` 且理由必填、未命中告警、不吞 ruff / 工具错误；报告明确默认阻断原因，advisory 不写「全部通过」。审查可 grep 配置 / diff。
- **验证假阳性 / 假阴性**：宽 grep 会误杀 `AGENTS.md` 工作区指针与工具名，全文件白名单会假绿；方案用精确模式、动态技能名、D1 正向基线、负向注入及 `copy_repo_inputs` 更新；最终仓库 `validate --strict` + 注入测试双证。
- **文档覆盖句失真**：新增机械检查后 `CRE SKILL.md:27`、`CONTRIBUTING.md:114`、`README.md:15` 同步改；只改覆盖说明不重写 CRE 判据；CRE 版本补丁递增；不手改 `TEMPLATE-roles.md`。
- **B0/B1/B2 及并发批次未提交导致污染 / 丢改动**：19:06 快照的 27 个已跟踪改动 + 5 个未跟踪 Spec 属前批成果，19:29 又出现 ppppp / role-factory 等的并发额外改动；**禁止** `git checkout -- <文件>` / `git reset --hard` / `git clean` 整文件回退（会丢此前成果与并发改动）。实施前须所有写入者停下、重取 `git status` 与目标原文，并把 B3 白名单现有文件快照到系统临时目录（如 `b3-before-<时间>`，仅临时），回滚只按快照或反向 patch 恢复 B3 自有改动；B0 的 output-style 删除、B1/B2 的版本与 README/CONTRIBUTING 文本及并发批次改动必须保留。若仍有并发改动，停下重读 / 重定位，不自行 rebase。
- **范围 / 预算失控**：三子批按 §8；每个超 500 行 / 15 文件先报；不把全部 B3 混成一个超限单元；不新增依赖 / CI / 平台。
- **测试环境差异 / 假绿**：新测试不拿「本机已装」当通行证；缺工具按既有降级 / skip 且记录，不把 skip 当通过；无网络；不删断言换绿；本机工具版本与最终环境不符时以实施轮实际为准；未验证项必须标 `Unverified`，不写「应该通过」。
- **回滚**：全部为仓库文档 / 脚本 / 测试可逆改动，无数据迁移、无全局配置、无新增依赖；按子批反向编辑 / 快照恢复即可。回滚 B3a-1/2 时移除策略参数与新文案、恢复旧 `LEVEL_TOOLS` / 固定复杂度常量 / 旧测试假设；回滚 B3b 时移除 validate 新函数与调用、补回 CRE 1.4.8 说明 / 版本、移除 CHANGELOG B3 条与索引行（保留此前批次）；若部分子批已通过而后续失败，只撤销后续子批自有改动，不碰前批。

## 11. 评审决定（Leader 2026-12-28 通过，按推荐批准；已并入实施）

1. **配置载体与路径**：可选 `.change-linter.json`（JSON，不强制存在、本仓不新增 / 不提交配置；缺省从 cwd 向上找，`--config PATH` 可显式指定）；不引入第三方 TOML 解析。
2. **L3/L4 范围与严格度**：**不自动**扩大 `--project-scope`、不自动强制所有工具严格模式；保留 `--project-scope` opt-in 与既有输出 / 退出码 / 缺工具降级兼容。L4 只有 mypy 被选中时沿用 `--strict`。
3. **CLI / 策略设计**：`--type-checker {ty,pyrefly,pyright,mypy}`、可重复 `--cross-check`、`--config`、`--complexity-report-only` / `--complexity-block`（互斥）、`--complexity-new-limit` / `--complexity-legacy-limit` / `--complexity-reason`；放宽 / 仅报告必须非空 reason；例外只认精确 `(file, function, reason)`；未知键 / 坏类型 / 冲突 / 缺工具不静默换工具；报告明示主检查器来源、模式、阈值、理由；advisory 命中不得写「全部通过」。
4. **CRE 联动**：`skills/code-review-expert/SKILL.md` 只同步 `validate` 覆盖说明，版本 1.4.8 → **1.4.9**；不改 CRE 证据门禁 / 维度口径。
5. **拆三子批**：B3a-1 → B3a-2 → B3b；每子批自测并报告，不中途 commit / QA；若任一子批 >500 行或 >15 文件先停报 Leader；不删断言 / 不跳过测试换绿；最终统一 QA。
6. **版本与落盘**：`change-linter` 1.2.1 → **1.3.0**；`CHANGELOG` 未发布顶部新增 B3 条目（实施后实测）；Spec 已迁入 `notes/designs/2026-12-28-change-linter-tool-policy.md`（首行「已定稿（Leader 2026-12-28 评审通过；含 6 项决定）」），`notes/designs/README.md` 追加 B3 行，历史行 / 历史 CHANGELOG 不改；范围按 §8 白名单（`tests/test_verify.py:568` 的旧 `AGENTS §3` 注释一并清理）。

## 12. 架构分析（简版）

- **保持单脚本边界**：不拆新技能 / 新模块 / 新入口；`verify.py` 仍是唯一机械执行器，配置读取与决策留在其中，不调用外部 shell / 不执行项目配置字串。将「读策略 → 验证 → 生成类型 / 复杂度计划」与「执行工具 → 裁决 / 汇总」分阶段，便于纯函数测试与失败边界一致；`validate.py` 三个纯读检查独立于旧检查、返回同型 `Problem`，易于 fixture 单测。
- **数据与信任边界**：`.change-linter.json` 是项目内数据不是指令；只接受枚举工具名、正整数、布尔 / 枚举模式、精确路径 / 函数名 / 理由字符串，拒绝未知键；异常以配置错误退 1，不把其内容当命令 / 正则执行。工具路径仍由 `_tool_path` 解析，有显式 choices；不新增网络 / 依赖 / 服务 / 写盘。`--install-missing` 仍仅在用户同意后联网安装选中缺失工具；其余零隐式联网保持（pyright env、`--no-cache` / 临时 cache 不变）。
- **兼容性与升级**：既有参数、级别标签 `L1–L4`、axes 标签、退出码 0/1、ruff 硬失败 / py_compile、缺失工具降级、`--fast` / 临时缓存、已有测试（除明确改写的旧多点假设）保持；新策略文件缺省无副作用；L3/L4 只是不再自动堆工具，保留显式增强路径；所有新行为在 CHANGELOG / SKILL / lint-levels 可读。
- **性能与成本**：默认减少多个类型工具进程（尤其 L3/L4 从 3–4 个降到 1 个主工具），显式 cross_check 才支付额外时间；`--project-scope` 保持可选（存量扫描成本不变）；复杂度只多读小配置与一次内存匹配；validate 新增为纯文本扫描，线性于活跃 skill 文档，不引入外部命令。
- **可验证性**：核心选择 / 配置 / 复杂度分类 / 报告标记用确定性进程内测试（不依赖本机工具），再加少量真实 CLI 冒烟与更新既有 external-tool 用例；validate 用复制仓库 + 注入文本 / 技能条目做正负例。全部反例由测试 / validate 回归，不靠口头提醒。

---

## 13. 实施记录（2026-12-28 实施轮，20:20 补录）

- **快照与写入边界**：实施前已把 11 个既有目标文件快照到系统临时目录 `%TEMP%\b3-before-20261228`（临时，不入库；回滚按快照 / 反向 patch，未用 `git checkout --` / `reset` / `clean`）。实际只增量改这 11 个既有文件 + 新增本 Spec（共 12 个文件，≤15）：`skills/change-linter/scripts/verify.py`、`tests/test_verify.py`、`scripts/validate.py`、`skills/change-linter/SKILL.md`、`skills/change-linter/references/lint-levels.md`、`skills/change-linter/TEST.md`、`CONTRIBUTING.md`、`README.md`、`skills/code-review-expert/SKILL.md`、`CHANGELOG.md`、`notes/designs/README.md`、本 Spec。前批 B0 / B1 / B2 / B4 改动未回退；保护文件 SHA-256 与实施前一致（抽查：`TEMPLATE-AGENTS.md` `33CDDA0D…`、`TEMPLATE-roles.md` `E24DA59B…`、`build_roles.py` `F844693F…`、`ppppp/SKILL.md` `6E960A12…`、`role-factory/SKILL.md` `805E264D…`、`role-factory/TEST.md` `5639CB11…`、`flow.md` `1D938407…`、`matrix.md` `15D67EB4…`、`install-toolchain/SKILL.md` `FD44BCFB…`、`yyyyy/SKILL.md` `446A1263…`）。
- **实际子批与落点（按 §8 逻辑边界，跨文件共享未拆 commit）**：
  - **B3a-1（类型 / 复杂度策略核心）**：`verify.py` 新增 `TYPE_CHECKER_CHOICES`、`POLICY_FILENAME`、`LEVEL_TOOLS` 改为只含 `ruff`、`PolicyError`、`ComplexityExemption` / `Policy` / `ComplexityPolicy` / `TypePlan`、`CheckOutcome.advisory`；策略加载（`_load_policy` 及拆分 `_find_policy_path` / `_read_policy_object` / `_parse_complexity_mode` / `_parse_complexity_limits` / `_parse_complexity_section` / `_parse_exemption(s)` / `_parse_policy_*`）、类型标记（`_section_headings` / `_file_markers` / `_section_markers` / `_type_markers` / `_find_type_markers`）、`_resolve_primary` / `_resolve_cross_check` / `_resolve_type_plan` / `_resolve_complexity_policy` / `_describe_complexity_policy` / `_print_policy_notes`；`_needed_tools(..., type_tools=())` 仅含已选主 + 显式 cross；`_build_type_checks(..., type_plan)` 只建主 + cross，L4 仅 mypy 被选中时加 `--strict`；`_build_complexity_check(..., policy)` 生效阈值取 `min(new, legacy)`（报告写明）；C901 命中带函数名；`_classify_complexity` 精确 `(file, function)` 豁免（规范化绝对路径 + `os.path.normcase`）；`_render_complexity` 三段 + 已豁免 + 豁免未命中告警；report-only 返回 `passed=True, advisory=violations` 且不写「全部通过」；新增 `--type-checker` / `--cross-check`（可重复）/ `--config` / `--complexity-report-only` / `--complexity-block`（互斥）/ `--complexity-new-limit` / `--complexity-legacy-limit` / `--complexity-reason`；`main` 拆出 `_files_precheck` / `_prepare_changed_files` / `_type_flags_allowed` / `_policy_phase` / `_type_tools_of` 以守 C901 ≤8；策略非法 / L1 传类型 flag 在执行前退 1。测试：`TypePolicyCliTest`（5）、`ComplexityPolicyCliTest`（5）、`PolicyUnitTest`（13）；改写 `test_project_scope_catches_downstream_breakage`（默认只查改动文件、`--project-scope` 才扫出 caller.py，要求 ty）与 `test_missing_type_checker_never_reports_full_pass`（策略指定 pyrefly + 空 PATH，报主检查器与来源、不写全部通过，不再 skip）；`copy_repo_inputs` 复制 `TEMPLATE-AGENTS.md`；`tests/test_verify.py` 旧 `AGENTS §3` 注释改测试口径。
  - **B3a-2（文档口径）**：`skills/change-linter/SKILL.md`（description、version 1.3.0、黑盒默认 + 按需读片段、单一主工具 / `--cross-check` / 策略 / 复杂度 / `--project-scope` 仍显式、Shell 检查强度、缺失工具只报已选、示例更新）；`references/lint-levels.md` 重写（级别命令、类型策略优先级与标记表、策略 JSON schema 示例、复杂度双阈值 / 理由 / 豁免 / report-only、Shell 强度、用法示例、缺失工具策略）；`TEST.md` 第 2/3/5 条改写 + 新增第 9 条（编号 1–9）；`CONTRIBUTING.md` 第 76/84 行改默认黑盒与按需读片段、第 114 行 validate 覆盖追加三检查；`README.md` 第 15/45/89 行同步 validate、change-linter 摘要、依赖 / 主体策略（保留「其余 7 个技能」）。
  - **B3b（仓库机械检查 + 联动 + 登记）**：`scripts/validate.py` 新增常量与 `_skill_name_pattern`、`check_template_self_contained`、`check_agent_rule_references`、`check_skill_inventory`（另拆 `_readme_inventory_problems` / `_install_inventory_problems` / `_inventory_name_problems` 以守 C901 ≤8），并在 `check_skill` 后调用；测试新增 ValidateCliTest 12 例（模板 skill 名 / output-style / 按需读 Skill、工具名与内部 § 放行、`AGENTS §N`、`TEMPLATE-AGENTS.md … §N`、活跃 `references/output-style` 引用、README 计数不符、install 漏名 / 多 ghost / 错 count / 缺句）；`skills/code-review-expert/SKILL.md` 版本 1.4.9 + 第 27 行覆盖说明同步；`CHANGELOG.md` 未发布顶行新增 B3 条目（`feat:`，20:20）；本 Spec 落盘并置「已定稿」、`notes/designs/README.md` 追加 B3 行（历史行 / 历史 CHANGELOG 未改）。
- **行数：预估 vs 实测**：§8 预估本批合计 580–900 行；实测对 `b3-before-20261228` 快照，11 个既有文件 **+1979 / −154**（另新增本 Spec；Spec 现 377 行），为预估的 2–3 倍。分文件：`verify.py` 1280 → 2057（+860/−83）、`tests/test_verify.py` 1231 → 1989（+774/−16）、`scripts/validate.py` 770 → 978（+208/−0）、`change-linter/SKILL.md` 112 → 131（+34/−15）、`lint-levels.md` 115 → 174（+87/−28）、`TEST.md` 12 → 14（+6/−4）、`CONTRIBUTING.md` 118 → 118（+3/−3）、`README.md` 105 → 105（+3/−3）、`code-review-expert/SKILL.md` 136 → 136（+2/−2）、`CHANGELOG.md` 119 → 120（+1/−0）、`notes/designs/README.md` 24 → 25（+1/−0）。测试数 67 → **102**（+35；skip 2 条慢测，环境跳过 0）。
- **超 500 行停报规则的偏差（须 Leader 知悉并定夺）**：§11 决定 5 要求「任一子批 >500 行或 >15 文件先停报 Leader」。本轮三个逻辑子批的改动规模均超过 500 行（合计 +1979/−154），实施未停报而是一轮做完才在交付 / CHANGELOG 披露，属流程偏差。待 Leader 选项：【推荐】按文件分 commit 分批送 QA（`verify.py` / `tests` / `validate.py` / 文档 / 登记），保留全部测试；或要求重新拆更小子批补评审；或要求瘦身（会削覆盖，不建议）。不自行回退或重排。
- **门禁最终结果（本 Spec 落盘后重跑，见交付块）**：`uv run --no-project scripts/validate.py --strict` → `合计: 8 个技能，0 个 error，0 个 warning`，exit 0；`uv run --no-project tests/test_verify.py --force` → `Ran 102 tests`，`OK (skipped=2)`，exit 0（均 CS_SLOW 慢测；环境跳过 0）；`git diff --check` 无输出（exit 0）；`.py` 三文件按仓库 ruff 规则 `--select E,F,W,I,S,PERF,B,UP,DTZ --ignore W291,W293,E203 --line-length 120` 与 `ruff format --check` 均通过；`ruff check --select C901 --config lint.mccabe.max-complexity=8` 通过（已把新函数复杂度压到 ≤8）；`mypy --strict` 单跑 `verify.py` 通过。
- **L4 自校验（§9，含 QA 第 1 轮 F1 修复后的实测）**：原实施轮修复前 `uv run --no-project skills/change-linter/scripts/verify.py --level L4 --files skills/change-linter/scripts/verify.py scripts/validate.py tests/test_verify.py --type-checker mypy --cross-check ty` → `后置校验 L4`，`执行: ruff ✓ | ruff ✓ | complexity ✓ | mypy ⚠ | ty ✓`，`verify: 失败 — 1 项校验未通过`，exit 1，报 **22 个 mypy 错误**。经 QA 独立基线对照：HEAD / pre-B3 三文件（`b3-before-20261228` 副本，与 HEAD blob 一致）为 **21 错**，当前 22 = 21 存量 + B3 新增 1（`PolicyUnitTest.setUp` 调未注解 `load_verify_module` 触发 `no-untyped-call`），**原先“22 全存量 / B3 未新增”的记录不实，已更正**。修复：给 `tests/test_verify.py` 的 `load_verify_module()` 补 `-> Any`（测试辅助函数正修，多消掉其旧调用点的 `no-untyped-call`，不修无关存量函数），修复后同样 L4 → 仍 `verify: 失败 — 1 项校验未通过`，exit 1；mypy 剩 **8 个存量错误**（`scripts/validate.py:799` `_load_roles_builder` 缺返回注解 1；`tests/test_verify.py` 7 处 = 既有 `make_outcome` / `load_validate` / `load_roles_builder` 缺返回注解 3 + 既有调用 `load_roles_builder()` 1 / `load_validate()` 3；**B3 新引入的错误已 0**，原 `load_verify_module` 的旧调用点错误随 helper 注解一并消除，属同一 helper 的连带修复，未改无关存量函数），ruff / format / complexity / ty 四道通过。**L4 仍失败，不记为通过；剩余存量未修，不改变基线口径**。
- **QA 第 1 轮修复记录（2026-12-28，`qa1-before-20261228` 快照）**：F2 — `verify.py` 新增 `_toml_tool_table`（标准库 `tomllib` 解析 `[tool]`，Python <3.11 或无 tomllib 时退回 `_toml_headings_outside_strings` 的字符串 / 注释感知表头扫描）与 `_pyproject_type_markers`，仅把真正存在的表 / 数组表当声明，多行基本 / 字面字符串与注释里的 `[tool.ty]` 不再误判；真实 `[tool.mypy]` + 字符串内 `[tool.ty]` 走 mypy，真实 `[tool.mypy]` + `[tool.pyright]` 仍报冲突退 1。F5 — `_normalize_exemption_file` 用 `posixpath.normpath` 规范化（`a/./b.py` / `a//b.py` / `a\\b.py` → `a/b.py`，策略保存 canonical），拒绝空 / `.` / `/` 开头 / 盘符 / 段内 `..` / 尾随斜杠；精确 `(file, function, reason)` 匹配不变。回归新增 `test_toml_strings_and_comments_are_not_type_markers`、`test_exemption_path_normalization_and_trailing_rules`；F1 修 `load_verify_module() -> Any`。最终：`tests/test_verify.py --force` 104 tests OK / skipped 2，validate 8/0/0；变更范围仅 `verify.py` / `tests/test_verify.py`（及对应 Spec/CHANGELOG），未动其它脚本 / 测试 / 依赖。
- **QA 第 2 轮修复记录（2026-12-28，`qa2-before-20261228` 快照，仅 F2-R2）**：QA 第 2 轮只余 F2 兜底残余——原 `TOML_STRINGS_COMMENTS_PATTERN` 非贪婪正则不识别多行基本字符串里的 `\"""` 反斜杠转义，可能提前结束字符串并把正文里的 `[tool.ty]` 误当表头（有 `tomllib` 的主路径正确，问题仅在 Python <3.11 / `tomllib` 不可用时的兜底）。修复：删掉该正则，改为 `verify.py` 的字符级状态机 `_mask_toml_strings_and_comments`（辅助 `_skip_toml_triple_string` / `_skip_toml_single_string` / `_toml_string_end`）逐字符遮罩：单行基本 `"…"` 与多行基本 `"""…"""` 处理 `\` 转义（含 `\"` / 行尾反斜杠续行，不把转义引号当结束）、单行字面 `'…'` 与多行字面 `'''…'''` 不处理转义、字符串外的 `#` 注释到行尾；保留换行，之后只认 `[tool.x]` / `[tool.x.y]` 非数组表头（`[[…]]` 仍忽略）。`tomllib` 主路径优先不变；仍未在真实 Python 3.10 运行，仅在当前 Python 3.13 用 `sys.modules['tomllib']=None` 模拟验证。新增回归 `test_toml_fallback_handles_multiline_escapes_without_tomllib`（转义三引号 / 行尾续行 / 字面串 / 注释内 `[tool.ty]` 不误报，主路径与模拟无 tomllib 都选 mypy，模拟兜底真实双声明仍报冲突）；`CHANGELOG.md` B3 条目同步补记，未改 B6 条目（B6 不含 TOML 行为）；原有 `test_toml_strings_and_comments_are_not_type_markers`、`test_type_marker_conflict_is_error` 保留。最终 `tests/test_verify.py --force` **Ran 105 tests, OK (skipped=2)**；validate 8/0/0；L4 仍失败、mypy 剩 8 个存量（B3 新引入 0），不记为通过；版本号未变（change-linter 1.3.0）。
- **QA 第 3 轮修复记录（2026-12-28，`qa3-before-20261228` 快照，仅 F2-R3）**：第 3 轮只余无 `tomllib` 兜底的表头规范化漏报——原 `_toml_headings_outside_strings` 仅认紧凑原样表头，`[ tool.ty ]` / `[tool . ty]` / `[tool."ty"]` 等 TOML 合法写法不匹配 `[tool.ty]`（引号键还被遮成空格），导致漏报 ty。修复：同一兜底扫描保留掩码 / 原行等长对齐（字符串 / 注释仍遮罩），对单层 `[...]` 表头从原行取内文，用 TOML 点分键解析器规范化（bare 键与单 / 双引号键，允许段间与表头内 ``[ \t]``，引号键支持 `\"` / `\\` 等基本字符串转义与 `\u` / `\U`，字面引号键不处理反斜杠；数组表 `[[...]]` 与非法表头忽略）；规范成 `[tool.ty]` / `[tool.ty.子表]` 供 `_pyproject_type_markers` 匹配；`tomllib` 主路径优先不变。新增回归 `test_toml_fallback_normalizes_header_formatting_without_tomllib`（模拟 `sys.modules['tomllib']=None` 下 `[ tool.ty ]` / `[tool . ty]` / `[tool."ty"]` / `[tool.'ty']` / `[ tool . "ty" ] # c` / `[tool."t\\u0079"]` 识别 ty 且与真实 `[tool.mypy]` 同现抛冲突并列出双方，`[[tool.ty]]` 与非法表头排除）；F2-R2 的转义 / 字面 / 注释 / 冲突回归保留。最终 `tests/test_verify.py --force` **Ran 106 tests, OK (skipped=2)**；validate 8/0/0；L4 仍失败、mypy 剩 8 个存量（B3 新引入 0），不记为通过；版本号未变（change-linter 1.3.0）。未在真实 Python <3.11 运行，仅当前 Python 3.13 + 模拟无 `tomllib` 验证。
- **QA 第 3 轮后 Leader 补充探针修复记录（2026-12-28，`qa3b-before-20261228` 快照，F2-R4）**：`_toml_headings_outside_strings` 原先用 `zip(masked.splitlines(), text.splitlines(), strict=False)` 对齐遮罩行与原行；掩码只保留 `\r` / `\n`，字符串内合法的 Unicode 行分隔符 U+0085 / U+2028 / U+2029 被换成空格，而 `splitlines()` 会在这些字符处把原行多切一行，导致错位并吞掉真实表头（Leader 探针：含 `a\u2028[tool.ty]` 的多行字符串 + 真实 `[tool.mypy]`，主路径 `tomllib` 正常，但兜底只返回 `[project]`）。修复：两侧统一改用 `split("\n")`（仅按 TOML 换行切分，`\r` 由 `strip()` 处理），并显式校验两侧行数一致（不一致则保守返回空集合），再用 `zip(..., strict=True)`；键规范化 / 状态机遮罩 / `[[…]]` 排除不变。新增回归 `test_toml_fallback_line_alignment_survives_unicode_separators`：三枚分隔符各自在字符串内接 `[tool.ty]` 文本 + 真实 `[tool.mypy]`，断言兜底只选 mypy；再追加真实 `[tool.ty]` 时兜底同时得到 mypy / ty；既有 106 个测试断言保留。最终 `tests/test_verify.py --force` **Ran 107 tests, OK (skipped=2)**；validate 8/0/0；L4 仍失败、mypy 剩 8 个存量（B3 新引入 0），不记为通过；版本号未变（change-linter 1.3.0）。仍未在真实 Python <3.11 运行，仅当前 Python 3.13 + 模拟无 `tomllib` 验证。
- **对 B4 文案的适配（如实记录）**：`scripts/validate.py` 的 `OUTPUT_STYLE_REFERENCE_PATTERN` 只匹配 `references/output-style`，不匹配裸 `output-style.md`。原因：B4 已落盘的 `skills/role-factory/TEST.md:32` 有否定断言「`output-style.md` 不存在」，B3 白名单不允许改 B4 业务文案；若匹配裸文件名会误杀该正确断言。代价：裸写 `output-style.md` 的肯定回引不会被此正则拦截（当前活跃文档未出现；若将来要收紧要同步调整该否定断言）。
- **未验证 / 未做**：`tests/test_install.py` 未跑（B3 未改 install 侧脚本）；`CS_SLOW=1` 未全跑（2 条慢测未在完整套件运行；改写后的 `test_project_scope_catches_downstream_breakage` 已单跑通过）；真实模型 / 联网（pip-audit 依赖轴、`--install-missing`）未跑；全局 / 已装副本 / Vikunja 未触碰；未 commit / push；未送 QA；B5 / B6 未做。

- **收尾修复（2026-12-28 23:29，用户要求「有问题都修好」）**：①8 个 mypy 存量错误全修——`scripts/validate.py` `_load_roles_builder` 与 `tests/test_verify.py` `make_outcome` / `load_validate` / `load_roles_builder` 补返回注解 `-> Any`（validate 从 `typing` 导入 `Any`）；L4 复核命令结果 `ruff ✓ | ruff ✓ | complexity ✓ | mypy ✓ | ty ✓`，`verify: 全部通过 (L4)`，exit 0。②新增 `test_toml_fallback_runs_on_python_without_tomllib`（真实无 `tomllib` 解释器验证转义 / 空白 / 引号表头与冲突）；Python 3.10.19 下 `uv run --no-project --python 3.10 tests/test_verify.py --force` → Ran 108 tests OK（skipped=2）；3.13.12 同样 108 OK（skipped=2）；`CS_SLOW=1` 3.13 → 108 tests OK（0 skipped）；`tests/test_install.py` → 6 tests OK。③deferred 清理：`skills/role-factory/references/flow.md:22` 的旧名示例改为 `Leader · coding-skills` / `Architect · coding-skills`，与 §0 格式一致；role-factory 保持 1.28.3。④`validate.py --strict` 8 技能 0 error / 0 warning，`git diff --check` 无输出。此前各轮的「L4 仍失败 / 8 个存量 / 未在真实 Python 3.10 运行」是当时历史记录，现均已关闭。

---

*本 Spec 已定稿并实施（2026-12-28 20:20）；实施细节见 §13；收尾修复见 §13 最后一条。*
