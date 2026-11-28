---
name: role-factory
description: "创建或修改 Bot / Agent、按分组造一套角色、搭开发团队、按模板生成角色指令，或给某个 Bot 换届 / 复活 / 重生 / 转生 / 焕新 / 换代 / 重刷 / 交接换代，或看会话大小 / 看谁卡了 / 该不该换届时使用：先按 backend 列出现有角色查重，再备份旧指令、按项目裁剪、给模型与分组建议，产出可直接粘贴的 instructions、initialMessage（如 backend 要求）与角色绑定清单（带来源行）。默认通用，Openbot / DSH 按 backend 引用。仅用于角色分工；不要为代码审查、功能实现、跑测试或一般问答加载。"
metadata:
  version: "1.13.0"
---

# 角色工厂（role-factory）

把「建 Bot / 改角色 / 搭团队」变成可复核的四步：查重 → 备份 → 裁剪 → 交付。交付物 = instructions + initialMessage（如 backend 要求）+ 角色绑定清单 + 分步调用清单；建/改由有权限的调用方执行。默认 backend 是 generic；用户明确说 Openbot 才读 `references/backends/openbot.md`，DSH legacy 读 `references/backends/dsh.md`。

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
- 不替用户决定用哪个模型、要不要覆盖、要不要加自定义角色：给建议并标【推荐】，等用户点头。**默认集合是例外**：总管 + 助理 + BotBuilder（指明项目再加 专家 / DevOps / QA）由本技能规定，不再问「建几个」，也不再问「建不建助理 / BB」。
- 覆盖旧 instructions 不可逆：先备份、先说明「会替换全部指令」、拿到确认才动。

## 建序（0）

一次调用建全：**先建 BotBuilder，其余角色由它按本技能的建角色流程建**；调用方只建 BB 并盯交付，不逐个手搓。

退化路径写死：

- **调用方无建权限**：自己按清单把全部角色建完，交付里注明「未自举」。
- **BB 建失败或用户未启用 BB**：停在「总管 + 缺口报告」（已建哪些、缺哪些、原因），不静默降级成最小团队。

**不建频道**：建团队流程里不调 `create_channel`。只有用户点名「要一个群 / 频道」才建，建前说明「频道的所有成员都会各读一遍，成本翻倍」并等确认；任务、交付块、验收结论都不发频道，流转只走 用户 ↔ 总管 ↔ 单个角色。详见 `references/flow.md` 第 13 节。

## 四步

1. **查重**：按 backend 列出现有角色，报同名、同 section、职责重叠。已有同名 → 问「覆盖 / 换名新建 / 跳过」，默认跳过。没有列出工具就写明无法查重，不假装查过。
2. **备份**：只在覆盖已有角色时，把旧 instructions 原文存到系统临时目录（`role-<name>-<时间戳>.md`），回复里给路径。
3. **裁剪**：只改三处——项目路径与仓库名、专属边界（本团队禁止的动作 / 必跑门禁 / 发布面约束）、模型与 effort。不动角色职责、硬边界编号、检查清单结构。
4. **交付**：给出 instructions + initialMessage（如 backend 要求）+ 角色绑定清单（九层字段见 `references/binding.md`）+ 分步调用清单；工具名、字段限制与调用顺序按 `references/backends/<backend>.md`。

## 分工设计

三层：**动脑**（Spec 与方案）→ **动手**（实现并自证）→ **验收**（独立挑刺）。总管做路由与核证据；专家 / DevOps / QA / 助理是各层的实例。BotBuilder 不在分层内，只在建角色、换届、软删除与体检时用。

**单一写入者**：只有 DevOps 改代码与写入——产品代码、提交、现网操作；专家与 QA 只读，发现要改就交棒 DevOps，自己不动手；三类例外各自只写自己的产物、落在指定目录、不改已跟踪代码：专家写 Spec 与评审记录（`notes/designs/`）、QA 写审查块（系统临时目录）、助理写一次性小批脚本（系统临时目录，用完即删）。

层内按 `references/flow.md` §14「需求开发闭环」推进：需求澄清 → 需求评审 → 方案设计 → 架构分析 → 实现 → 验收 → 修复 → 回归验证。

**默认集合**：总管 + 助理 + BotBuilder 一次建齐；用户指明某个工作目录 / 项目要开发团队时，再追加 专家 + DevOps + QA。少建的那半边没有落点，用户还得回来补。

隔离：共用决策对象，隔离执行对象——开发与评审按项目 / 仓库隔离，专家默认也按项目；只有跨项目契约（字段改名、新增字段、枚举变化、接口语义）才由总管拉各项目专家对齐，并指定一人主笔。

推荐组合：

- **默认**：总管 + 助理 + BotBuilder，落「通用」分组。
- **加开发团队**：用户指明项目 → 再加 专家 + DevOps + QA，落该项目分组。
- **多项目并行**：每个项目各一套（专家 / DevOps / QA），隔离优先。
- **大项目**才把专家拆成「需求」与「方案评审」两个 Bot；人手不足时一个 Bot 兼两个视角。

命名：`name` 分两组——「通用」分组角色（`总管` / `助理` / `BotBuilder`）只写 `<Role>`，不带项目前缀；项目角色写 `<project>-<Role>`，`<project>` 取该角色的分组名（小写 kebab）。大小写敏感，`Role` 默认用六名定稿，新增角色先由用户拍板定名并定它属通用还是项目，再加入白名单。`title` 负责显示（`<Role> · <section>`：通用角色取「通用」、项目角色取项目名）。退休名：通用 `retired-<Role>`、项目 `retired-<project>-<Role>`。不匹配就报错并给合规候选，不自动改名；用户坚持自定义名时需显式确认并记录。

分组与语言：`section` 三种取值——通用角色（总管 / 助理 / BotBuilder）落「通用」，项目开发团队落 `<project>`，退休身落「待下线」；分组名与 `title` 同源，随对话语言翻译（中文「通用」/ 英文 `General`），`QA` / `DevOps` / `BotBuilder` 与 project 名、路径命令不译。白名单见 `references/flow.md` §0。

## 角色清单

- **总管**：接单、分派、核证据、收结论、汇总；不写代码，不做验收。
- **专家**：问清需求 → 定方案与选型 → 开工前评审（需求与架构合一）；不接 `code-review-expert` 深审与 `yyyyy` 验收，只接有 Spec 的契约一致性复审。
- **DevOps**：实现、修 Bug、自配环境与门禁。
- **QA**：独立审查、对抗挑刺，只审不改；`code-review-expert`（提交前深审）与 `yyyyy`（验收闸门）归 QA。
- **助理**：总管的下延之手，也接用户直派的非开发杂活；默认建，随项目扩展。
- **BotBuilder**：建角色、换届、软删除、体检；默认先建，由它建其余；不接日常派活。

## 产物契约

- `description` = core（`roles/<角色>.md`）的职责摘要 + `完整规则见工作区 AGENTS.md` 指针 + 「临时目录」附加行（原文见 `references/flow.md` 第 10 节）；摘要取 core 首个正文行，不另写。`build_roles.py` 按此拼装并卡 ≤2000 字符（UTF-16，本技能通用上限）。
- `instructions` = description + 可选 `roles/extended/<角色>.md` + 来源行（来源行放最后）。来源行格式 `来源：role-factory v<版本> · references/roles/<角色>.md`，只放 instructions 与绑定清单，不进 description；调用方明确说不要时可以省，但交付里要写「已按要求省略来源行」。
- `initialMessage` 仅 backend 要求时填；它是首条启动消息，不是角色说明。`name` / `title` / `description` 的长度、字符集与分组工具按 `references/backends/<backend>.md`，本文件不写平台限制。
- `roles/extended/<角色>.md` 是可选补充（检查清单、模板、示例），需要更全的版本时再附加；core 单块必须能独立用。
- 角色绑定清单缺项写「不适用＋原因」；前置条件不满足时写死「报缺口停下」还是「降级继续」。

## 交付格式

- 每份 instructions 单独一个代码块，块前写目标 name / title / section / model；backend 要求时另给 `initialMessage`。
- 每份附角色绑定清单与分步调用清单；结尾列出：查重结论、备份路径、裁剪了哪几处、待决项；未核对时写「未核对（产出模式）」。

## 细节

- 查重、覆盖、裁剪、合并与拆分、提交纪律、换届、体检、绑定清单、参数、产出自检 → `references/flow.md`
- 本地同步（全局 AGENTS / 技能版本 / 已有角色）→ `references/flow.md` 第 15 节
- 九层字段与前置条件契约 → `references/binding.md`
- 默认通用 backend 的缺口口径 → `references/backends/default.md`
- Openbot 工具与限制 → `references/backends/openbot.md`
- DSH legacy 工具与路径 → `references/backends/dsh.md`
- 六份角色原文 → `references/roles/总管.md`、`references/roles/专家.md`、`references/roles/DevOps.md`、`references/roles/QA.md`、`references/roles/助理.md`、`references/roles/BotBuilder.md`；改角色内容只改这些文件，再跑 `scripts/build_roles.py` 重新生成根目录 `TEMPLATE-roles.md`。
