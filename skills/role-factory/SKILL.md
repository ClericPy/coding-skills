---
name: role-factory
description: "创建或修改 Bot / Agent、按分组造一套角色、搭开发团队、按模板生成角色指令，或给某个 Bot 换届 / 复活 / 重生 / 转生 / 焕新 / 换代 / 重刷 / 交接换代，或看会话大小 / 看谁卡了 / 该不该换届时使用：先按 backend 列出现有角色查重并沿用现有团队结构，只做最小调整（默认集合是作者团队预设，不是跨团队最佳实践，不自动重造六角色），再备份旧指令、按项目裁剪、给模型与分组建议，产出可直接粘贴的 instructions、initialMessage（如 backend 要求）与角色绑定清单（带来源行）。默认通用，Openbot / DSH Bot（DS Bot）/ DSH 原生预设 / DSH AgentTeams 插件 / Multica / Orca 按 backend 引用（Orca 认 SOUL.md / item / chat / orchestration）；用户点名只要开发团队时按三人组出，不硬凑总管侧。仅用于角色分工；不要为代码审查、功能实现、跑测试或一般问答加载。"
metadata:
  version: "1.28.3"
---

# 角色工厂（role-factory）

把「建 Bot / 改角色 / 搭团队」变成可复核的四步：查重 → 备份 → 裁剪 → 交付。交付物 = instructions + initialMessage（如 backend 要求）+ 角色绑定清单 + 分步调用清单；建/改由有权限的调用方执行。默认 backend 是 generic；用户明确说 Openbot 才读 `references/backends/openbot.md`，DSH Bot / DS Bot（持久 Bot 插件，`list_bots` / `create_bot` / 群聊与并发）读 `references/backends/dsh-bot.md`，DSH 原生预设（Agent Presets + Agent Team，`plugin_manager` 装 bundle）读 `references/backends/dsh-presets.md`，DSH AgentTeams 插件（`dsh-agent-teams`，captain + 成员）读 `references/backends/dsh-agent-teams-plugin.md`，Multica 读 `references/backends/multica.md`，Orca（SOUL.md / item / chat / orchestration）读 `references/backends/orca.md`。需要横向核对能力、文档证据与未核对项时，看 `references/backends/matrix.md`；它只汇总各 backend 文件，不替代具体工具约束。

## 定位与默认拓扑

本技能的默认集合、六角色清单、开发三人组、单一写入者与 BotBuilder 自举顺序是**作者团队预设**，不是跨团队最佳实践；不要求新团队照搬，也不把预设外的角色安排当缺项。

先按 backend 查现有团队：**已有团队或用户现有结构优先**，只做必要的最小调整（沿用现有角色名、职责与写入 / 验收分工；新增、合并、改名等超出现状或用户要求的改动先说明并取确认）。不自动重造六角色、不按预设补全名额、不重排职责。只有没有现成结构且用户只说「搭团队」时，才用下面这套预设兜底；用户点名时按其点单。AgentTeams 插件与原生预设也先看用户现有团队，backend 的权限、工具与载体硬限制照旧，其默认成员组合只在新建 / 采用预设时使用。下文四步、分工、组合与交付格式都照此使用。

## 何时用

- 建 Bot / Agent、改某个角色的指令、按分组造一套角色、搭开发团队、按模板生成角色指令。
- 换届 / 复活 / 重生 / 转生 / 焕新 / 换代 / 重刷 / 交接换代：必须指名对象；没说对象先问一句。
- 看会话大小 / 看谁卡了 / 该不该换届：只读体检，按 backend 的能力做。
- 不用：代码审查、功能实现、跑测试、一般问答。

## 两种模式

- **产出模式（默认）**：任何 agent 可用；交付 instructions + 角色绑定清单 + 来源行，不要求最终核对。
- **执行模式（调用方有建/改权限）**：真正落地，可按 backend 读回核对一次（建议，不是门）。

## 权力边界

- 只有具备建/改权限的调用方能 create / update；本技能只出参数与绑定清单，不调用这两个动作。
- 不替用户决定用哪个模型、要不要覆盖、要不要加自定义角色：给建议并标【推荐】，等用户点头。**默认集合是作者预设对模糊请求的兜底**（仅无现成结构时，见「定位与默认拓扑」）：只说「搭团队」时给总管 + 助理 + BotBuilder（指明项目再加 Leader / DevOps / QA），不再问「建几个」「建不建助理 / BB」；已有团队/结构优先，不按预设重造或补齐；用户明说要「开发团队 / 开发三人组」时只给 Leader + DevOps + QA（本条覆写前一句的追加规则）；AgentTeams 插件与原生预设走 backend，不适用本段。
- 覆盖旧 instructions 不可逆：先备份、先说明「会替换全部指令」、拿到确认才动。

## 建序（0）

**采用作者预设并一次建全时**：先建 BotBuilder，其余角色由 BB 按本技能建团队流程创建；原生预设与 AgentTeams 插件没有 BB 路径，按对应清单直接建。已有团队/用户结构按「定位与默认拓扑」沿用，不重走自举或补建。

建团队的成员清单、退化与停止条件、频道创建及消息边界，统一见 `references/flow.md` §13。

## 四步

1. **查重**：按 backend 列出现有角色，报同名、同 section、职责重叠。已有同名 → 问「覆盖 / 换名新建 / 跳过」，默认跳过。没有列出工具就写明无法查重，不假装查过。
2. **备份**：只在覆盖已有角色时，把旧 instructions 原文存到系统临时目录（`role-<name>-<时间戳>.md`），回复里给路径。
3. **裁剪（按本技能角色模板时）**：只改三处——项目路径与仓库名、专属边界（本团队禁止的动作 / 必跑门禁 / 发布面约束）、模型与 effort。不动角色职责、硬边界编号、检查清单结构。已有团队自管角色只按用户要求做最小改动，不借裁剪重排职责。
4. **交付**：给出 instructions + initialMessage（如 backend 要求）+ 角色绑定清单（九层字段见 `references/binding.md`）+ 分步调用清单；工具名、字段限制与调用顺序按 `references/backends/<backend>.md`。

## 分工设计

以下三层分工、角色名与组合均属作者预设，是可选候选，不是所有团队的必配结构；已有团队先沿用其结构，按实际角色对照。

三层：**动脑**（Spec 与方案）→ **动手**（实现并自证）→ **验收**（独立挑刺）。总管做路由与核证据；Leader / DevOps / QA / 助理是各层的实例。BotBuilder 不在分层内，只在建角色、换届、软删除与体检时用。

**项目内只对接一人**：总管把开发需求交给该项目的 Leader，由 Leader 调度 DevOps / QA 并收结论，总管不再逐条派开发单，上下文不跟着项目细节膨胀；跨项目契约、范围变更、需用户拍板仍回总管。

**单一写入者（作者预设内的角色边界）**：采用这套预设的角色原文时，产品代码、提交与现网操作只有 DevOps 写；Leader、QA 只读，发现要改就交棒 DevOps。已有团队明确已有的写入 / 验收分工先沿用，并在交付写清谁写、谁验收，不为此新增 DevOps 或重造角色；不改既有角色原文的硬边界。三类例外各有自己的产物与落点、不改已跟踪代码，全文见 `references/flow.md` §14；阶段流转同见该节。

层内按 `references/flow.md` §14「需求开发闭环」推进：需求澄清 → 需求评审 → 方案设计 → 架构分析 → 实现 → 验收 → 修复 → 回归验证。

**默认集合（作者预设，仅无现成结构且模糊请求时兜底）**：总管 + 助理 + BotBuilder；用户指明某个工作目录 / 项目要开发团队时，再追加 Leader + DevOps + QA。若已有团队 / 用户结构，先沿用并按目标做最小调整，不按本段重建或补齐；明说要「开发团队 / 开发三人组」时仍由下一段覆写；AgentTeams 插件与原生预设走 backend，不适用本段。

**用户点单覆写预设**：用户明说要「开发团队 / 开发三人组」时只给 Leader + DevOps + QA（本条覆写上一段的追加规则；已有团队按其现有结构，仍不重造），总管侧三职不硬凑（用户的会话可以自己接单）；编码任务不需要助理与 BotBuilder。AgentTeams 插件上总管与 Leader 的派活面收进 captain、判断面与 DevOps / QA 变成成员，默认不建总管 / 助理 / BB 成员（助理仅用户点名时建，且不能开单 / 改代码），见 `references/backends/dsh-agent-teams-plugin.md`；原生预设上 Leader 做根会话、DevOps / QA 做子预设，一套跨项目复用、默认仍 `standard`，见 `references/backends/dsh-presets.md`。

隔离：共用决策对象，隔离执行对象——上下文按任务隔离，同一批角色可跨项目复用，不必每个项目各造一套；只有需要按项目裁剪指令（同一角色在不同项目要不同提示词）时才复制独立副本。跨项目契约（字段改名、新增字段、枚举变化、接口语义）由总管拉各项目 Leader 对齐，并指定一人主笔。

作者预设的可选组合（不是必须采用的拓扑；已有团队不据此重排）：

- **基础档（预设）**：总管 + 助理 + BotBuilder，落「通用」分组。
- **加开发团队**：用户指明项目 → 再加 Leader + DevOps + QA；三人默认是通用身、跨项目复用，项目内用 backend 的分组工具把他们绑成团队，Leader 是该项目的唯一对接人，总管只对接它。
- **多项目并行**：默认仍复用同一套 Leader / DevOps / QA；只有需要按项目差异化指令时才为该项目复制独立副本（`<Role> · <project>`，section 取该项目分组名）。
- **大项目**才把 Leader 拆成「需求」与「方案评审」两个 Bot；人手不足时一个 Bot 兼两个视角。

命名与分组：`name`、`title`、`section` 的命名规则、三态取值及语言选择见 `references/flow.md` §0。大小写敏感；预设内置六个角色名；只有给本技能预设新增角色模板才须用户拍板定名、确定归属后加入白名单。已有团队沿用原有角色名，不要求改名或纳入这六名，也不因名单外的角色名判交付不合格。角色名、项目名、路径命令不译。

## 角色清单

下面六名是作者预设的角色模板，不是所有团队的必配名单；已有团队按实际职责对照，缺谁不等于缺项，不自动补建。

- **总管**：接单、分派、核证据、收结论、加工与汇报；不写代码，不做验收。
- **Leader**：问清需求 → 需求评审 → 评审 DevOps 出的方案与 Spec，并调度本项目的 DevOps / QA；总管只对接这一人。不接 `code-review-expert` 深审与 `yyyyy` 验收，只接有 Spec 的契约一致性复审。
- **DevOps**：实现、修 Bug、自配环境与门禁。
- **QA**：独立审查、对抗挑刺，只审不改；`code-review-expert`（需求范围 / 用户指定范围深审）与 `yyyyy`（验收闸门）归 QA。
- **助理**：总管的下延之手，也接用户直派的非开发杂活；预设中默认建，随项目扩展。
- **BotBuilder**：建角色、换届、软删除（按 backend；Orca 无删除）、体检；预设中默认先建，由它建其余；不接日常派活。

## 产物契约

- `description` = core（`roles/<角色>.md`）的职责摘要 + `完整规则见工作区 AGENTS.md` 指针 + 「临时目录」附加行（原文见 `references/flow.md` 第 10 节）；摘要取 core 首个正文行，不另写。`build_roles.py` 按此拼装并卡 ≤2000 字符（UTF-16，本技能通用上限）。
- `instructions` = description + 可选 `roles/extended/<角色>.md` + 来源行（来源行放最后）。来源行格式 `来源：role-factory v<版本> · references/roles/<角色>.md`，只放 instructions 与绑定清单，不进 description；调用方明确说不要时可以省，但交付里要写「已按要求省略来源行」。
- `initialMessage` 仅 backend 要求时填；它是首条启动消息，不是角色说明。`name` / `title` / `description` 的长度、字符集与分组工具按 `references/backends/<backend>.md`，本文件不写平台限制。
- `roles/extended/<角色>.md` 是可选补充（检查清单、模板、示例），需要更全的版本时再附加；core 单块必须能独立用。
- 角色绑定清单缺项写「不适用＋原因」；前置条件不满足时写死「报缺口停下」还是「降级继续」。

## 交付格式

- 每份 instructions 单独一个代码块，块前写目标 name / model；title / section / initialMessage 按 backend 三态写（不适用 / 未核对），不要编值。
- **新建 / 成组作者预设团队**时另给**团队引用块**（manifest）：团队名、captain 侧职责、成员表（id / 中文 role / 模型 / 引用哪份角色原文 / 展开方式）、任务 DAG 骨架。只写引用，不复制角色正文；backend 没有 team 对象时按其团队表达交付，不硬套 manifest：原生预设交 preset bundle + 九层绑定，Orca 交角色套清单 + 项目锚点。AgentTeams 插件的展开法与 profile 写法见 `references/backends/dsh-agent-teams-plugin.md`。**已有团队只做最小调整时**，只交保留 / 改动 / 缺口与待用户动作，不重交 manifest 或整套名单（用户点名除外，见 `references/flow.md` §13）。
- **新建 / 成组作者预设团队**时各角色附角色绑定清单与分步调用清单；**已有团队仅做最小调整**时只对新增 / 修改项给绑定清单与调用说明，不重交整套；结尾列出：查重结论、备份路径、裁剪了哪几处、待决项；未核对时写「未核对（产出模式）」。

## 细节

- 查重、覆盖、裁剪、合并与拆分、提交纪律、换届、体检、绑定清单、参数、产出自检 → `references/flow.md`
- 本地同步（全局 AGENTS / 技能版本 / 已有角色）→ `references/flow.md` 第 15 节
- 各 backend 能力 / 状态 / 未核对与选型 → `references/backends/matrix.md`
- 九层字段与前置条件契约 → `references/binding.md`
- 默认通用 backend 的缺口口径 → `references/backends/default.md`
- Openbot 工具与限制 → `references/backends/openbot.md`
- Multica 工具与限制（无 title / section、description ≤255、squad 路由 Leader）→ `references/backends/multica.md`
- DSH Bot / DS Bot（`list_bots` / `create_bot` / `state.json` / 群聊与并发 / 换届 / 体检）→ `references/backends/dsh-bot.md`
- DSH 原生预设与 Agent Team（`plugin_manager` 装 `preset-<id>`、`agent_preset` 委派、`team_task_*` 任务板、三人组落点）→ `references/backends/dsh-presets.md`
- DSH AgentTeams 插件（captain + 成员、executionPrompt 内联、团队引用块与 profile）→ `references/backends/dsh-agent-teams-plugin.md`
- Orca（chat 隔离、一项目一套角色、SOUL 唯一真源、bot / chat 只增不删、item 映射与平台段）→ `references/backends/orca.md`
- 建单粒度与抑制增殖（Epic / Feature / Story / Sub-task，含 `[[grill-me]]` 的 DoR 门、INVEST 闸门、默认评论与举证）→ `references/roles/Leader.md` 的「拆单与抑制增殖」、`references/roles/总管.md` 的「接单与派活」、`references/backends/multica.md` 的「建单粒度」小节与「派活载体」、`references/sub-issues.md` 的三条拆单测试
- 等待与提醒（四种事实源、先挂等待再派活、唤醒指令四要素、清理）→ `references/roles/Leader.md` 的「团队调度」、`references/backends/multica.md` 的「等待与提醒（wakeup）」
- 六份角色原文 → `references/roles/总管.md`、`references/roles/Leader.md`、`references/roles/DevOps.md`、`references/roles/QA.md`、`references/roles/助理.md`、`references/roles/BotBuilder.md`；改角色内容只改这些文件，再跑 `scripts/build_roles.py` 重新生成根目录 `TEMPLATE-roles.md`。
