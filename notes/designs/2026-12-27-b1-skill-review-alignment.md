状态：已定稿（Leader 2026-12-27 评审通过；含 3 项决定）

# B1 技能库审查口径对齐（P1-3 / P1-4 / P1-6 / P2-4）

- 日期：2026-12-27
- 档位：B 档（单仓；技能文档 / 角色提示词 / 生成物；无产品代码行为变更）
- 基线：`master` @ `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`（ahead 2，未 push）
- 工作区现状：两个未跟踪 Spec（`notes/designs/2026-12-27-bug-property-testing.md`、`notes/designs/2026-12-27-template-agents-v2-output-style.md`）保留不动；本 Spec 未跟踪，随 B1 更新。
- 依据：`C:\Users\lidon\AppData\Local\Temp\skill-library-review-assessment-20261227.md`（98 行 / 24,548 bytes / SHA-256 `347B742357CFBEF0CB1FB839A489CDED891C0A3696669B799AEE7B4386AC3B8F`，W57 只读复核，未改文件）。
- 用户已按 Leader 推荐确认全轮采纳（含 B1 的默认推荐项）；起草轮只出本 Spec 与 `notes/designs/README.md` 索引行待 Leader 评审；评审通过（2026-12-27）后进入实施，见 §4 与文末；不 commit/push、不联网、不新增依赖/费用。

## 0. 结论与范围

B1 只处理四项：**P1-3 yyyyy**、**P1-4 CRE 研究引用**、**P1-6 CRE 置信度口径**、**P2-4 CRE 清单过度刚性**。预计 **12 个现有文件**（含生成物；不新增源文件），约 **180–260 改动行**（以实施实际 diff 为准，低于 15 文件 / 500 行门槛，不再拆子批）。不涉及代码、脚本、测试逻辑、安装行为、依赖、平台或全局配置。

预算与既有偏好（已确认，不在 B1 重开）：P2-9 保留复杂度默认 8/12 阻断；P2-3 本轮无费用，仅留离线静态用例到后批；P2-1 短名不改；P1-3 归档只报告不执行；P1-1 不做平台适配文件。

## 1. 现状核对（报告行号按当前文件纠正）

| 项 | 报告/评估核对结论（当前 `d09b0c77`） | 设计的输入/现状依据（当前 file:line） |
| --- | --- | --- |
| P1-3 yyyyy 对象与归档 | **成立**；报告按旧行号，当前文件仍 51 行；yyyyy 自己写「通过后存档清理」，而 QA 角色写 QA 不做存档，存在跨角色冲突 | `skills/yyyyy/SKILL.md:3`（description 含「通过后存档清理」）、`:13`（未定义多个未归档 change 选择）、`:23`（测试全过 / 实现阶段复用条件含糊）、`:24`（SOLID 五大 + 迪米特 + 设计模式当门禁）、`:34`（自动存档清理）、`:41`（样例要求「本会话」测试）、`:49`（样例说「再归档」）；`README.md:43` 同旧承诺；`skills/role-factory/TEST.md:17` 断言「第 6 步存档清理真执行」；`skills/role-factory/references/roles/QA.md:17` 已写「存档 / 清理交 DevOps 或总管执行，QA 不做存档」；`flow.md` 无存档 / 归档语句，无冲突 |
| P1-4 CRE 研究引用 | **成立**；来源表与 P16 对 2608.02639 的「24 条约束下」表述不准确，且 2611.04169 被误挂到 P16/P22；P22 把检索注意力研究当长回合衰减的直接证据 | `prompt-failure-modes.md:38`（「24 条 verifier 约束逐条堆叠实测」）、`:39`（支撑列 P11、P16、P22）、`:44`（P22 归工程实践，注明文献未核）、`:232`（「实测在 24 条约束下」）、`:236`（「实测把堆叠约束重写」）、`:302,306,312`（P22 引用 2611.04169 并称注意力竞争是主因）；`:30,226` 的静态代理总声明已存在；`:40-42,252,264,270,276,288,300,324,330,338` 有争议/未核实/已核标注，复核后无新增误引（P24 已核且有争议） |
| P1-6 CRE 置信度 ≥80% | **成立**；活跃引用散布核心、README、QA、extended QA、角色生成物与自检样例，伪精确；当前 `version 1.4.7` | 80% / 置信度门禁命中：`skills/code-review-expert/SKILL.md:3`（description）、`:63`（流程步 6）、`:68`（标题）、`:70`（仅报 ≥80% 置信度）；`README.md:44`；`skills/code-review-expert/references/severity-calibration.md:70`；`prompt-failure-modes.md:401`（「置信度门禁」）；`skills/role-factory/references/roles/QA.md:27`；`references/roles/extended/QA.md:3`；`skills/role-factory/TEST.md:17`（第 13 条）；`TEMPLATE-roles.md:201`（由 QA core 生成） |
| P2-4 CRE 清单刚性 | **成立（部分）**；保留七维度与正确性/安全底线，只改过度刚性的判法 | `dimensions.md:3`（逐维度过筛不跳）、`:12`（分支覆盖一律要求 / 大量 mock 等于该动设计）、`:30`（金额是否用 float）、`:69`（核心路径须有日志/追踪点）、`:101`（七个维度都过筛了吗）；`CRE SKILL.md:61`（逐项过）、`:85`（输出契约）；`role-factory/QA.md:14`「七维度 + T1–T7 / P8–P25 全跑」需改为逐项考虑（明显不适用可一句说明） |

## 2. R1–R4 需求判据与改动方案

### R1 — P1-3 yyyyy 验收对象、测试范围、设计与归档

**判据（验收见 §6）**：
1. 多个未归档 OpenSpec change 时不得猜测、不得按最近修改挑选；停止并列清单请用户指定；用户给名称先校验存在；只有一个活跃 change 时可自动选；未确定对象前不进入验收。
2. 「测试全通过」必须按项目默认测试 / CI 门禁 / 影响测试范围判定并写明命令与范围；实现阶段真实通过的结果可复用，但须确认测试在最新改动之后、工作区 / 提交基线与当前一致、没有影响结果的后续改动；否则补跑。
3. 设计检查基于实际设计结果（职责清楚、依赖方向合理、抽象有必要、接口稳定等），不再把 SOLID 五大 / 迪米特 / 设计模式清单作为硬评分项；只拦明显问题。
4. 验收通过只报告「可归档」，不得自动改 / 删 / 归档文件；归档由 DevOps / 总管或用户按授权执行；与 `QA.md:17` 的 QA 只读、不做存档一致。
5. 同步 yyyyy description、README 技能表、TEST 相关断言与 role 生成物；不新增 AGENTS / TEMPLATE-AGENTS 交叉引用。

**改法（当前行号）**：
- `skills/yyyyy/SKILL.md:3` description：`（spec 变更或 openspec change，自动判断）` 改为「先判定对象（多个未归档 change 需用户指定）」语义；`通过后存档清理` → `通过后只报告可归档（不自动改 / 删 / 归档文件）`；其余触发条件与边界保留。
- `skills/yyyyy/SKILL.md:6` version `1.1.2` → `1.1.3`。
- `skills/yyyyy/SKILL.md:13` 替换为：
  > 先判定验收对象：若项目根存在 `openspec/` 目录（OpenSpec 实体标记），且 `openspec list` 列出未归档 change：只有一个时以它为验收对象；有多个时不得猜测或按最近修改挑选，停止并列出全部未归档 change 清单请用户指定；用户指定名称时先校验其在清单中存在（不存在则报告并停）；对象未确定前不进入验收步骤。存在 openspec/ 时归档落点按 OpenSpec 为 `openspec/changes/archive/`，但归档不是本技能动作（见第 6 步）。否则按通用 spec 变更验收。
- `skills/yyyyy/SKILL.md:23` 替换为：测试全通过按项目默认测试 / CI 门禁 / 影响测试范围取得实际结果并写明命令与覆盖范围，不用局部子集冒充全通过；实现阶段真实运行并通过的测试可复用，但须确认它跑在最新改动之后、测试时工作区 / 提交基线与当前一致、其后没有影响结果的改动；任一不满足、未运行过或只凭「应该没问题」必须补跑。文档代码对齐要求保留。
- `skills/yyyyy/SKILL.md:24` 替换为：检查实际设计结果（职责清楚、依赖方向合理、抽象有必要、接口稳定等）与明显坏味道 / 错误规范，**只拦明显问题**，逐行深审不属本技能范围；不把 SOLID 五大 / 迪米特法则 / 设计模式清单当硬评分项。
- `skills/yyyyy/SKILL.md:34` 替换为：`6. 验收通过只报告「可归档」（写明可归档范围与理由），不自动改 / 删 / 归档任何文件；归档由 DevOps / 总管或用户按授权执行。不要直接提交代码！`
- 样例同步：`:41` 的「本会话 <HH:MM> 实跑全绿」改为「在最新改动后（基线 `<hash>`）实跑全绿」；`:49` 的「深审后再归档」改为「深审后再决定是否归档（归档另由有权限者执行）」；`:48` 的「不改代码、不归档、不继续」保留。
- `README.md:43` 技能表摘要：删除「通过后存档清理」，改为「通过后只报告可归档（不自动改 / 删 / 归档文件）；归档另由有权限方执行」；其余描述保留。
- `skills/role-factory/TEST.md:17`（第 13 条）：第②项 `[[yyyyy]]` 由「三态，第 6 步存档清理真执行」改为「三态，第 6 步只报告可归档、不自动改 / 删 / 归档（归档另授权）」。同时第②项的 CRE 判据改为 R3 的证据门（见下）；①③与编号保留。
- `skills/role-factory/TEST.md` 新增第 **23** 条（接在第 22 条后，不改 1–22 编号）：人工核对 yyyyy 多 change / 用户指定校验 / 测试范围与复用条件 / 设计实际结果 / 只报告可归档 / QA 只读边界 / R3 证据门、R4 风险自适应以及 `TEMPLATE-roles` 同文。无 AGENTS / TEMPLATE-AGENTS 新引用。
- 不改：`QA.md:17` 已与新规则一致；`flow.md` 无归档 / 存档语句、无 80% 引用，保持不动。

### R2 — P1-4 CRE 研究引用校准

**判据**：`arXiv:2608.02639` 只按「24 条 verifier-checked instructions 中每次取 1–20 条堆叠、三种特定模型 / 该基准、约 96% → 最低约 20%、成对互斥驱动」引用，不能写成 24 条同时堆叠；`arXiv:2611.04169`（5 个 0.5–3B 模型检索注意力的有限旁证）从 P16/P22 映射与论证中移除，不得作为 P22 长回合衰减的直接证据；P22 若保留，降为工程判据 / 经验并标明非实测；复核其余引用静态代理 / 非实测 / 争议标识。

**改法（`skills/code-review-expert/references/prompt-failure-modes.md`，当前 401 行；均在原行内替换，不增删行，保持 AGENTS 引用行 78/151/212/286/377 行号与原文不变）**：
- `:38` 来源表行改为：`24 条 verifier-checked instructions` 中每次取 `1–20 条` 堆叠（**不是 24 条同时堆叠**），在 Claude Sonnet 4.6 / GPT-5-mini / Gemini 2.5 Flash 三种模型、该基准下 follow rate 约 96% → 最低约 20%，由成对互斥驱动；保留原摘要其余数字与「摘要级」标注（`§` 引用与 P16/P9 支撑列保留）。
- `:39` 来源表行支撑列改为「P11（有限旁证，仅检索注意力竞争）」；摘要补研究对象限制（5 个 0.5–3B 开源模型、检索任务的中性填充 vs 同格式竞争证据）与「**不能外推到 P16/P22、多轮指令衰减或一般技能执行**」；保留「已核、摘要级」口径。
- `:44` 工程实践行将 P22 标注为「工程经验判据，非实测；长上下文压缩的官方文档未逐一核实」，不把它列为论文实证支持。
- `:232` P16 判法句改为准确描述（同上 1–20 条、三模型 / 该基准、96% → 最低约 20%、成对互斥驱动）；「24 条约束下」删除；其余判法、故障模式、互斥对与 Major 判定保留。
- `:236` P16 改法要求给「该文摘要口径、其模型 / 基准下」限定，避免把「约 11 点回补」写成普遍实测事实；「合并带条件约束」核心保留。
- `:302` 标题改为 `### P22 长回合指令衰减（工程判据，非实测）`；`:306` 删去「注意力竞争是主因、长度不是（arXiv:2611.04169）」，改为「本项是工程经验判据，非模型实测结论；不得用检索注意力研究充当直接证据」，保留检查点判法与适用范围；`:312` 来源改为「工程经验判据（非实验验证）；长上下文压缩的官方文档（未逐一核实）」。
- 其它引用复核结论：`:30` 静态代理总声明、`:226` P16–P25 静态可执行总声明保留；P16 已有「静态代理判据，非实测」；P17/P18/P19/P21/P24/P25 的「结论有争议 / 未逐一核实 / 工程实践」标注已足够；`:401` 的「置信度门禁」字样随 R3 改为「证据门禁」；不新增引文、不做新外部检索。
- 不改 `:78,151,212,286,377` 的任何字符；不触及 `TEMPLATE-AGENTS.md` / `AGENTS` 引用。

### R3 — P1-6 用证据门禁替换「置信度 ≥80%」

**判据**：确认问题必须有可核查证据（具体位置 + 因果链 + 可复现 / 可核实证据）；证据不足的高风险疑点有位置与触发条件时标「待确认」并写明缺失证据（按后果 / 受保护主题规则降档保留）；不可证实的猜测不报；删除所有活跃 `≥80%` / 置信度门禁引用，不引入新的数字阈值；三档定级与受保护主题规则保留。

**统一替换语义（各处按长度压缩，不放宽）**：
- **确认问题**：`file:line`（文档为行号 + 引用 + 判据编号）+ 因果链（触发条件 → 错误结果 / 影响）+ 可复现 / 可核实证据（命令输出、测试、最小复现、源码 / 文档原文对照）。
- **高风险疑点**：位置 + 触发条件 + 缺失证据 → 标「待确认」；按后果与受保护主题规则降档保留，不伪装为结论。
- **不报**：无法给出可核查证据的猜测；与事实矛盾或无法定位的问题。文档类仍需给具体改法（受保护主题可写「待确认」并说明验证点）。

**具体文件 / 行**：
- `skills/code-review-expert/SKILL.md:3` description：`仅报 ≥80% 置信度问题并分 Blocker/Major/Minor 三档` → `按可核查证据门禁只报有证据的确认问题（位置、因果链、可复现 / 可核实证据），高风险疑点标待确认，分 Blocker / Major / Minor 三档`（同段其余文字保留；description ≤1024 由 validate 检查）。
- `skills/code-review-expert/SKILL.md:63` 流程步 6：改为 `**证据门禁** — 逐条核位置、因果链与可复现 / 可核实证据，确认才报；高风险疑点标待确认。`
- `skills/code-review-expert/SKILL.md:68-74` 整段替换为「证据门禁（核心）」：标题 `## 证据门禁（核心）`；首句 `**只报可核查证据支持的真实问题，不设主观置信度百分比门槛。**`；`确认问题` 定义（位置 + 因果链 + 证据）；文档类保留行号 + 原文引用 + 判据编号 + 具体改法，受保护主题例外保持；`高风险疑点` 定义（位置 + 触发条件 + 缺失证据 → 待确认，降档保留）；`不可证实的猜测不报`。保持 7 行结构（68–74）不增删行，再保留 :76 的四条补充口径与 :78 受保护主题规则原文。
- `skills/code-review-expert/SKILL.md:85` 输出契约：追加「依据须含确认问题的可核查证据；高风险疑点标「待确认」并写缺哪项证据。」
- `skills/code-review-expert/references/severity-calibration.md:70`：`违反 ≥80% 置信度门禁` → `属无证据链的推测，违反证据门禁`；三档锚点与受保护主题原文不动。
- `skills/code-review-expert/references/prompt-failure-modes.md:401`：`置信度门禁` → `证据门禁`。
- `README.md:44`：CRE 摘要 `只报 ≥80% 置信度问题并分 Blocker/Major/Minor 三档` → `按可核查证据门禁只报有证据的确认问题（高风险疑点标待确认），分 Blocker/Major/Minor 三档`。
- `skills/role-factory/references/roles/QA.md:27`：替换为「定级：按 `[[code-review-expert]]` 的 Blocker / Major / Minor；只报有可核查证据的确认问题（位置 + 因果链 + 可复现 / 可核实证据），证据不足的高风险疑点标待确认；不以主观置信度百分比作门槛。「我会写成另一种样子」不是缺陷；不确定项要标注。」
- `skills/role-factory/references/roles/extended/QA.md:3`：③「每条带 ≥80% 置信度」→「每条有可核查证据（位置 + 因果链 + 可复现 / 可核实证据）或标待确认」。
- `skills/role-factory/TEST.md:17` 第 13 条②：CRE 判据从「只报 ≥80% 置信度」改为「证据门禁：确认问题须位置 + 因果链 + 可复现 / 可核实证据；高风险疑点标待确认；三档与受保护主题保留」；`TEST.md` 新增第 23 条同时断言（见 R1）。
- `TEMPLATE-roles.md`：只由 `build_roles.py` 重生成，QA core 改动带来 :201 条目同步；不手改。
- 版本：`code-review-expert/SKILL.md:6` 1.4.7 → **1.4.8**；`skills/role-factory/SKILL.md:5` 1.28.0 → **1.28.1**；`skills/yyyyy/SKILL.md:6` 1.1.2 → **1.1.3**（均按仓内继续递增惯例；如 Leader 要 CRE 用 minor 1.5.0，另改两处版本号即可，本 Spec 推荐 patch）。
- 不把 80% 换一种百分比或阈值；`change-linter` 中 Bandit 的 confidence 级别与本项无关，不改。
- 同步核对：其它活跃文件如 `prompt-failure-modes.md` 的 `:30/:226` 静态代理声明、`README` 等；实施前/后 grep `80%|置信度门禁|置信度 ≥` 在 B1 范围内为 0（历史 CHANGELOG、旧 notes、change-linter 置信度参数除外）。

### R4 — P2-4 dimensions 清单风险自适应

**判据**：七维度仍逐项考虑，但明显不适用可一句「不适用＋原因」说明，不强制每次完整长流水账；分支覆盖只在语言 / 工具支持且与风险相称时要求；大量 mock 作为风险信号而非「必须动设计」；核心路径日志 / 追踪按可观测性架构、日志策略、数据敏感性判断；金额浮点约束限定在账务 / 持久化精确语义；正确性、安全、真实输入测试、不可验证标注等底线保留；自检 / 输出契约可核对。

**改法（`skills/code-review-expert/references/dimensions.md`，当前 111 行）**：
- `:3` → 「逐个维度考虑，不跳过维度。某个维度在本项目明显不适用时，可用一句『不适用＋原因』说明，不强制逐项展开成长流水账。」
- `:12` → 保留测试完整性 / 全部通过 / 真实输入要求；改为「分支覆盖是相应语言 / 项目工具支持且与风险相称时的检查项，不作为所有语言 / 仓库统一强制。大量 mock 是依赖过复杂或测试边界可疑的风险信号，提示核对真实依赖、契约与测试层次，不直接等同于『必须动设计』。」
- `:30` → 「账务 / 持久化精确语义的金额不得用二进制浮点替代精确表示，应使用 Decimal 或整数分；只有明确可容忍误差的场景才可用 float，并说明精度边界；datetime 时区规则保留。」
- `:69` → 「核心业务路径与异常捕获处按可观测性架构、日志策略与数据敏感性判断日志 / 追踪需求；关注失败原因、关联标识与可操作事件，不要求每个分支都加日志；正常分支不得记 WARN / ERROR；敏感信息禁入日志保留。」
- `:101` → 「七个维度都考虑了吗？明显不适用的维度是否用一句『不适用＋原因』说明，而不是跳过或强行展开？」
- `:109` → 「每条确认问题是否给出了可核查证据（具体位置 + 因果链 + 可复现 / 可核实证据）？高风险疑点是否标了待确认与缺失证据？」
- `skills/code-review-expert/SKILL.md:61`：`代码对三层范围按七维度逐项过，不跳维度` → `代码对三层范围按七维度逐项考虑（明显不适用可一句说明），不跳维度`。
- `skills/code-review-expert/SKILL.md:85` 输出契约证据门措辞已由 R3 同步。
- `skills/role-factory/references/roles/QA.md:14`：完整版 `七维度 + T1–T7 / P8–P25 全跑` → `七维度 + T1–T7 / P8–P25 逐项考虑（明显不适用可一句说明）`；简化版、其他规则不动。
- `TEMPLATE-roles.md` 由生成器同步；`TEST.md` 第 23 条加入核对（见 R1）。
- **保留不删**：真实测试输入、安全 / 密钥、测试全部通过、金额精确语义、核心路径可观测性、证据门禁、受保护主题等原有底线；不把「风险自适应」写成「可跳过」。

## 3. 行为变化清单（用户已按推荐确认，B1 无新增偏好冲突）

| # | 原版 → 新版 | 影响 | 确认 |
| --- | --- | --- | --- |
| 1 | yyyyy 通过后「存档清理」（`SKILL.md:34`、description、`README.md:43`、`TEST.md:17`）→ 只报告「可归档」，不自动改 / 删 / 归档；归档由 DevOps / 总管 / 用户授权执行 | 与 `QA.md:17` 一致；不自动写文件；不会误归档 | **已确认** |
| 2 | yyyyy 多个未归档 change 无选择规则 → 必须列清单请用户指定；用户名称校验存在；仅单一活跃可自动选；未定对象前不验收 | 防止错验 / 误归档；未指定前停下 | **已确认** |
| 3 | yyyyy 测试全通过 / 复用条件含糊 → 按项目默认测试 / CI 门禁 / 影响测试范围，写明命令与范围；复用须在最新改动后、工作区 / 提交基线一致、无影响结果的后续改动 | 防旧测试 / 子集冒充全通过；补跑条件明确 | **已确认** |
| 4 | yyyyy 把 SOLID 五大 / 迪米特 / 设计模式当硬评分 → 检查实际设计结果（职责、依赖方向、抽象必要性、接口稳定等） | 减少形式化打分；保留只拦明显问题 | **已确认** |
| 5 | CRE 以「≥80% 置信度」作门槛 → 证据门禁（确认问题 = 位置 + 因果链 + 可复现 / 可核实证据；高风险疑点 = 位置 + 触发条件 + 缺失证据 → 待确认；猜测不报） | 去掉不可核查的百分比；保留三档、受保护主题、错误披露 | **已确认** |
| 6 | CRE 来源表 / P16 把 2608.02639 写成 24 条同时堆叠，把 2611.04169 挂到 P16/P22 → 按摘要准确限定（24 条候选每次取 1–20 条、3 模型 / 该基准、96% → 最低 20%、成对互斥）；2611 只作 P11 检索注意力竞争有限旁证并注明不能外推；P22 降为工程判据 / 经验，删除 2611 支持 | 修正外部证据强度；P16 / P22 判法及改法保留但不再误引 | **已确认** |
| 7 | dimensions 一律强制分支覆盖 / 大量 mock = 该动设计 / 所有金额 float 禁止 / 每核心路径必加日志 / 每次完整长流水账 → 按语言 / 工具 / 风险 / 可观测性策略 / 精度语义 / 可适用性判断；不适用一句说明 | 减少机械误报与长报告；保留正确性 / 安全底线 | **已确认** |
| 8 | 关联引用同步：README:43/44、QA.md:14/27、extended/QA.md:3、TEST.md:17 + 新增第 23 条、TEMPLATE-roles 生成物；版本 1.1.3 / 1.4.8 / 1.28.1 | 保持单源、测试断言和文档一致 | **已确认（同步项）** |

## 4. 范围、文件清单与行数预估

| # | 文件 | 当前行数 | 计划改动位置（当前行） | 归属 |
|---:|---|---:|---|---|
| 1 | `skills/yyyyy/SKILL.md` | 51 | `:3,6,13,23,24,34,41,49` | R1 |
| 2 | `README.md` | 96 | `:43`（yyyyy）、`:44`（CRE 置信度） | R1/R3 |
| 3 | `skills/code-review-expert/SKILL.md` | 136 | `:3,6,61,63,68-74,85` | R3/R4 |
| 4 | `skills/code-review-expert/references/prompt-failure-modes.md` | 401 | `:38,39,44,232,236,302,306,312,401` | R2/R3 |
| 5 | `skills/code-review-expert/references/severity-calibration.md` | 125 | `:70` | R3 |
| 6 | `skills/code-review-expert/references/dimensions.md` | 111 | `:3,12,30,69,101,109` | R4 |
| 7 | `skills/role-factory/references/roles/QA.md` | 51 | `:14`（R4）、`:27`（R3） | R3/R4 |
| 8 | `skills/role-factory/references/roles/extended/QA.md` | 7 | `:3`（R3） | R3 |
| 9 | `skills/role-factory/TEST.md` | 29 | `:17`（第 13 条 R1/R3）+ 新增第 23 条 | R1/R3/R4 |
| 10 | `skills/role-factory/SKILL.md` | 106 | `:5`（版本 1.28.0 → 1.28.1） | 同步 |
| 11 | `TEMPLATE-roles.md` | 281 | 由 `build_roles.py` 重生成（QA core `:27` 变化） | R3/R4 生成物 |
| 12 | `CHANGELOG.md` | 111 | `## 未发布` 顶部新增 B1 条目 | 同步 |

- 合计 **12 个既有文件**，无新增源文件；预计 **约 180–260 改动行**（替换前后合计；实施时实测）。`scripts/*.py`、`tests/*.py`、`flow.md`、`README` 除上述两行之外的其它行、`QA.md:17`、`CONTRIBUTING.md`、`skills/role-factory` 其它 references/角色、`code-review-expert` 其它 references、其它技能、全局文件与已装副本均不改。
- 不改 `README.md:53` 的「7 个技能」与 `install-toolchain` 技能数（属 B2 P2-2）；不修 B0 交叉引用；不改 `change-linter` 等其它技能。
- 版本递增：`yyyyy` 1.1.2 → **1.1.3**；`code-review-expert` 1.4.7 → **1.4.8**；`role-factory` 1.28.0 → **1.28.1**（均按当前仓库惯例补丁递增；CHANGELOG 记录实际字段；若 Leader 对 CRE 选 minor 1.5.0，另改版本与条目两处，方案其余不变）。

## 5. 现有 AGENTS / TEMPLATE-AGENTS 交叉引用清单（B1 不改、不新增）

只读 `git grep` 结果（基线 `d09b0c77`，不含历史 CHANGELOG / 旧 notes）：

- **`AGENTS §` 直接引用**：
  - 生成物 `TEMPLATE-roles.md`：`:35` §4；`:58,124,173,225,253,281` §7；`:66,119,161,162,186,209` §3（逐条来自下方角色 core，只重生成、不手改）。
  - `skills/role-factory/references/roles/总管.md:31`（§4）、`:54`（§7）；`Leader.md:7,60`（§3）、`:65`（§7）；`DevOps.md:36,37`（§3）、`:48`（§7）；`QA.md:12,35`（§3）、`:51`（§7）；`助理.md:27`（§7）；`BotBuilder.md:27`（§7）。
  - `skills/role-factory/references/flow.md:179`（§3）；`skills/role-factory/TEST.md:27`（指针中 §7）、`:29`（`TEMPLATE-AGENTS.md` §3 与 §3）；`tests/test_verify.py:568`（§3 注释）。
- **`TEMPLATE-AGENTS` / `TEMPLATE-AGENTS.md` 直接引用**：`README.md:13,65`；`CONTRIBUTING.md:12`；`skills/code-review-expert/SKILL.md:20,27`；`skills/code-review-expert/references/prompt-failure-modes.md:78`（§1）、`:151`（`TEMPLATE-AGENTS.md` 无节号）、`:212`（§1）、`:286`（§5）、`:377`（§2/§5）；`skills/install-toolchain/SKILL.md:285,287`。
- **同为 AGENTS 交叉但非 `§`/`TEMPLATE-AGENTS`（同样不触碰）**：`skills/role-factory/SKILL.md:79`、`references/flow.md:10,197`、`references/binding.md:9,27`、`scripts/build_roles.py:5,40`、`references/backends/{dsh-agent-teams-plugin.md:46,openbot.md:54,73,orca.md:15,22}` 等的工作区 `AGENTS.md` 指针；角色 core 的 `AGENTS §7` fallback 指针见上。
- 历史：`CHANGELOG.md` 里旧条目与旧 `notes/designs/*.md` 中的字符串保留；本次新 Spec 自身引用不属产品规则。

**B1 如何避免触碰**：
- 所有列出的 B1 编辑行的清单见 §2/§4；`prompt-failure-modes.md` 五处 AGENTS 引用行 `:78,151,212,286,377` **不编辑、不删除**；R2/R3 只在其他行原位改字，且保持 38/39/232/302/306/312/401 的全文行数不变，使这些引用行号也不漂移。`flow.md` 不改；`QA.md:17` 不改。
- `code-review-expert/SKILL.md:3` 曾是需要裁定的同行边界：该 description 同一行含通用文档类型枚举 `AGENTS.md` / `TEMPLATE-*.md`（并非 `AGENTS §` / `TEMPLATE-AGENTS.md` 规则引用），但 P1-6 要求改同一行的 `≥80%` 句。**Leader 已批准**只替换 80% 子句、保留该枚举逐字不动（操作 / 审查对象，不是规则引用），不改该行其它文字，不新增任何 AGENTS 引用。
- B1 不执行任何 AGENTS 交叉引用清理，那是 B0 的独立子批；B0 可在 B1 后处理并保留 B1 内容。实施前先记录 `git grep` 基线，实施后以 `git diff -U0` 复核新增行 **0** 条匹配 `AGENTS[^ ]* §` / `TEMPLATE-AGENTS\.md`，且上述旧引用行文本未变；`TEMPLATE-roles` 只由 `build_roles.py` 重生成，若 line 数变化不得把引用行改字。

## 6. 验证与验收门槛（实施轮已执行；QA 独立终验另做）

1. 实施前记录 `git rev-parse HEAD`（`d09b0c77…`）和工作区；确认两份未跟踪 Spec 保留不动。
2. 每项改动按 R1–R4 的「旧文→新文」实现；实施后：
   - `uv run --no-project scripts/validate.py --strict` → 期望 8 技能 0 error / 0 warning（含 description ≤1024、引用存在、TEST 编号连续）。
   - `uv run --no-project tests/test_verify.py` → 67 tests OK（skipped=3；实跑 64）；**不跑 `tests/test_install.py`**（需 npx + 网络，B1 不改安装行为）。
   - `git diff --check` 无输出。
   - 重新运行 `uv run --no-project skills/role-factory/scripts/build_roles.py` 两次/只读 render 比对：两次 hash 相同，`TEMPLATE-roles.md` 与 render 逐字节一致；记录角色 UTF-16 前后字数（TEST 第 10 条）与 description ≤2000。
   - `git diff --name-only` 仅 §4 的 12 个文件 + `notes/designs/README.md` 索引行（Leader 决定 3）；`git diff -- scripts tests` 为空；`git status --short` 仅预期改动 + 两份未跟踪 Spec（保留不动）+ 本 Spec（更新状态），不改其它路径。
3. 内容 grep：
   - `skills/code-review-expert`、`skills/role-factory`、`README.md`、`TEMPLATE-roles.md` 中（排除历史 CHANGELOG / 旧 notes 与 change-linter 的 Bandit confidence 字段）无 `≥80%`、`80% 置信度`、`置信度门禁` 残留；`prompt-failure-modes.md` 无「24 条约束下」「2608…同时堆叠」错述；`2611.04169` 仅出现在来源表有限旁证行，P16/P22 无该文引用；P22 标非实测/工程判据。
   - yyyyy / README / TEST 中无 `通过后存档清理` / `第 6 步存档清理真执行` 旧承诺；出现「可归档」「不自动改 / 删 / 归档」；SOLID 不再作为硬性评分项；`tests/test_verify.py` 仍为原样（不改测试代码）。
   - `TEMPLATE-roles.md` 的 QA 条目与 QA core 同文；`TEST.md` 1–23 编号连续。
4. AGENTS 红线复核：before/after `git grep -nE 'AGENTS[^\n]{0,12}§[[:space:]]*[0-9]|TEMPLATE-AGENTS'`（排除历史）比较，计数和内容均不得新增；旧引用行未修改；`git diff -U0` 的新增行不得含 `AGENTS §` / `TEMPLATE-AGENTS.md`；B1 不触碰 B0 清理。
5. 验收：实施交付后由 **QA · coding-skills** 用 `[[yyyyy]]` + `[[code-review-expert]]` 完整版终验（R1–R4、§4 行为清单、§5 引用红线、门禁/字数/生成物）；任一红/门禁失败退回修复并重开，不静默跳过或删测试；QA PASS 后 commit 仍需用户逐次授权，**push 另行授权**；本轮自证不跑联网测试。

## 7. 风险、回退与未决项

- **B0 清理与 B1 重叠**：B1 不改任何现有 AGENTS/TEMPLATE-AGENTS 交叉引用，也不新增；B0 另批清理现有引用。两批触及相同文件（CRE SKILL、prompt-failure、role-factory 角色/生成物、README 等）时必须串行：先 B1 完成并验收，B0 再基于当时 HEAD 修改，保留 B1 的规则文本；若 B0 先行，B1 需重读并避免把引用写回。B0 清理范围不在本 Spec 的内置任务。
- **同行冲突（Leader 已裁定）**：`CRE SKILL.md:3` 的 description 既有通用 `AGENTS.md` / `TEMPLATE-*.md` 文档类型枚举，P1-6 又要改同行 80% 子句；按 Leader 决定只动 80% 子句、保留枚举逐字不变，其余文字不动。
- **引用漏改/错引**：P1-4 若只改一处会留下 2611→P22 的残留；用 §6 grep 验证 `2611` 仅有限旁证、P16 三模型措辞准确；P22 删除 2611 直接证据后不再声称实证结论。`P1-6` 必须覆盖 TEMPLATE-roles 生成物（`TEMPLATE-roles.md:201`）与 `prompt-failure-modes.md:401`，否则残留 80% 字样。
- **行号漂移**：R2 和 R3 在 prompt-failure 全部同一行替换；§5 的 AGENTS 引用行保持原行号；CRE SKILL description 同行修改保持行数；失败时用 `git diff -U0` 对齐检查。
- **语义漂移/过度删规则**：P2-4 不把「风险自适应」写成「可跳过」；R4 保留真实测试输入、安全、测试全通过、金额精确语义、核心路径可观测性、三档与受保护主题；y yyyy 不自动归档需要同步 `QA`/`README`/`TEST` 并保持与 `QA.md:17` 不冲突。
- **未核实/边界**：本轮不做外部检索；`httpx2` 版本、新论文外部状态未复核（不在 B1 判据中新增）；`P22` 保留为工程经验判据，若用户要求更强证据需另开验证。B1 不引入新偏好；P2-9 8/12、P2-3 无费用、P2-1 短名、P1-3 归档只报均按已确认推荐沿用。
- **回退**：实施失败或 QA 打回时，仅按本次 12 文件清单恢复基线 `d09b0c77` 内容（`TEMPLATE-roles` 可重生成），并撤回 `notes/designs/README.md` 的 B1 索引行、回退本 Spec 状态；无代码/数据/依赖/配置副作用。
- **已决（Leader 2026-12-27 评审通过）**：① `CRE SKILL.md:3` 同行文档类型枚举（`AGENTS.md` / `TEMPLATE-*.md`）允许保留、逐字节不变，仅做 ≥80% 子句的最小局部替换，不改该行其它文字；② 采用补丁版本（yyyyy 1.1.3 / code-review-expert 1.4.8 / role-factory 1.28.1），CHANGELOG 未发布顶部新增 B1 条目；③ 增加 TEST.md 第 23 条（接在第 22 条后，编号连续），第 13 条按本 Spec 同步；另同步 `notes/designs/README.md` 索引行并更正本 Spec §4 的 `SKILL.md` 行数为实测 106；除此之外无用户偏好待拍板。

## 8. Review 要求 → 本 Spec 落点

| 要求 | 落点 |
| --- | --- |
| 目标/基线/问题 R1–R4 与改动方案 | §1、§2 |
| 行为变化清单与确认 | §3 |
| 范围与文件/行数预估 | §4（12 文件、约 180–260 行） |
| 验证方式（门禁/生成物/字数/红线/QA） | §6 |
| 风险/回退/未决 + B0 串行 + 已确认偏好 | §7 |

> 实施轮（2026-12-27，Leader 评审通过后）：按 §4 的 12 个文件实施，另更新本 Spec 与 `notes/designs/README.md` 索引行；不改脚本 / 测试 / 安装行为 / 全局文件，不联网、不 commit/push。

> QA 第 1 轮修复补记（2026-12-28）：B1 清理 yyyyy 旧归档承诺时遗漏了同批 `skills/code-review-expert/SKILL.md` description 的「闸门式验收（只判能不能收、能不能发，通过后存档清理）」旧口径（F4 Major）。已将括号改为「不自动归档；通过后只报告可归档结论，归档另由有权限者执行」；CRE 版本保持 1.4.9（B3 已升至 1.4.9），不改证据门禁 / 动作权限 / 维度口径，不新增脚本或依赖。活跃源码 grep `通过后存档清理|第 6 步存档清理真执行` 归零（本 Spec 与历史 CHANGELOG 的旧文除外）；validate --strict 8/0/0、test_verify --force 104 tests OK（skipped=2）。本批仅补这条文档遗漏，其余 B1 成果不变。
