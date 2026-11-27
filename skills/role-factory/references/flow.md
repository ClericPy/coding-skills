# 落地流程（role-factory）

## 0 backend 与命名

- **backend**：默认 generic（`backends/default.md`）；用户明确说 Openbot 才读 `backends/openbot.md`；DSH legacy 读 `backends/dsh.md`。工具名、字段限制、调用顺序都在 backend 文件，本文件只写通用动作。
- **name（严格，大小写敏感）**：`<project>-<Role>`。`project` 用小写 kebab（`[a-z0-9]+(?:-[a-z0-9]+)*`）；`Role` 默认用六名之一，按原样大小写：`总管` / `专家` / `DevOps` / `QA` / `助理` / `BotBuilder`；新增角色先由用户拍板定名，再按同一格式加入 `scripts/build_roles.py` 的 `ROLE_ORDER` 与 README 技能表。例：`coding-skills-QA`、`coding-skills-BotBuilder`。不匹配就报错并给合规候选，不自动改名；用户坚持自定义名时需显式确认并记录。
- **title**：显示名，`<Role> · <section>`——通用角色取「通用」（如「总管 · 通用」）、项目角色取项目名（如「专家 · coding-skills」）；**section**：分组名，取值只有三种——`通用`（总管 / 助理 / BotBuilder）、`<project>`（该项目开发团队）、`待下线`（退休身）。`title` 的后半段与 `section` 取同一个词，不另起修饰名。
- **频道**：建团队流程**不建**（硬禁止）；仅用户点名「要群 / 频道」时建，建前说明成本并等确认。理由与流程见 §13。
- **退休名**：`retired-<project>-<Role>`；旧身先改成这个，再挪「待下线」。
- **description**：职责摘要 + `完整规则见工作区 AGENTS.md` 指针 + 「临时目录」附加行，≤2000 字（本技能通用上限）；摘要取 core 首个正文行，不另写；backend 有更小限制时以 backend 为准。
- **core + extras**：`roles/<Role>.md` 是 core，加附加行后作为 `description`；`instructions` = description + 可选 `roles/extended/<Role>.md` + 来源行（来源行最后）。extras 可选，不影响 core 单块独立可用。
- **旧名迁移**：`总管`、`退休·总管` 等不符合新格式的旧名只在 DSH legacy 下临时保留；新建/换届默认用严格名。

### 语言白名单（判定依据＝用户对话语言）

| 对象 | 处理 | 中文对话 | 英文对话 |
| --- | --- | --- | --- |
| 角色名 / 标题 / 正文称呼 | 译 | 总管 / 专家 / 助理 | Manager / Architect / Assistant |
| `QA` / `DevOps` / `BotBuilder` | **不译** | 原样 | 原样 |
| 侧栏分组 | 译 | `通用` | `General` |
| 项目分组名 | 不译（英文 kebab） | `coding-skills` | 同 |
| `name` 的 Role 段 | 用该语言定稿名 | `coding-skills-总管` | `coding-skills-Manager` |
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

不动：角色职责、硬边界编号、检查清单结构。

## 4 合并与拆分

- **默认合一**：专家一节同时管需求与架构（需求 → 方案 → 评审），省一次交接。
- 需要拆时（Review 要更快、或需求调研与方案评审节奏差很远），拆成「需求」与「方案评审」两个 Bot；人手不足时一个 Bot 兼两个视角。拆的代价是两套输入都要读（需求 + 代码 / 既有实现），要在交付里说明。
- **产出方与验收方绝不可合**：自己写、自己审、自己通过，等于没有验收。
- **改动分档只看规模**：A/B/C 由专家判（口径见 `roles/专家.md`「改动分级」）；分档只决定要不要写 Spec，不改变谁验收、也不放宽门禁。

## 5 提交纪律（先评审 PASS 再提交，不新增角色）

1. 开发改完**不提交**：只跑门禁，留命令原文与输出。
2. 评审审**未提交的 diff + 本次门禁输出 + Spec**，不看已提交的历史；作者写的解释与自我评价不进审查输入，需要时回查 diff 或 Spec 本身。
3. **PASS 之后开发才提交**：按 `/ccccc` 规范（前缀只用固定词、粒度宁粗勿碎、单次新增 >500 行在 Body 说明「为何不拆」、只做普通提交、不 push、不 force）；`/ccccc` 未安装时按仓库既有约定，并在交付里注明「未按 ccccc 规范」。
4. 推送前由总管核证据，并在账本先记一行（目标分支、提交 hash、证据指针、时间、结果）；推送后核对远端回执再销账。push 是本流程唯一不可逆点：先记账本，再动手。

## 6 换届（复活 / 重生）

- **触发词**：换届、焕新、复活、重生、转生、换代、重刷、交接换代。必须指名对象（如「给 coding-skills 的 QA 换届」「把总管复活」）；只说词不说对象时先问一句，别乱动。
- **为什么**：会话过长会变慢（上下文每轮重发、折叠会丢细节）。换届 = 保住记忆与交接，换一个新会话。
- **流程（通用动作；工具名见 backend）**：
  1. **腾名字**：旧身改退休名 `retired-<project>-<Role>`（或该 backend 允许的退休名），再挪进「待下线」；改名必须做，挪分组不释放名字。backend 不查重时，本技能在 §1 保证唯一。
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
| `name` | 严格 `<project>-<Role>`，大小写敏感；见 §0 |
| `title` | 显示名，`<Role> · <section>`（通用角色「总管 · 通用」、项目角色「专家 · coding-skills」） |
| `description` | 职责摘要（core 首个正文行）+ `完整规则见工作区 AGENTS.md` 指针 + 附加行（≤2000 字），默认单块；不含来源行 |
| `initialMessage` | 仅 backend 要求时填；默认 backend 没有该字段就写「不适用」 |
| `instructions` | description + 可选 `extended/<Role>.md` + 来源行（来源行最后）；长指令落点按 backend |
| `section` | 通用角色（总管 / 助理 / BotBuilder）写 `通用`，项目开发团队写 `<project>`，退休身写 `待下线`；按 backend 的分组工具绑定 |
| `model` / `effort` | 给建议值并说明理由，不替用户定 |
| `access` / `permission` / `computerUse` / `notifications` | 按角色边界与 backend 取值；谁能放宽见 backend |
| `skills` / `MCP` / browser profile | 按能力包清单；作用域与 revision 见 backend |
| `memory` / `tables` / `vault` / `api keys` | 按记忆与数据清单；上限与跨 agent 能力见 backend |
| `triggers` / `collaboration` / `delivery` | 不适用写原因；支持范围见 backend |

调用顺序按 backend：Openbot 见 `backends/openbot.md` 的「建角色分步」；DSH 见 `backends/dsh.md`；默认 backend 按调用方自己的 create / update / group / install 顺序。本技能只给参数与清单，不调用建 / 改工具。

## 10 生成时附加的一条（写操作先在临时目录）

角色节里不重复这条，由本技能在生成时填到 description 末尾；instructions 继承 description，来源行放最后：

```
一次性脚本与临时文件落系统临时目录，用完即删；除任务范围内的改动外，不新增或修改仓库文件。
```

## 11 产出自检（建议，不是门）

- 调用方有建 / 改权限时，建议按 backend 读回 name / title / section / model / access / description，并确认 description 含临时目录附加行、instructions 末尾有来源行；backend 要求 `initialMessage` 时，建时确认非空（能否回读见 backend）。
- **核对不上如实报一句即可**，不算失败、不阻塞交付。
- **能脚本判的不写进指令**：`TEMPLATE-roles.md` 与角色源一致由 `scripts/validate.py` 覆盖；摘要 + 指针 + 附加行 ≤2000 字由 `scripts/build_roles.py` 检查。指令只写脚本判不了的部分（谁、何时、怎么取舍）。
- 没有权限或不需要核对 → 跳过，交付里写「未核对（产出模式）」。

## 12 阶段与允许的转移

| 当前阶段 | 允许的下一步 | 越级时 |
| --- | --- | --- |
| 受理 | 分档 → 派工（A 档）或写 Spec（B/C 档） | 无判据就开工：退回受理 |
| Spec | 六问 → 方案评审 → 交 DevOps | 评审未过就开工：退回 Spec |
| 实现 | 跑门禁 → 交验收人（QA / 派单写明的接手人 / 用户本人） | 没有门禁输出：退回补跑 |
| 评审 | PASS → 提交（提交前一次终验，不逐步验；结论只能由验收人出，实现者不自评） | 带 Blocker 就提交，或拿自跑门禁当验收：退回实现，补验收 |
| 提交 | 核证据 → 记账本 → 用户放行 push | 未核证据或未放行就推：停 |
| 推送后 | 核对远端回执 → 销账 → 收尾 | 没有回执：不算完成 |

- 上表只定顺序，各步判据看对应节：提交与 push 见 §5，体检见 §7，换届见 §6，绑定清单见 §8，参数见 §9。
- **自验不算验收**：实现者跑绿门禁只代表「可以请人验收」，结论只能由验收人出——QA、派单写明的接手人、用户本人，三者之一，执行者自跑永远不算。把自跑结果当验收的，回一句「当前在实现收尾（还没进评审），建议先补验收；要继续请说一声」并停，按上表退回补验收，不补就不算收单。
- **Spec 落点**：B/C 档先看仓根有没有 `openspec/`——有就在里面建 change，没有才落 `notes/designs/`；A 档不建。判法与命名见 `roles/专家.md`「Spec 落点」，本节不重复。
- 乱序时只回一句然后停：`当前在 <阶段>，建议先 <下一步>；要继续请说一声。` 不代补流程，也不跳步放行。
- 出单前的规模闸门见 `roles/总管.md` 派活段：>15 个文件或 >500 行先出分批计划。

## 13 建全流程（一次建全团队）

用户说「给这个项目搭个开发团队」「建一套角色」时，按本节建全，不要退回最小团队口径。

1. **默认集合**：总管 + 助理 + BotBuilder（通用角色）；用户指明某个工作目录 / 项目要开发团队时，追加 专家 + DevOps + QA（该项目开发团队）。不再有「可选」的余地：少建的那半边没有落点，用户还得回来补。
2. **建序（自举）**：先建 BotBuilder，其余角色由 BB 按 §1–§3 与 backend 分步建；调用方只建 BB 并盯交付。
3. **退化路径写死**：调用方无建权限 ⇒ 自己按清单把全部角色建完，交付里注明「未自举」；BB 建失败或用户未启用 BB ⇒ 停在「总管 + 缺口报告」（已建哪些、缺哪些、原因），不静默降级成最小团队。
4. **分组**：总管 / 助理 / BotBuilder 落「通用」，项目开发团队落 `<project>`；分组名与 `title` 同源、随对话语言翻译（白名单见 §0）。
5. **不建频道**：本节流程里不调 `create_channel`。只有用户点名「要一个群 / 频道」时才建，且建前必须说明「频道的所有成员都会各读一遍，成本翻倍」并等用户确认。理由：一次发送全员各读一遍，白烧 token；历史教训：2026-11-27 团队首次组建时按旧版分步把建频道当必做步骤，默认建了频道，属错误操作。
6. **不往频道发**：任务、交付块、验收结论都不发频道；流转只有「用户 ↔ 总管 ↔ 单个角色」三跳。
7. **交付核对**：逐个角色按 §8 交绑定清单（字段三态见 `binding.md`），缺项写「不适用＋原因」；结尾报「建了几个、落在哪个分组、缺什么、待用户做什么」。
