状态：已定稿（Leader 2026-12-28 评审通过；含 4 项决定）
# ppppp 新增第 11 个模板「未明说取舍清单」（Vikunja #2 · 阶段 1 Spec）

日期：2026-12-28
档位：B 档（技能提示词文档 + 文档同步；不改代码、不加依赖）
基线（历史）：草案 / 初版实施基线 HEAD `d09b0c7`（分支 `feat/task-2-ai-decisions`；`validate.py --strict` 8 技能 0 error 0 warning、`tests/test_verify.py` 67 tests，OK，skipped=3）。2026-12-29 已变基整合到最新 master `0be51ca`（含 B0–B6 与 Task #7，ppppp 1.0.3）；最终基线、实测数字与文件清单见 §18。
来源：Vikunja #2；原文《提示词解读：让 AI 把它替你做的决定列出来》（宝玉，https://mp.weixin.qq.com/s/1Cp6EShvJHhp0frrifoAew）。证据按 Lead 转述摘要，本轮未独立核验原文、未运行模型。

> 阅读提示：§1–§17 为 2026-12-28 `d09b0c7` 草案 / 初版实施基线的历史记录与评审记录（其中的旧行号、行数、bytes、门禁期望均非最终事实）；2026-12-29 变基整合到 master `0be51ca` 后的最终状态、实测数字与文件清单见 §18。

## 1 结论与借鉴判断

**部分可借鉴**：只借鉴“把 AI 替用户做的未明说取舍、备选和理由列出来”这一条提示词模式，落成 ppppp 的可选、手动模板 ⑪。**不采纳**全局强制、always-on `decisions.md`、新技能，也不把任何效果写成已验证事实。

文章证据的限定（Lead 转述摘要，外部数据，非本仓实测）：

- 样本：作者小样本、仅 Opus 5.6；部分任务加/不加各只跑 1 次，未页面实测 → 不能外推为通用结论。
- 报告更强、成品未明显更好：加提示后 67 处决定里 41 处带备选（对照 69 处仅 1 处）；但成品没有明显更好，报告长度 +60%。
- 备选可信度存疑：思考 token 增加；备选仅约两成能在思考摘要找到痕迹，可能事后补 → 只能当供用户挑选的“菜单”，不能当成真的比较过。
- 成本：输出 token +25%、费用 +36%、耗时 +14%。
- 追加“先记后写”：60 条里 48 条先记后做，但仍是批量记、备选可追溯率仍约两成；项目多出 `decisions.md`，提交前要决定去留。
- 结论：最多说明“报告里更会列出取舍与备选”，不能写成“清单能提升决定质量或成品”。建议只用于做法多且用户在意选哪种的任务（界面、配图、新功能等），普通修 Bug / 发版不必加。

## 2 为什么

文章本体就是一条提示词模式，ppppp 正是提示词模板库（`skills/ppppp/SKILL.md:1-5` 的提示词调制器，模板原文在 `references/templates.md`），落这里最直接、可复用、不改其他技能/角色行为。证据弱（见 §1）决定它只能“用户按需选用”：ppppp 已是 `disable-model-invocation: true`，模板不会自动加载、不会对所有任务加码。仓内已覆盖“Spec 1–3 备选 / Leader 取舍记录 / 输出风格选项呈现”（见 §3 REALITY），不缺新技能或全局规则，缺的只是把“未明说取舍清单”作为可选提示词。

## 3 现状（REALITY）

阅读约定：`finding` = 本轮要改；`pass` = 已核实成立、本轮不动。

- REALITY: 落点 pass 仓根无 `openspec/`，按 `skills/role-factory/references/roles/DevOps.md:32` 落 `notes/designs/`。
- REALITY: 工作区 pass `git status --porcelain` 空、HEAD `d09b0c7`、分支 `feat/task-2-ai-decisions`、`skills/` 下 8 个技能。
- REALITY: 计数 finding `skills/ppppp/SKILL.md:3`、`:73`、`skills/ppppp/references/templates.md:3`、`README.md:42` 都写“10 个模板”；全仓 `*.md` 仅这 4 处。
- REALITY: 路由 finding `skills/ppppp/SKILL.md:29-40` 场景判定表只有 ①–⑩；`:42-46` 易混淆判别 3 条；`:66-69` 点名模板与无法归类兜底；`:56-64` 固定输出格式。
- REALITY: 模板库 finding `skills/ppppp/references/templates.md:5-16` 目录 10 项、`:18`（①）到 `:231`（⑩）共 10 个 `text` fence、末 fence 在 `:249`；全文 249 行 / 8,858 bytes（LF、无 BOM、末尾换行）；全仓无 `decisions.md` 约定。
- REALITY: ppppp 约束 pass `skills/ppppp/SKILL.md:4` `disable-model-invocation: true`、`:5` `argument-hint: "<原始需求>"`、`:7` `version: "1.0.2"`；正文 71 行 / 3,554 bytes，description 124 字符。
- REALITY: 仓库约定 pass `CONTRIBUTING.md:46` version 随内容改动递增；`:40` description ≤1024；`:63` 正文 >500 行 warning；`:70` reference >300 行要自加目录、且写明 `templates.md` “只有 249 行、未到阈值”（派单曾引主工作区的“第 83 行”，本 worktree 实际为 `:70`）；`:98` 约 24,000 bytes 参考；`:85` CHANGELOG 顶部“未发布”补条目；`:89-93` 自检/测试命令。
- REALITY: 索引 pass `notes/designs/README.md:3` 状态四值、`:7-9` 表头、`:18` 最后一行、`:20` 脚注（具体 Spec 默认不入库）；本工作树缺 `:17-18` 指向的 2026-12-27 两份 Spec。
- REALITY: 既有覆盖 pass `skills/role-factory/references/roles/DevOps.md:26`、`skills/role-factory/references/flow.md:171`（Spec 1–3 备选 + 取舍 + 代价 + 回滚）、`skills/role-factory/references/roles/extended/Leader.md:5`（取舍记录）、`skills/role-factory/references/output-style.md:16`（选项呈现）、`skills/role-factory/references/roles/Leader.md:45`（备选不足两个不评审）。
- REALITY: 证据边界 pass 仅有 Lead 转述的文章摘要，无原文、无模型调用、无本仓复现；文章证据见 §1。

## 4 应然（方案）

### 4.1 模板 ⑪（拟追加到 `skills/ppppp/references/templates.md` 末尾，`:249` 之后空一行）

````markdown
## ⑪ 未明说取舍清单

```text
我的任务是：【填写要做的事、目标和已知约束】。

执行过程中，请把你替我做过的取舍列成清单，完成后交给我。这里的“取舍”指：我没有写明、有多个合理做法、由你替我选定的地方（例如界面设计、交互、配图、内容或实现方案）。

请按下面的要求列出：
1. 每条写清三件事：你做了什么决定、当时考虑过的其他做法、为什么这样选；
2. 只列有多个合理做法、我可能在意、值得挑选的取舍；普通的修 Bug、发版或常规步骤不要凑数；
3. 只写你确实考虑过的备选，不要为了凑数在事后编造；
4. 如果某个决定事后再改会很麻烦，先停下来，把决定、备选和你的建议列给我选，等我确认后再动手；
5. 没有开启下面的留痕时，在任务结束时一次性汇总；这份清单只供我核对和挑选，不代表结果一定更好。

留痕开关：【填写“开启”或“关闭”；没有要求留痕就填“关闭”】
- 开启：每做一个决定，先把“决定 + 考虑过的其他做法 + 原因”追加到项目根目录 decisions.md，再写对应代码；结束时把清单列给我，并提醒我决定是否保留该文件。
- 关闭：按第 5 条，在任务结束时统一汇总。
```
````

目录 `:16` 后加 `- ⑪ 未明说取舍清单`；`:3` 的 10 → 11。模板正文 18 行（连标题与 fence），加前导空行后 19 行、目录 1 行；设计预算 249 → 269 行、8,858 → 10,251 bytes（实施后以实测为准）。

### 4.2 `skills/ppppp/SKILL.md`

- `:3` description：`10 → 11 个模板`（124 字符不变）。
- `:7` version：`"1.0.2"` → `"1.1.0"`（建议，§16）。
- `:40` 后新增行：`| 任务做法多、你在意具体选哪种（界面 / 交互 / 配图 / 新功能 / 实现方案），或事后难改想先看选项 | ⑪ 未明说取舍清单 |`
- `:46` 易混淆判别末尾新增：`- 任务做法多、你在意取舍（界面 / 配图 / 新功能 / 实现方案等）→ 未明说取舍清单；普通修 Bug、发版不必选；还在两个选项间犹豫 → 钢人论证。`
- `:73`：`10 → 11 个模板`。
- 保留 `:4` manual-only、`:5` argument-hint、`:50-64` 填充与固定输出格式、`:66-69` 点名与兜底；预估全文 79 → 81 行 / 4,298 bytes（正文 73 行 / 3,915 bytes）。模板 ①–⑩ 正文逐字节不动。

### 4.3 同步与版本

- `README.md:42`：仅把 `10 → 11 个模板`。
- `CONTRIBUTING.md:70`：只改实测数字 `249 → <实测>`（预估 269，仍 <300）。若实测 ≥300：目录已在（`:5-16` 同步），该句语义也需改写，**停报 Leader**，不自行改口径。
- `CHANGELOG.md:6` 的“未发布”下补一条 `- **HH:MM** \`docs:\` ...`：写实改了什么 + 真实验证结果 + 未验证项（未运行真实模型、未验证触发/效果）；结果在实施后取得，不预填。
- `notes/designs/README.md:18` 后追加一行索引（本文件落盘时已加）；获批后按 `:5` 把 Spec 首行与本行状态改为 `已定稿`，历史行不动。
- 版本建议 `1.0.2 → 1.1.0`（新增可见模板与路由，按仓内加功能递增；备选 1.0.3 见 §16）。

## 5 备选与取舍（≥2）

| 备选 | 做法 | 取舍 / 不采纳原因 | 判定 |
| --- | --- | --- | --- |
| A | ppppp 第 11 个可选、手动模板 + 场景表一行 | 复用模板库与既有分流，不自动触发；需同步 4 处计数与版本；收益未被模型验证 | **推荐** |
| B | 新建独立技能（决策清单技能） | 一个提示词模式撑不起新技能：要新目录/README 行/版本/校验（技能数 8→9）与分发；与 ppppp 模板库重复；证据不足 | 不采纳 |
| C | 全局强制规则 / always-on `decisions.md`（TEMPLATE-AGENTS / 角色 / 所有任务） | 让所有任务付费与加长（样本 +36% 费用、+60% 报告），成品未明显更好、备选可能事后编，强制会放大编造与噪音；改动跨全局模板/角色/安装清单，需大范围授权 | 不采纳 |
| D | 只回答“可借鉴/不借鉴”，不改仓 | 零成本零风险，但放弃一个与 ppppp 定位直接匹配、用户可自行决定是否用的低风险入口 | 不推荐 |

## 6 代价

- 静态：templates +20 行 / +1,393 bytes（预估）；SKILL +2 行、改 3 行，全文 4,298 bytes；README/CONTRIBUTING 数字；CHANGELOG/索引各 1 行。无依赖、无脚本、无新技能。
- 选用该模板时：文章样本输出 token +25%、费用 +36%、耗时 +14%、报告长度 +60%；本仓未实测，不承诺实际收益。未选用的用户零影响（manual-only）。
- 维护：4 处计数、场景表、版本、CHANGELOG/索引同步；无新增测试（R6 不改 tests/scripts）。

## 7 范围（做 / 不做）

做：§4.1 模板 ⑪、§4.2 SKILL 行、§4.3 文档同步、本 Spec 与 notes 索引行；仅在 worktree `C:\ld\github\coding-skills-wt-2` 内。

不做：①–⑩ 模板正文、其他技能/角色/TEMPLATE-AGENTS/TEMPLATE-SKILL/TEMPLATE-roles/role-factory/scripts/tests/install-toolchain、全局强制或 always-on `decisions.md`、新技能、依赖、联网、模型调用、全局/已装副本、commit/push、Vikunja、主工作区 `C:\ld\github\coding-skills` 及其 B0–B6（evals、B4 的 ppppp 1.0.3 措辞、install-toolchain refs 等）——不读后照抄、不搬入。

## 8 输入 / 输出

输入：本 Spec、基线 `d09b0c7` 的目标文件（§3 已读）、Lead 转述的文章摘要与判据 R1–R6、仓内约定（CONTRIBUTING / notes 索引）。
输出：§15 白名单各文件的改动、本 Spec（含首行状态）、notes 索引行、给 Leader 的交付块；无 commit/push。

## 9 架构分析

不适用代码架构：无模块/接口/数据流/依赖方向变化。ppppp 仍只做“需求 → 调制后的提示词”，不执行任务、不写文件；⑪ 只是 `references/templates.md` 的数据项，SKILL 仍只负责路由与固定输出契约，新增表行不改变 `disable-model-invocation: true`。`decisions.md` 仅在用户选开留痕后由下游执行 AI 写在其项目根目录，不在本仓；无新增状态、依赖或不可逆点。

## 10 风险与失败模式

- 证据弱：单一模型 Opus 5.6、部分 n=1、成品未明显提升、费用 +36% 与备选可能事后补；模板只做“菜单”，可能仍被模型凑数/编造。防编造句只是提示词约束，**未运行真实模型，未验证触发/效果/成本**。
- 计数漂移：4 处“10 个模板” + 目录/标题/表行；`validate.py` 不校验语义计数 → 靠 §14 静态核对与 grep。
- 行数阈值：设计预算 269 行（余 31 行）；实测 ≥300 行、超预算或范围变化即停报 Leader。
- **集成风险**：基线 `d09b0c7`；主工作区 B0–B6 未提交改动不在本分支，后续合并/变基时需重定位 ppppp 文案（含 B4 的 1.0.3 与可能的 evals）；版本号可能与主线相撞；需 rebase 或冲突时报告并停，指名分支，不自行 rebase/强推。
- 索引：本 Spec 默认不入库（`notes/designs/README.md:20`），索引行指针为本地文件；不要删。
- 无门禁/CI/阈值修改；无依赖与模型调用。

## 11 回滚

纯文档改动，可逆：未提交时用 `git restore` 恢复白名单内已跟踪文件到 `d09b0c7`（只限本 worktree），删除新增 Spec 与本轮索引行；若以后已提交则 `git revert <commit>`。用户侧：不选 ⑪ 即无影响；已生成的 `decisions.md` 由用户决定保留或删除，不涉及数据迁移或依赖回装。

## 12 依赖与顺序（实施步骤）

1. 开工：确认 HEAD `d09b0c7`、分支正确，工作区仅有本 Spec 与 notes 索引行两处本轮未提交改动；复跑基线门禁（`validate --strict`、`test_verify.py`）。
2. 改 `templates.md`（模板 + 目录 + `:3` 计数），实测全文行数与 bytes。
3. 改 `SKILL.md`（§4.2 五处）、`README.md`、`CONTRIBUTING.md`（用第 2 步实测数）。
4. 首轮跑 §14 门禁与静态核对，记录原始输出。
5. 写 `CHANGELOG.md` 未发布条目（填入真实结果与未验证项）。
6. 按 Leader 评审结论更新 Spec 首行与索引行状态；末轮重跑 §14 全部门禁与静态核对，以末轮输出为交付证据。
7. 交 Leader（六字段：改动、验证、Failed or skipped、Also changed、Unverified、头冻结）；不 commit/push。同因失败 3 次、超额、范围变化、需 rebase/冲突即停报。

## 13 判定与 R1–R6 映射

实施后 R1–R6 全满足且门禁全绿才算可评审交付；未运行模型，不判定模板效果。判据未增删、未偷换。

| 判据 | 本方案如何满足 | 验证手段 |
| --- | --- | --- |
| R1 | §4.1 模板原文覆盖 (a)–(f)（逐条见 §13.1）；在 ⑩ 后追加为第 11 项，目录同步，风格/占位符/`text` fence 同 ①–⑩，无收益承诺 | 逐条人工对照 + §14 静态计数/哈希 |
| R2 | §4.2：场景表加行可路由 ⑪；description 与 `:73` 计数 10→11；保留 manual-only、argument-hint、固定输出格式、点名与兜底；①–⑩ 不动 | `validate.py --strict`、grep、fence 抽取哈希对比 |
| R3 | §4.3：README 行、CONTRIBUTING 实测行数、CHANGELOG `docs:` 条目（含未验证项）、Spec、notes 索引；白名单外不动 | 白名单 diff、`git diff --check`、内容 review、索引逐行审计 |
| R4 | 本 Spec：首行状态、B 档、基线、为什么、REALITY（file:line）、应然、范围做/不做、4 个备选、取舍、代价、回滚、依赖与顺序、风险、映射、验证计划；§1 明确“部分可借鉴”与证据限定，§5 写明不采纳原因 | Leader 评审；REALITY 行号回读基线核对 |
| R5 | §14 计划只在实施、且最终改动后执行；本草案不写实测结果，不拿“预期”当通过 | 命令原文与实际输出入交付与 CHANGELOG |
| R6 | §15 白名单与预算；无新技能/依赖/网络/模型/脚本/tests；不动全局/已装副本；不 commit/push；不碰 Vikunja | `git status`/`git diff --name-only`/`--stat`、HEAD 仍 `d09b0c7`、diff 无 `.py`/`.sh`；超额即停报 |

### 13.1 R1 (a)–(f) 逐条对照

| R1 子项 | 模板对应句 |
| --- | --- |
| (a) 清单 | 首段“请把你替我做过的取舍列成清单…我没有写明、有多个合理做法、由你替我选定的地方（例如界面设计、交互、配图、内容或实现方案）。” |
| (b) 每条三要素 | 第 1 条“你做了什么决定、当时考虑过的其他做法、为什么这样选”。 |
| (c) 只列值得挑的 | 第 2 条“只列有多个合理做法、我可能在意、值得挑选的取舍；普通的修 Bug、发版或常规步骤不要凑数”。 |
| (d) 不编造备选 | 第 3 条“只写你确实考虑过的备选，不要为了凑数在事后编造”。 |
| (e) 事后难改先停 | 第 4 条“先停下来，把决定、备选和你的建议列给我选，等我确认后再动手”。 |
| (f) 留痕开关 | “留痕开关：【填写“开启”或“关闭”；没有要求留痕就填“关闭”】”；开启：先把“决定 + 考虑过的其他做法 + 原因”追加到项目根目录 `decisions.md`，再写对应代码，结束时列清单并提醒我决定是否保留该文件；关闭：结束时统一汇总（第 5 条）。 |
| 不写收益承诺 | 第 5 条“这份清单只供我核对和挑选，不代表结果一定更好”。 |

## 14 验证计划（R5，实施后才执行）

命令（在 `C:\ld\github\coding-skills-wt-2`）：

```bash
uv run --no-project scripts/validate.py --strict
uv run --no-project tests/test_verify.py
git diff --check
git status --porcelain
git diff --name-only
git diff --stat
```

期望（基线/判据，不是本轮实测）：`validate.py --strict` 8 技能 0 error 0 warning、exit 0；`tests/test_verify.py` Ran 67 tests、OK（skipped=3）；`git diff --check` 无输出。

静态核对（改动后、末轮再跑；临时脚本放系统临时目录用完删）：

1. `templates.md`：11 个目录项 ↔ 11 个模板标题 ↔ 11 个 `text` fence 一一对应；①–⑩ 各 fence 内文与 HEAD 版本抽取后 SHA-256 相同；fence 均闭合；`:3` 与 SKILL/README 计数一致。
2. `ppppp/SKILL.md`：正文 ≤500 行、≤24,000 bytes（预估 73 行 / 3,915 bytes）；description ≤1024（124 字符）；`disable-model-invocation: true`、`argument-hint`、固定输出格式、点名模板与兜底句仍在；版本 1.1.0。
3. grep：目标文件（`README.md`、`SKILL.md`、`templates.md`）中 `10 个模板` 0 处、`11 个模板` 4 处；`⑪ 未明说取舍清单` 在目录/标题/场景表；`decisions.md`、`留痕开关`、`开启`、`关闭` 在模板中。
4. 编码：白名单内文件全部 UTF-8 无 BOM、LF、末尾换行（`\r` 0）；`validate --strict` 覆盖 tracked 文件，新增 Spec 单独字节检查。
5. 范围：`git diff --name-only` 与 `git status --porcelain` 仅 §15 白名单；HEAD 仍 `d09b0c7`、无新提交；diff 无 `.py`/`.sh`/tests/scripts/其他技能；`notes/designs/README.md` 对比 HEAD 只多表格末一行、历史行与脚注字节不变；`templates.md` 实测行数写回 `CONTRIBUTING.md:70`。
6. 证据时点：先取门禁与静态输出，再把真实数字写入 `CHANGELOG.md`，写完后重跑全部门禁与静态核对；交付以末轮输出为准。红项归因，不写成通过。

未验证（必须同时写进 CHANGELOG / 交付）：未运行真实模型、未验证模板触发与效果、未验证是否增加成本或减少编造。

## 15 文件白名单与预算（R6）

| 文件 | 变更 | 预估 diff | 目标约束 |
| --- | --- | --- | --- |
| `skills/ppppp/references/templates.md` | `:3` 计数；`:16` 后目录行；`:249` 后追加 19 行（空行 + 模板块） | +20 / 改 1；249 → 269 行，8,858 → 10,251 bytes | <300 行（余 31）；11 模板 |
| `skills/ppppp/SKILL.md` | `:3`、`:7`、`:73` 改；`:40` 后加表行、`:46` 后加判别 1 行 | +2 / 改 3；79 → 81 行、3,937 → 4,298 bytes；正文 73 行 / 3,915 bytes | 正文 ≤500 行/≤24,000 bytes；description 124 |
| `README.md` | `:42` 10 → 11 | 改 1 | 与其它 3 处一致 |
| `CONTRIBUTING.md` | `:70` 249 → 实测 | 改 1 | 实测 269（预估），只改数字；≥300 停报 |
| `CHANGELOG.md` | `:6` 后“未发布”加 1 条 `docs:` | +1 | 含真实校验结果与未验证项 |
| `notes/designs/README.md` | `:18` 后加 1 行索引 | +1 | 本轮已落盘；只增不改历史行 |
| `notes/designs/2026-12-28-task-2-decision-list.md` | 本 Spec（本轮新增；获批后改首行状态 1 行） | 新文件 | 不在本轮 commit 范围 |

从 `d09b0c7` 计：新增 24 行（templates 20 + SKILL 2 + CHANGELOG 1 + 索引 1）、修改 6 行（templates 1 + SKILL 3 + README 1 + CONTRIBUTING 1），另加本 Spec 新文件；无删除、无新目录、无依赖、无脚本/tests。任何文件超预算或越白名单即停报 Leader。

## 16 待决点（Leader 2026-12-28 已裁定）

1. **版本号**：已裁定 `1.1.0`（新增可见模板 + 路由，属次版本）；备选 `1.0.3` 不采用。与主线 B4 的 1.0.3 冲突留待后续 rebase，不自行 rebase/改主线。据 Lead 通报，主工作区未提交的 B4 含 ppppp 1.0.3 措辞，不在本支；合并/变基时版本号会撞，需届时按主线重定。
2. **模板名**：已裁定 `⑪ 未明说取舍清单`；备选名不采用。
3. **`:46` 判别句**：已裁定保留（按 §4.2 拟文）。
4. **实施轮授权**：已授权，启动时点为评审通过后（2026-12-28 本消息）；范围/预算/白名单照本 Spec，超额即停报。

## 17 Leader 评审与六问

Leader 评审结论（2026-12-28，针对草案当版）：**通过**；必须修 0 条、建议改 0 条；授权按 §12–§15 实施。四项裁定见 §16。

| 六问 | Leader 答复（记录） |
| --- | --- |
| 1 真需要吗 | 是。文章给出一条可复用的提示词模式，ppppp 是提示词模板库，现有 10 个模板没有覆盖“让 AI 列出未明说取舍 + 备选 + 理由”的场景；用户已指示开 worktree 搞定 #2。 |
| 2 边界 | 仅在 worktree `C:\ld\github\coding-skills-wt-2` 的 ppppp 模板与文档同步；不改其他技能/角色/TEMPLATE-AGENTS/TEMPLATE-SKILL/TEMPLATE-roles/role-factory/scripts/tests/install-toolchain；不新增技能/依赖/网络/模型调用；不改主工作区 B0–B6；不 commit/push/碰 Vikunja（本轮）。 |
| 3 能否更小 | 只写调研结论（方案 D）无用户可见落点；全局强制规则（方案 C）与新建技能（方案 B）都更大且证据不支持；A 复用 ppppp 模板机制是最小完整方案。 |
| 4 失败会怎样 | 证据弱、未运行模型，模板不保证收益；备选可能事后编造会被“只写确实考虑过”约束减弱但不能根除（Unverified）；计数/目录/行数漂移靠静态核对与 validate/tests 兜底；纯文档改动可逆，失败按 §11 回滚，无数据/依赖损伤。 |
| 5 有无现成做法 | 已有 Spec 1–3 备选、extended Leader 取舍记录、output-style 选项呈现，但都面向流程/汇报且不是用户按需选用的提示词模板；复用 ppppp 模板/场景表/占位符，不造新机制。 |
| 6 谁验收、用什么判 | QA 独立终验（agent_preset qa），按 R1–R6 与真实门禁输出（`uv run --no-project scripts/validate.py --strict`、`uv run --no-project tests/test_verify.py`、`git diff --check`、静态核对 11 目录/11 标题/11 fence、①–⑩ hash 不变、白名单/范围）核验；用户最终确认。QA 之前 DevOps 自证不等于验收。 |

已核/已知风险（Leader 记录）：证据风险——文章为单一模型 Opus 5.6 小样本（部分 n=1、未页面实测、成品无明显提升、费用 +36%、备选仅约两成可追溯），不得在任何文档写成“已验证提升”；Spec / CHANGELOG 保留未验证项。集成风险——本分支基线 d09b0c7 不含主工作区未提交 B0–B6（含 B4 ppppp 1.0.3 与 evals），后续合并/变基时需重定位 ppppp 文案与版本，本分支不处理。计数/行数漂移——4 处计数、目录、CONTRIBUTING 实测行数、300 行阈值，静态核对必须实测。代价：预计净 +24 行、改 6 行 + 1 新 Spec；无依赖/脚本/测试文件改动。

## 18 变基整合与最终状态（2026-12-29）

- 基线沿革：原基线 `d09b0c7`；初版提交 `a06bccc`（6 文件，+31 / −6）。2026-12-29 按用户 / Leader 授权先 `git rebase master` 到 `f437007`（B0–B6：`5be1212` / `a3d0129` / `f437007`），整合期间主分支前进到 `0be51ca`（Task #7 AGENTS 模板去 Python 专用化），遂按当时最新 master 再次变基到 `0be51ca`，保留 B0–B6 与 Task #7 全部成果；本分支最终以 `0be51ca` 为父、单一提交（`git log master..HEAD` 1 条），未 push、未合入 master。
- 版本与措辞：ppppp 由 B4 的 `1.0.3` 升至 `1.1.0`；保留 B4「从 10 个启发式模板中选一个主模板…」句式，仅模板计数 10 → 11；保留 B4 填充规则 / 输出格式 / manual-only / argument-hint；新增场景表 ⑪ 行与易混淆判别句。原 QA 终验 PASS（含 F1 单点回归 PASS，0 Blocker / 0 Major / 0 Minor）针对 `d09b0c7` 初版；QA 第 2 轮（rebase 后，2026-12-29）：yyyyy 通过、CRE FINDINGS 2 Minor（F2 / F3，0 Major / 0 Blocker）；F2 / F3 已在本最终提交修正；QA 单点回归确认由验收人完成。
- 最终文件清单（相对 master `0be51ca`，8 个 = 7 修改 + 1 新增）：修改 `skills/ppppp/references/templates.md`、`skills/ppppp/SKILL.md`、`README.md`、`CONTRIBUTING.md`、`CHANGELOG.md`、`notes/designs/README.md`、`evals/cases.md`；新增 `notes/designs/2026-12-28-task-2-decision-list.md`（本 Spec，现入库）。
- 最终实测（rebase 后）：`skills/ppppp/references/templates.md` 269 行 / 10,410 bytes（master 249 行 / 9,017 bytes），目录 / 模板标题 / `text` fence 各 11、顺序 ①–⑪ 且闭合，①–⑩ 与 `git show master:skills/ppppp/references/templates.md` 逐字节相同（8,385 bytes，SHA-256 `9728b4d17f6ea71a53cacba042739630514332c84f7fec61a518d53f7e8f1df3`）；`skills/ppppp/SKILL.md` 全文 87 行 / 5,744 bytes（master 85 行 / 5,383 bytes），正文 79 行 / 5,283 bytes（`validate.body_line_count` / `body_byte_count`；master 77 行 / 4,922 bytes），description 150 字符，`metadata.version` 1.1.0；`README.md:43` 的 ppppp 行保留 B4 摘要并计数 11；`CONTRIBUTING.md:83` 仅 `249 → 269`（保留 `prompt-failure-modes.md` 401 行）；`evals/cases.md` 的 ppppp 版本 9 处全为 1.1.0、旧 1.0.3 不再出现（用例内容 / 条数不变）；`notes/designs/README.md` 27 行在 B6 与 Task #7 行后追加本 Spec 行（已定稿），master 索引行与脚注保留；active 产品文档（README / ppppp SKILL / templates）中 `10 个模板` / `10 个启发式模板` 0 处，`11 个模板` 2 处（SKILL.md:81、templates.md:3）、`11 个启发式模板` 2 处（README.md:43、SKILL.md:3）。
- 最终门禁（rebase 后实测；默认 `test_verify.py` 在 clean 工作树会缓存短路，实测以 `--force` 为准；提交后复跑以交付记录为准）：`uv run --no-project scripts/validate.py --strict` → 8 技能 0 error 0 warning（exit 0）；`uv run --no-project tests/test_verify.py --force` → Ran 108 tests，OK（skipped=2）（exit 0）；`git diff --check` 无输出（exit 0）。
- 未验证：未运行真实模型，未验证模板触发、效果与成本；未做安装分发与评测运行。
