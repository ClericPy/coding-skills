# 落地流程（role-factory）

## 0 backend 与命名

- **backend**：默认 generic（`backends/default.md`）；用户明确说 Openbot 才读 `backends/openbot.md`；DSH legacy 读 `backends/dsh.md`；DSH AgentTeams（`dsh-agent-teams` 插件）读 `backends/dsh-agent-teams.md`；Multica 读 `backends/multica.md`。工具名、字段限制、调用顺序都在 backend 文件，本文件只写通用动作。
- **name（严格，大小写敏感）**：默认 `<Role>`（通用角色裸名，如 `QA`、`Leader`——「通用」只有一个，不加后缀），仅项目副本加 `· <project>`（如 `QA · coding-skills`，`<project>` 取副本所属分组名，英文小写 kebab）；`<project>-<Role>` 只留作旧身迁移说明，不再作新建格式。新增角色先由用户拍板定名并定它属通用还是项目，再按同一格式加入 `scripts/build_roles.py` 的 `ROLE_ORDER` 与 README 技能表。不匹配就报错并给合规候选，不自动改名；用户坚持自定义名时需显式确认并记录。Multica 例外：裸名 `<Role>`，见 `backends/multica.md`。
- **title**：给人看的极短职责，≤6 汉字，不复述 `name`（如「接单分派核验」「独立审查」「实现提交运维」）；**section**：分组名，取值只有三种——`通用`（通用角色，含 Leader / DevOps / QA）、`<project>`（该项目副本）、`待下线`（退休身）；`name` 的后半段与 `section` 取同一个词，不另起修饰名。
- **频道**：建团队流程**不建**（硬禁止）；仅用户点名「要群 / 频道」时建，建前说明成本并等确认。理由与流程见 §13。
- **退休名**：`<Role> · 待下线`（section 取「待下线」），不再用 `retired-*` 写法；旧身先按它所在分组改成这个，再挪「待下线」。名字已被占（同一角色连续换届、旧身未删）时按 §1 问用户，不自动加序号。
- **description**：职责摘要 + `完整规则见工作区 AGENTS.md` 指针 + 「临时目录」附加行，≤2000 字（本技能通用上限）；摘要取 core 首个正文行，不另写；backend 有更小限制时以 backend 为准。
- **core + extras**：`roles/<Role>.md` 是 core，加附加行后作为 `description`；`instructions` = description + 可选 `roles/extended/<Role>.md` + 来源行（来源行最后）。extras 可选，不影响 core 单块独立可用。
- **旧名迁移**：`退休·总管`、`Name 总管` 等不符合新格式的旧名只在 DSH legacy 下临时保留（`总管` 本身已合规，不属此类）；新建/换届默认用严格名。

### 语言白名单（判定依据＝用户对话语言）

| 对象 | 处理 | 中文对话 | 英文对话 |
| --- | --- | --- | --- |
| 角色名 / 标题 / 正文称呼 | 译 | 总管 / Leader / 助理 | Manager / Architect / Assistant |
| `QA` / `DevOps` / `BotBuilder` | **不译** | 原样 | 原样 |
| 侧栏分组 | 译 | `通用` | `General` |
| 项目副本名 | 不译（英文 kebab） | `coding-skills` | 同 |
| `name` 的 Role 段 | 用该语言定稿名 | 通用 `总管`、`Leader`；项目副本 `coding-skills-Leader` | 通用 `Manager`、`Architect`；项目副本 `coding-skills-Architect` |
| 路径 / 命令 / 字段名 / 代码标识 | 不译 | 原样 | 原样 |

不译项必须写进白名单：翻译 `QA` 会让同一角色在两种语言下叫两个名字，查重与换届都会错开。

## 1 查重

- 按 backend 列出现有角色，报三类：同名、同 section、职责与其他角色重叠。
- 如果 backend 不查重，本技能必须前端查重；仅大小写差异也算候选，非必要不建同名副本。
- 已有同名 → 问「覆盖 / 换名新建 / 跳过」，默认跳过，不默认覆盖。
- 同 section 已有人 → 说明职责差异，问是并行还是合并。
- 没有列出工具 → 写明无法查重，不假装查过。

## 2 覆盖前

1. **备份（主路径）**：按 backend 读取旧角色资料，把旧 instructions 原文存成 `role-<name>-<时间戳>.md` 放系统临时目录，回复里给路径。读不到完整原文时，让旧身 / BotBuilder 提供原文，不凭摘要重建。
2. **说明**：明确写「覆盖会替换全部指令，不是追加」。
3. **确认**：用户从「覆盖 / 新建 / 跳过」里选一个，没选不动。

## 3 裁剪清单

只改这三处：

- 项目路径与仓库名（把模板里的泛称换成真实仓库）。
- 专属边界：本团队禁止的动作、必跑的门禁命令、发布面约束。
- 模型与 effort（按任务复杂度给建议）。

不动：硬边界编号、检查清单结构；分工表述变更须由总管记账。

## 4 合并与拆分

- **默认分开**：Leader 管需求与需求评审，方案与架构归 DevOps（需求 → 评审 → 方案 → 评审），并调度本项目的 DevOps / QA；≤1 文件且无契约影响的改动允许合一，须在交付里记明。
- 需要再拆时（Review 要更快、或需求调研与方案评审节奏差很远），把两个评审视角拆成两个 Bot；人手不足时一个 Bot 兼两个视角。拆的代价是两套输入都要读（需求 + 代码 / 既有实现），要在交付里说明。
- **产出方与验收方绝不可合**：自己写、自己审、自己通过，等于没有验收。
- **改动分档只看规模**：A/B/C 由 Leader 判（口径见 `roles/Leader.md`「改动分级」）；分档只决定走不走 Spec 流程，不改变谁验收、也不放宽门禁。

## 5 提交纪律（先评审 PASS 再提交，不新增角色）

1. 开发改完**不提交**：只跑门禁，留命令原文与输出。
2. 评审审**未提交的 diff + 本次门禁输出 + Spec**，不看已提交的历史；作者写的解释与自我评价不进审查输入，需要时回查 diff 或 Spec 本身。
3. **PASS 之后开发才提交**：DevOps 唤醒 `[[ccccc]]` 技能生成提交信息（前缀只用固定词、粒度宁粗勿碎、单次新增 >500 行在 Body 说明「为何不拆」、只做普通提交、不 push、不 force）；技能不可用才按仓库既有约定，并在交付里注明「ccccc 未唤醒」。
4. 推送前由总管核证据，并在账本先记一行（目标分支、提交 hash、证据指针、时间、结果）；推送后核对远端回执再销账。push 是本流程唯一不可逆点：先记账本，再动手。

## 6 换届（复活 / 重生）

- **触发词**：换届、焕新、复活、重生、转生、换代、重刷、交接换代。必须指名对象（如「给 coding-skills 的 QA 换届」「把总管复活」）；只说词不说对象时先问一句，别乱动。
- **为什么**：会话过长会变慢（上下文每轮重发、折叠会丢细节）。换届 = 保住记忆与交接，换一个新会话。
- **流程（通用动作；工具名见 backend）**：
  1. **腾名字**：旧身改退休名（`<Role> · 待下线`；backend 无 section 时按该 backend 的退休写法），再挪进「待下线」；改名必须做，挪分组不释放名字。backend 不查重时，本技能在 §1 保证唯一。
  2. **建新身**：建同指令的新角色；记忆迁移按 backend（能搬文件的搬，不能跨 agent 的由旧身写摘要、新身重建）；权限 / 负责人身份由用户在平台给。
  3. **交接摘要由旧身写**（BotBuilder 不编内容——它不知道对方在做什么）：在做的、最近刚做完的、待授权项、当前仓库 HEAD 与未推提交、必要记忆。**不要另写「精华条目」**：与被交接方原有条目近义不重合，机械删会丢边界。
  4. **收尾**：权限 / 负责人由用户给；删除按 backend（有 owner 审批的走审批，只能 GUI 删的让用户删）。Bot 侧没有通用删除工具。
- **会话卡或过大**：≥2 MB 先建议「重启（= 新起一段，若平台支持）」——首选让用户在平台用「新起一段」（同一个角色、指令与记忆不动，旧 part 仍可读；正在干活时先停或等它做完）；`≥4 MB`、用户主观觉得卡、或要换指令 / 换模型 / 彻底重来 / 删旧身，才走换届四步。阈值与体检口径见 §7。
- **红线**：建 / 改 / 删 / 设权限的权限由平台给；没有权限就报缺口，不绕路。平台特定红线见 `backends/<backend>.md`。

## 7 体检

- **backend-specific**：会话体积、状态读取、删除方式按 `backends/<backend>.md`；没有对应能力就说明「本环境不支持体检」，不猜、不自造指标。
- **模板漂移（通用）**：按 backend 读现有角色的 `description` / `instructions`，比四项——①来源行版本等于 `SKILL.md` 的 `metadata.version`；②标题与角色文件一致（改过名的旧身单列，不算漂移但标出来）；③description 含临时目录附加行、instructions 末尾有来源行；④项目裁剪值（仓库路径、分组、门禁命令）仍指向本项目。只报差异，一致写「无漂移」；不改指令、不重建。
- **何时跑**：用户说「看下谁卡了 / 谁的会话太大 / 该不该换届 / 看下有没有过期指令 / 谁的模板落下了」，或被点名时；不设定时巡检。理由：单次判断再准也会累积误差，只做按需的一次判断，不换成轮询保新鲜。

## 8 角色绑定清单

每份交付附一块，缺项写「不适用＋原因」；字段含义见 `binding.md`：

```text
角色：<Role>
identity: name / title / description(摘要 + 指针 + 附加行, ≤2000) / initialMessage / avatar / section
instructions: description + optional extended/<Role>.md + source -> AGENTS.md / CLAUDE.md / instructions
source: role-factory v<版本> · roles/<Role>.md
intelligence: provider / model / effort / backupModels / account
boundary: access / permission / computerUse / notifications
capability: skills(revision) / MCP / browser profile
memory: essential / searchable / tables / vault / API keys
triggers: routine / webhook / await_event
collaboration: channel / lead / channel instructions / tasks / messages
delivery: artifacts / tools / self-check
preconditions: tools / credentials / grouping / model-effort / degradation
```

- **允许 / 禁止** 用角色硬边界填，不另写一套。
- **前置条件**：缺工具 / 凭据 / 分组 / 模型时，写「报缺口停下」还是「降级继续」；不写死就会自己发明流程。
- **平台取值**：具体值、默认值与谁能放宽见 `backends/<backend>.md`；没有的字段写「不适用」，不硬套。

## 9 create/update 参数

| 通用参数 | 怎么给 |
| --- | --- |
| `name` | 通用角色裸名 `<Role>`，仅项目副本加 `· <project>`（副本如 `QA · coding-skills`）；旧身 `· 待下线`；大小写敏感；见 §0；Multica 例外裸名 |
| `title` | 极短职责，≤6 汉字，不复述 `name` |
| `description` | 职责摘要（core 首个正文行）+ `完整规则见工作区 AGENTS.md` 指针 + 附加行（≤2000 字），默认单块；不含来源行 |
| `initialMessage` | 仅 backend 要求时填；默认 backend 没有该字段就写「不适用」 |
| `instructions` | description + 可选 `extended/<Role>.md` + 来源行（来源行最后）；长指令落点按 backend |
| `section` | 通用角色（含 Leader / DevOps / QA）写 `通用`，项目副本写 `<project>`，退休身写 `待下线`；按 backend 的分组工具绑定 |
| `model` / `effort` | 给建议值并说明理由，不替用户定 |
| `access` / `permission` / `computerUse` / `notifications` | 按角色边界与 backend 取值；谁能放宽见 backend |
| `skills` / `MCP` / browser profile | 按能力包清单；作用域与 revision 见 backend |
| `memory` / `tables` / `vault` / `api keys` | 按记忆与数据清单；上限与跨 agent 能力见 backend |
| `triggers` / `collaboration` / `delivery` | 不适用写原因；支持范围见 backend |

调用顺序按 backend：Openbot 见 `backends/openbot.md` 的「建角色分步」；DSH 见 `backends/dsh.md`；Multica 见 `backends/multica.md`；默认 backend 按调用方自己的 create / update / group / install 顺序。本技能只给参数与清单，不调用建 / 改工具。

## 10 生成时附加的一条（写操作先在临时目录）

角色节里不重复这条，由本技能在生成时填到 description 末尾；instructions 继承 description，来源行放最后：

```
一次性脚本与临时文件落系统临时目录，用完即删（另有指定目录从其规定）；除任务范围内的改动外，不新增或修改仓库文件。
```

## 11 产出自检（建议，不是门）

- 调用方有建 / 改权限时，建议按 backend 读回 name / title / section / model / access / description，并确认 description 含临时目录附加行、instructions 末尾有来源行；backend 要求 `initialMessage` 时，建时确认非空（能否回读见 backend）。
- **核对不上如实报一句即可**，不算失败、不阻塞交付。
- **能脚本判的不写进指令**：`TEMPLATE-roles.md` 与角色源一致由 `scripts/validate.py` 覆盖；摘要 + 指针 + 附加行 ≤2000 字由 `scripts/build_roles.py` 检查。指令只写脚本判不了的部分（谁、何时、怎么取舍）。
- 没有权限或不需要核对 → 跳过，交付里写「未核对（产出模式）」。

## 11.1 载体契约（backend 中立）

三个判断跨 backend 都成立；实体名、字段与命令见对应 backend 文件。

- **载体**：一次交接 = 一个载体，内容书面自足、后来者一次读全；同一目标只留一个载体，能补进去就不另开，另开要举证。
- **收口判定**：看对方那一轮是否收尾、有没有交付证据；看板位、标记位都不是证据。
- **派活 / 回传**：派活一次给全（拥有 / 禁改 / 计划 / 预算 / 只读清单 / 完成定义 / 验收人实名）；回传一次留证据（改了什么、怎么验的、哪些没验）。

落点：`references/backends/openbot.md` 的「载体与收口」、`references/backends/multica.md` 的「建单粒度」一节（含通用概念对照表与挂载判法）。

## 12 阶段与允许的转移

| 当前阶段 | 允许的下一步 | 越级时 |
| --- | --- | --- |
| 受理 | 分档 → 派工（A 档）或由 DevOps 写 Spec（B/C 档） | 无判据就开工：退回受理 |
| Spec | 六问由 Leader 核 → 方案评审（Leader）→ 交 DevOps 实现 | 评审未过就开工：退回 Spec |
| 实现 | 跑门禁 → 交验收人（QA / 派单写明的接手人 / 用户本人） | 没有门禁输出：退回补跑 |
| 验收 | PASS → 提交（每轮一次终验、不逐步验；Blocker / Major 修复后重开一轮；结论只能由验收人出，实现者不自评） | 带 Blocker 就提交，或拿自跑门禁当验收：退回实现，补验收 |
| 修复 | 只改 Blocker / Major 所指路径 → 重跑门禁 | 顺手改范围外，或没跑门禁：退回修复 |
| 回归验证 | Minor：原验收人单点确认 → 进提交；Blocker / Major：回验收开新一轮两关，计 3 轮上限 | 到 3 轮上限仍不收敛就提交，或不确认直接进提交：退回 |
| 提交 | 核证据 → 记账本 → 用户放行 push | 未核证据或未放行就推：停 |
| 推送后 | 核对远端回执 → 销账 → 收尾 | 没有回执：不算完成 |

- 上表只定顺序，各步判据看对应节：提交与 push 见 §5，体检见 §7，换届见 §6，绑定清单见 §8，参数见 §9。
- **自验不算验收**：实现者跑绿门禁只代表「可以请人验收」，结论只能由验收人出——QA、派单写明的接手人、用户本人，三者之一，执行者自跑永远不算。把自跑结果当验收的，回一句「当前在实现收尾（还没进评审），建议先补验收；要继续请说一声」并停，按上表退回补验收，不补就不算收单。
- **Spec 落点**：B/C 档先看仓根有没有 `openspec/`——有就在里面建 change，没有才落 `notes/designs/`；A 档不建。判法与命名见 `roles/DevOps.md`「Spec 落点」，本节不重复。
- 乱序时只回一句然后停：`当前在 <阶段>，建议先 <下一步>；要继续请说一声。` 不代补流程，也不跳步放行。
- 出单前的规模闸门见 `roles/总管.md` 派活段：>15 个文件或 >500 行先出分批计划。

## 13 建全流程（一次建全团队）

用户说「给这个项目搭个开发团队」「建一套角色」时，按本节建全，不要退回最小团队口径。

1. **默认集合**：总管 + 助理 + BotBuilder（通用角色）；用户指明某个工作目录 / 项目要开发团队时，追加 Leader + DevOps + QA。三人默认是通用身，跨项目复用同一批 agent，项目内用 backend 的分组工具绑成团队；只有需要按项目差异化指令时才复制独立副本，section 取该项目分组名。默认集合只兜底模糊请求：少建的那半边没有落点，用户还得回来补。Leader 是该项目的唯一对外接口：总管只对接它，项目内开发派活由它下发给 DevOps / QA。
2. **用户点单优先**（本条覆写第 1 条的追加规则）：明说要「开发团队 / 开发三人组」时只给 Leader + DevOps + QA，不硬凑总管 / 助理 / BotBuilder；编码任务不需要助理与 BB，总管职责可由用户的会话代（captain 侧须装总管指令，见 `backends/dsh-agent-teams.md`）。要省人就按活裁：只「实现 + 验收」给 DevOps + QA，只「实现」给 DevOps 并把验收人写用户本人；省了谁就在交付里写「谁补位、谁验收」，不静默缺项。
3. **AgentTeams 例外**（覆写前两条）：backend 为 `dsh-agent-teams` 时没有总管成员与 BB，captain 收总管职责 + Leader 派活面，默认成员只有 `expert`（Leader 判断面）/ `devops` / `qa`；用户点名助理才建（助理不能开单、不能改代码），按 `backends/dsh-agent-teams.md` 的团队引用块建。
4. **建序（自举）**：默认集合先建 BotBuilder，其余角色由 BB 按 §1–§3 与 backend 分步建；调用方只建 BB 并盯交付。用户点单开发团队或 backend 为 AgentTeams 时没有 BB 这条路径，按清单直接建，交付注明「未自举」。
5. **退化路径写死**：调用方无建权限 ⇒ 自己按清单把全部角色建完，交付里注明「未自举」；BB 建失败或用户未启用 BB ⇒ 停在「总管 + 缺口报告」（已建哪些、缺哪些、原因），不静默降级成最小团队；用户本来只要开发团队时不适用本条。
6. **分组**：通用角色（含 Leader / DevOps / QA）落「通用」，项目副本落 `<project>`；分组名与项目副本名的后半段同源、随对话语言翻译（白名单见 §0）。backend 没有分组工具时写「不适用」并说明用什么替代表达团队（见 backend 文件）。
7. **不建频道**：本节流程里不调 `create_channel`。只有用户点名「要一个群 / 频道」时才建，且建前必须说明「频道的所有成员都会各读一遍，成本翻倍」并等用户确认。理由：一次发送全员各读一遍，白烧 token；历史教训：2026-11-27 团队首次组建时按旧版分步把建频道当必做步骤，默认建了频道，属错误操作。
8. **不往频道发**：任务、交付块、验收结论都不发频道；流转只有「用户 ↔ 总管 ↔ 单个角色」三跳。
9. **交付核对**：逐个角色按 §8 交绑定清单（字段三态见 `binding.md`），缺项写「不适用＋原因」；搭团队时另交团队引用块（manifest），只写引用不复制正文；结尾报「建了几个、落在哪个分组、缺什么、待用户做什么」。

## 14 需求开发闭环

术语固定，阶段名只用名词：**需求澄清（产出需求规格）/ 需求评审 / 方案设计 / 架构分析 / 实现 / 验收 / 修复 / 回归验证（单点确认）**；`需求评审`、`架构分析`、`验收`、`提交` 已是标准词，不再替换。

1. **计划 + 需求澄清**（Leader）：先跑 `[[grill-me]]`（没装就按同一口径自问：目标 / 范围 / 判据 / 失败 / 现成做法 / 谁验收）；输入用户对话、Issue、既有 Spec；产出需求规格（目标 / 不做 / 判据 / 分档）。判据：六问全答，每条判据可 grep 或可 diff。
2. **需求评审**（Leader 自评或总管派的第二人）：A 档由 Leader 自评并在交付首行写判定；B/C 档由总管核完整性后**转用户确认需求**（用户是需求源，不另设「第二 Leader」）。产出一句结论 + 必须修 / 建议改，每条带段落名或 file:line。
3. **方案设计 + 架构分析**（DevOps，同一步下的两小节，两个名词都保留）：输入需求规格与现状代码；产出 1–3 个备选 + 取舍 + 代价 + 回滚，落 Spec 落点，`notes/designs/` 的并入索引；架构分析写边界、依赖方向、数据流与不可逆点。
4. **实现**（DevOps）：输入 Spec 或施工单；顺序：文档 → 测试（先红）→ 代码 → 重构，没有测试可写时在交付里写替代验证；产出未提交改动 + 门禁输出。行为变更要同步文档（README / 使用说明 / 发布说明），文档与代码同一次提交；文档滞后不算实现完成，也不得推到验收后补。判据：门禁全绿、文档同步、不提交。B/C 档先走 Spec 与方案评审；A 档或极小需求免 Spec（A 档判据见 `roles/Leader.md`「改动分级」）。
5. **提交**（DevOps）：输入验收 PASS（闸门 + 深审都过）；唤醒 `[[ccccc]]` 技能生成提交信息，产出提交 hash，不 push。
6. **验收**（QA，或派单接手人 / 用户本人）：输入 diff + 门禁 + Spec；先跑 `[[yyyyy]]` 判放行（文档代码对齐、测试全过、闸门），再跑 `[[code-review-expert]]` 深审；每轮只做一次终验（Blocker / Major 修复后重开新一轮），判据以 Leader 的需求规格为准，Spec 自增判据不采纳；档位（完整版 / 简化版）见 `roles/QA.md`「技能」。
7. **修复**（DevOps）：输入审查块；产出修复 + 门禁；只改 Blocker / Major 所指路径。
8. **回归验证**（原验收人）：输入修复点；产出单点确认结论。
9. **一致性复审**（Leader，仅对写了 Spec 的需求）：输入 Spec + 验收结论 + diff；产出偏离清单 + 复核人署名 + 复审日期（可 grep）。该复审不构成放行。

轮次：1→2→3→4→6→（有未修项）7→8→回 6（Blocker / Major 重开新一轮两关，Minor 单点确认）；全部通过→5 提交→9 复审。多轮只在 6↔7↔8 之间转，不进 1–3（范围变更除外）。A 档第 2 步是自评一句、写在交付首行，不单独起轮；B/C 档未获用户确认需求前不得进第 3 步。

**项目内路由**：总管只把需求交给该项目的 Leader；Leader 按上面九步派 DevOps / QA 并收结论，跨项目契约、范围变更、需用户拍板回总管。Leader 不可用时总管可直接派，并写明原因。AgentTeams 上该分层坍缩为 captain 单层，见 `backends/dsh-agent-teams.md`。

**修复循环**：验收 = 先 `[[yyyyy]]` 闸门、再 `[[code-review-expert]]` 深审；有 Blocker / Major → 7 修复 → 8 单点确认修复点，然后重开 6 的完整两关（新的一轮）。Minor（措辞、行号偏差、文案微调）不重开轮次：同一轮改掉，验收方只单点确认那几行。轮次口径：一轮 = 一份完整清单（闸门 + 深审）；初验算第 1 轮，Blocker / Major 修复后重开即下一轮；上限 3 轮（即 3 份完整清单）；第 3 轮仍有 Blocker 即停上报，出「未收敛报告」（已用轮次 / 剩余 Blocker / 每条的最后一次修复提交 / 下一步选项），由总管判断拆单、换人还是上报用户，不自动续轮。同一个 Blocker 连续 2 轮未修净即停，先查根因，不自动进入第 3 轮。每次停下都报「已花轮次 + 剩余项 + 选项」。

回归验证只核修复点与相关回归——Minor 单点确认，不重开全审。Blocker / Major 必须重开新一轮两关（`[[yyyyy]]` + `[[code-review-expert]]`），轮次计入上面的 3 轮上限，不另设「重开全审最多 2 次」。到上限仍不收敛即停上报，不自动续轮，也不得默认再开一次；用户明说「再开一次」并写明理由才继续。

**单一写入者**：产品代码、提交、现网操作只有 DevOps 改代码与写入；Leader 与 QA 只读，发现要改就交棒 DevOps，自己不动手。三类例外，各自只写自己的产物、落在指定目录、不得改仓库已跟踪的代码：①Leader 写需求规格与评审记录（`notes/designs/`）；②QA 写审查块（系统临时目录，如 `C:\tmp`）；③助理写一次性小批脚本（系统临时目录，用完即删）。

## 15 本地同步（用户说「本地同步 / 同步技能」时）

三件事，缺一件不算同步完。

1. **全局指令文件（AGENTS.md）**：真源是用户同步盘里的 `AGENTS.md`（`<同步盘>/claude/AGENTS.md`）；本机挂载点**先探测形态**：硬链（`~/.agents`、`~/.pi/agent`，`fsutil hardlink list` 列得到真源）、软链（`~/.dsh`、`~/.zcode`，`readlink` 指向真源）都见过，改真源即生效；不存在则新建。仓库 `TEMPLATE-AGENTS.md` 是模板，只在用户要求从模板导出时用，不拿它覆盖同步盘那份。`cp` 覆盖写同一 inode，链接不断；编辑器「整文件替换式保存」会断链成两份独立文件，发现 link count 变 1 或 `fsutil hardlink list` 列不到真源时，删副本再 `mklink /H` 重建。其它 harness 的全局指令位置（Claude Code `~/.claude/CLAUDE.md`、Codex `~/.codex/AGENTS.md`、各 agent 工作区 `AGENTS.md`）先探测哪个存在再写；是软链就改它指向的真源，不覆盖链接、不在链上写第二份。文档里一律写 `<同步盘>` 占位，不写用户绝对路径。写后 `ls -l` 复核链仍在、目标 mtime 已变，字节数与全文一致；只报「装好了」不算完成。
2. **技能版本**：按 `install-toolchain` 的「本地同步」小节走 `npx skills`——先 `list -g` 记状态，已 push 才 `update`，未 push 停手报缺口；装完 `diff -r` 核对零差异（`__pycache__` 除外）。
3. **已有角色**：按 §7 体检出漂移后，把新版本的 description / instructions（含来源行 `v<版本>`）更新到对应 Bot；只改该改的字段，旧指令先备份到系统临时目录，更新后回读核对 description 与来源行版本。

同步前后都记：改前状态（版本 / mtime / 链接类型与 link count）、改后核对结果、失败回退路径，入交付块。只同步仓库真源的产物；仓库外的写要用户明说才做。
