# DSH AgentTeams 插件 backend（captain + members）

适用：装了 `dsh-agent-teams` 的 DeepSeek Harness 会话。当前会话就是 captain（队长），成员是可续聊子 agent；**一个会话同一时间只有一个活动团队**。
不适用：DSH Bot / DS Bot（`dsh-bot.md`）、DSH 原生预设（`dsh-presets.md`）、Openbot（`openbot.md`）、Multica（`multica.md`）。

本平台的团队不是「总管 + 助理 + BotBuilder + 开发三人组」的默认集合，而是 **captain + 成员**：总管职责与 Leader 的派活面收进 captain，Leader 的判断面与 DevOps / QA 变成成员。少建总管、助理、BotBuilder 不是缺项，是权限决定的。

## 权限矩阵（决定谁能派活）

| 动作 | captain（本会话） | 成员 |
| --- | --- | --- |
| 建队 / 加成员 / 改成员 prompt | ✅ | ❌ |
| 建任务 / 改依赖 / 改派 / 收回 | ✅ | ❌ |
| 认领任务 | ❌（接管用 `agent_teams_reassign_task(assignee="captain")`） | ✅ 仅自己的 |
| 更新任务状态 / 交付 | ✅ 作为所有者时 | ✅ 需当前 `attempt_id` |
| 互相发消息 | ✅ | ✅（不能给别的成员开单） |
| 归档团队 | ✅ | ❌ |
| 读全队状态 / 邮箱 | ✅ | 只看自己 |

推论，写 prompt 时当硬约束：

1. **派活职责只能落在 captain 身上**。角色原文里「调度本项目 DevOps / QA」「派活一次给全」这类句子，在成员 prompt 里必须改成「向 captain 提派单建议」。
2. **成员不能给成员开单**，所以「总管 → Leader → DevOps / QA」的分层路由坍缩成 captain 单层；总管不建成员，Leader 只留判断面。
3. 跨项目先归档，或换会话；不要在一个活动团队里塞第二个项目。

## 角色落点

| 角色 | 落点 | 说明 |
| --- | --- | --- |
| 总管 | **captain 本人，不建成员** | 建单 / 改派 / 归档只有 captain 有权限；建一个总管成员只会造出「只能动嘴」的角色 |
| Leader 的派活面（拆单、判档、派活给全、轮次收口） | **captain** | 与总管职责合并；见「captain 侧指令」 |
| Leader 的判断面（需求澄清、需求 / 方案评审、REALITY、六问） | 成员 `expert` | 只出判断与建议，不开单 |
| DevOps | 成员 `devops` | 唯一改文件的人 |
| QA | 成员 `qa` | 审查 + 验收闸门；只读，产物落系统临时目录 |
| 助理 / BotBuilder | **默认不建** | 助理的杂活 captain 自己能做；建 / 改角色在 AgentTeams 上是 captain 权限，没有 BB 的落点。用户点名要助理时才建，且写明「不能开单、不能改代码」 |

裁剪人数按任务，不按默认集合：

- 标准开发：`captain + expert + devops + qa`。
- 只要「实现 + 验收」：`captain + devops + qa`，需求澄清由 captain 代做并在交付里写明；B/C 档不建议省 expert。
- 只要「实现」：`captain + devops`，验收人写用户本人（成员不能自验）。
- 省掉谁就在团队 description 写清「谁补位、谁验收」，不静默缺项。

## 产物契约：executionPrompt 必须内联全文

成员不会自动解析「完整规则见工作区 AGENTS.md」这类指针（AGENTS.md 是否注入取决于 harness 与 cwd，不保证）。所以：

```text
executionPrompt =
    [项目裁剪段：仓库 / 分支 / 技术栈 / 门禁命令 / 禁止项 / Spec 落点]
  + [平台适配段：见下]
  + [角色 core 全文（必改表外的句子逐字，必改处按表替换）]
  + [§10 附加行：一次性脚本与临时文件落系统临时目录…]
  + [来源：role-factory v<版本> · references/roles/<角色>.md]
```

- 顺序固定，不是追加：不能把平台适配段、替换项当作 core 之后的追加内容；先把 core 按「改写规则」改成生成物，再整段嵌进上面的骨架。
- **参考路径不是交付**：交付里可以写「引用 `references/roles/Leader.md`」，但 `agent_teams_add_member` 的 `executionPrompt` 必须是展开后的全文；跨机或无法读文件时，交付里直接给展开物。
- `description` / `title` / `section` / `avatar` / `initialMessage` 在本平台不存在：绑定清单逐项写「不适用＋原因」，等价物是 `executionPrompt` 首段与团队 description。
- 成员 `name` 同时是 id 与消息地址：用小写 ASCII（`expert` / `devops` / `qa`），role 字段写中文全称（`Leader · 需求与评审`）。`name` 里别用 `·` 与空格（字符集上限未核对）。
- 成员 `executionPrompt` 在 staged 阶段可改，批准后不可改；之后要补规则只能发消息（临时）或归档重建。

### 平台适配段（放在 core 前，模板）

```text
本平台是 DSH AgentTeams：当前会话是 captain，你是成员。
你没有建单 / 改派 / 建成员 / 归档权限；凡本 prompt 下文出现「派给 / 调度 / 拆给 / 让 X 做 / 建单 / 收口」，一律改成「向 captain 提派单建议（拥有 / 禁改 / 计划 / 完成定义 / 验收人实名）」。
你的交付写进任务 output 或回 captain 的消息，不写频道、不写记忆、不挂等待。
```

### 改写规则（先按角色整段改写，再做全局路由替换）

只列几条句子替换会漏掉「Leader 往下派活」「建单权」这类整段语义，成员 prompt 仍会指向不存在的角色或权限。按两步走，两步都做完才算生成完成；定位用 `references/roles/<角色>.md` 的原文行号。

**第一步：按角色整段改写**

`Leader.md` → 成员 `expert`（core 首行标题随之改为 `## Expert（需求与评审）`；manifest 的 `role` 只作来源标注，仍可写「Leader · 需求与评审」）：

| 位置 | 原文 | 替换为 |
| --- | --- | --- |
| `:1` | `## Leader（需求、评审与团队调度）` | `## Expert（需求与评审）` |
| `:3` | 整行 | `职责：需求澄清（从对话抽取）→ 需求评审 → 方案评审；向 captain 提派单建议（拥有 / 禁改 / 计划 / 完成定义 / 验收人实名），不直接调度成员。先问清需求（六问见下），Spec 与架构分析由 DevOps 出、你评审它是否满足需求与判据；A 档自评并在交付首行写判定，B/C 档需求规格交 captain 转用户确认。` |
| `:12` | `总管拉齐各项目 Leader` | `由用户协调各项目 captain（本会话不直接调度其他项目成员）` |
| `:15` | `团队调度（Leader，本项目的唯一对外接口）` | `团队调度（本项目的对外接口；派单执行归 captain）` |
| `:16` | 整行 | `captain 只把项目内开发需求派给你；你向 captain 提拆单建议（DevOps 实现 / 修复、QA 终验）；跨项目契约、范围变更、需用户拍板仍回 captain。` |
| `:17` | 整行 | `向 captain 提派单建议时一句话给全（拥有 / 禁改 / 计划 / 预算 / 只读清单 / 完成定义 / 验收人实名），只传必要上下文；不转述猜测，不加 captain 没说的要求；派单执行归 captain。` |
| `:19` | 整条「等待只做兜底…本平台写法见 backend 的「等待与提醒」。」 | `等交付只看任务依赖与消息，不挂等待、不轮询；对方交付会作为任务状态与新消息回来，到点没动静就回 captain 问一句。` |
| `:20` | 整行 | `captain 转来 QA 结论时：PASS → 建议 captain 安排 DevOps 提交（[[ccccc]] 由 DevOps 唤醒，不 push）；FINDINGS → 建议 captain 开修复单；轮次口径见本文件「任务与质量契约」。` |
| `:22` | `拆单与抑制增殖（项目内建单权在你）` | `拆单与抑制增殖（项目内拆单判定归你，建单执行归 captain）` |
| `:24` | `判承接方式归你（追加到既有载体 / 另开）` | `承接方式由你判定（追加到既有载体 / 另开），建单执行归 captain` |
| `:33` | 整行 | `平台写法（承接方式、挂载、改写描述、阶段参数）见对应 backend 文件；AgentTeams 的建单与派单归 captain，成员只提建议；该平台没有对应小节时，只按本节的通用判断走。` |
| `:50` | `调度只派上下文与判据` | `派单建议只给上下文与判据` |
| `:54` | `交总管登记` | `交 captain 登记` |
| `:61` | 整行 | `交棒：给 captain 的派单建议——A 档判定完→DevOps；B/C 档 Spec 定稿、六问过完、评审通过→DevOps（附范围、判定、未决项、指针）；终验→QA；范围变更 / 跨项目契约 / 需拍板→captain。不跑验收闸门。` |

`QA.md` → 成员 `qa`：

| 位置 | 原文 | 替换为 |
| --- | --- | --- |
| `:8` | 整行 | `验收闸门由 QA 自己跑（[[yyyyy]]），结论报 captain；能不能发、要不要收仍由用户拍板。存档 / 清理只能 captain 执行（成员含 DevOps 都无归档权），QA 只跑检查与给结论——不写变更文件、不做存档；工具缓存（__pycache__、测试缓存）不算。` |
| `:21` | `回 Leader` | `回 captain` |
| `:34` | 整行 | `交棒：审查块与三态回 captain——有 Blocker 或 Major 未修→建议 captain 派 DevOps 修；PASS 或只剩 Minor→报 captain 放行；缺规格→回 captain（请 expert 补判断）；有 Spec 时验收结论回 captain 转 expert 做契约一致性复审（产出偏离清单，不构成放行）。成员之间不互相开单。` |

`DevOps.md` → 成员 `devops`：

| 位置 | 原文 | 替换为 |
| --- | --- | --- |
| `:3` | `做到可评审即交 Leader 转 QA` | `做到可评审即交 captain 转 QA` |
| `:17` | `Spec 判断→Leader` | `Spec 判断→expert` |
| `:18` | `判它的是 Leader，本边界「Spec 判断→Leader」不变` | `判它的是 expert，本边界「Spec 判断→expert」不变` |
| `:20` | `新需求回 Leader，新缺陷交 Leader 路由（没装 Leader 才交总管）` | `新需求回 captain，新缺陷交 captain 路由` |
| `:24` | `问总管` | `问 captain` |
| `:26` | `出草案交 Leader 评审` | `出草案交 expert 评审` |
| `:38` | 提交段 | 未触发提交红线时保留原文；触发时按下面「项目裁剪段：提交红线」整段替换 |
| `:45` | 整行 | `交棒：可评审→报 captain（由 captain 转 QA，附六字段与未做项）；spec 疑问→回 captain（请 expert 判断）；需拍板或放行→用户。` |

表里没列的句子若仍出现 `派给 / 拆给 / 让 X 做 / 建单 / 收口`，按平台适配段的兜底句改写；最终以本文件末尾的自检 grep 为准。

**第二步：全局路由替换**（对第一步的产出整份替换，收掉剩余称谓）

| 原文 | 替换为 |
| --- | --- |
| `总管` | `captain` |
| `回 / 报 / 交 / 问 Leader` 或 `回 / 报 / 交 / 问总管` | `回 captain`（需求与方案判断可回 `expert`，派活只能 captain） |
| `Leader 不可用→总管` | `由 captain 接管` |

### 项目裁剪段：提交红线（生成前先判）

仓库或用户明令「AI 不代 commit / push」（例如仓库 `AGENTS.md` 写了、或派单里说了）时，`DevOps.md:38` 的提交段不照抄，整段替换为：

> 提交：只出「提交信息草案 + 提交就绪报告」（目标分支、待提交文件、门禁命令与输出、未做项），由用户执行提交；不调用 `[[ccccc]]`、不 `git commit`、不 `git push`。

替换后交付首段写「触发红线：<仓库 / 用户指令原文一句>」，不得声称已提交。没触发就保留原文；判不准先问用户，不默认代提交。

生成后按文末「自检」第 2 条的 grep 跑一遍；检查对象是展开后的 `executionPrompt`，不是本 backend 文档或角色原文。

## 团队引用块（manifest，一次给全）

交付时先给这段引用块，建队时展开成 `agent_teams_create` 的 plan。引用块只写「谁、哪份原文、什么模型、什么任务」，**不复制角色正文**（单一真源仍在 `references/roles/`，下表路径相对技能根）。

```text
team: <project>-dev
description: <项目> 的开发与验收团队（建队后不可改：别写「暂无待办」这类会过期的状态）
captain: 总管职责 + Leader 的派活面（见「captain 侧指令」；不建成员）
members:
  - name: expert
    role: Leader · 需求与评审
    model: <评审类路由，effort 高>
    executionPrompt: 项目裁剪段 + 平台适配段 + references/roles/Leader.md core 全文（必改表外逐字，必改处按表替换） + 附加行 + 来源行
  - name: devops
    role: DevOps · 实现与提交
    model: <执行类路由，effort 默认>
    executionPrompt: 项目裁剪段 + 平台适配段 + references/roles/DevOps.md core 全文（必改表外逐字，必改处按表替换） + 附加行 + 来源行
  - name: qa
    role: QA · 审查与验收
    model: <评审类路由，effort 高>
    executionPrompt: 项目裁剪段 + 平台适配段 + references/roles/QA.md core 全文（必改表外逐字，必改处按表替换） + 附加行 + 来源行
tasks: 骨架（subject / description / assignee / dependencies）；质量契约另用 create_task（见「任务与质量契约」）
```

两种建队路径，同一份引用块：

- **A 直接建（默认，无需部署配置）**：读角色原文 → 展开 `executionPrompt` → `agent_teams_create(approval="required", plan={members, tasks})`，或分开 `agent_teams_add_member` / `agent_teams_create_task`（后文简称 `add_member` / `create_task`）。一次原子给全，避免「先建任务、再补依赖」的空窗。
- **B 命名 profile（重复项目，需 owner 配置）**：把同一块写进 profile 的 `profiles` 配置，最小骨架如下；外层挂载（写进哪个配置文件、插件如何加载 `profiles`）按 `dsh-agent-teams` 插件文档，本文不写未核实的键。

  ```yaml
  profiles:
    <project>-dev:
      taskPlanning: captain
      members:
        - name: expert
          role: Leader · 需求与评审
          executionPrompt: |
            <项目裁剪段 + 平台适配段 + references/roles/Leader.md core 全文（必改表外逐字） + 附加行 + 来源行>
        # devops / qa 同构
  ```

  之后 `agent_teams_create(name="<project>-dev", profile="<project>-dev", approval="required")` 或 `/agent-teams --profile <project>-dev <目标>`。改 owner 配置先按用户授权确认，不在建队动作里偷偷改。

### captain 侧指令

captain 不生成 `executionPrompt`。captain 侧指令由 owner 把 `references/roles/总管.md` 全文 + `references/roles/Leader.md` 的「团队调度」「拆单与抑制增殖」两段写进会话 / system prompt；写不进就在交付首行标「captain 无总管纪律」并停，不得声称已注入。

## 建队步骤

1. **先定目标再配人**：项目路径、要干的活、交付物、验收判据、轮次上限、只读 / 不提交约束。角色按活裁（见「角色落点」）。
2. **查重**：`agent_teams_status` 看有没有活动团队；有就先归档或换会话。
3. **先备好成员与任务骨架**：成员（每人一份展开后的 `executionPrompt` + 中文 role + 模型，id 小写 ASCII）与普通任务（subject / description / assignee / dependencies，plan 内用本地 id 互相依赖）可放进 `plan`；质量关卡放不进去——`plan` 的任务没有 `kind` / `objective` / `acceptance` / `inScope` / `verify`。
4. **建队（staged）**：`agent_teams_create(name, description, plan={members, tasks}, approval="required")`；团队名用项目 slug（`<project>-dev`）。质量任务与需要 `kind` 的任务在批准前补建（`agent_teams_create_task`，或 `edit_plan` 的 `add_task`），`dependencies` 只能引用已建任务 id，所以按拓扑顺序建、边建边接；全部建完再等批准，调度器在批准前不派单。
5. **等用户批准**：计划阶段的回合里绝不 `agent_teams_approve`；用户说「开工 / 批准」后的新回合再批。
6. **归档**：所有任务 terminal、成员 idle / ready → `agent_teams_delete`；要继续就留着。

## 任务与质量契约

- `kind` 按语义用，不要拿 `work` 冒充关卡：
  - 需求规格 → `requirements`（objective + acceptance）；
  - 实现 → `implementation`（objective + acceptance + inScope + verify）；
  - 验收闸门（`[[yyyyy]]`）→ `verification`（objective + acceptance）；
  - 代码评审（`[[code-review-expert]]`）→ `review`（必须带 `reviewedTaskId`）；
  - 修复 → `repair`（`sourceTaskId` + `sourceFindingIds`）；
  - 收口 / 集成 → `integration`；纯审计 / 盘点 → `work`。
- 任务描述写死：范围（仓库、路径、日期区间）、判据、交付格式、轮次上限（一轮 = 一份完整清单（闸门 + 深审）；初验算第 1 轮，Blocker / Major 修复后重开即下一轮；上限 3 轮（即 3 份完整清单）；第 3 轮仍有 Blocker 即停上报；同一 Blocker 连续 2 轮未净即停）、只读 / 不提交约束。
- 依赖靠 `dependencies` 锁，不靠「下游自己会等」。补依赖前先确认目标任务「未启动、无 attempt」。
- 单一写入者：只有 `devops` 改文件；expert 与 qa 只读，产物落系统临时目录。工具策略能限制成员工具，但取决于 owner 是否配了 `tool_policy`；没配就靠指令 + 人审，不假装有硬隔离。
- 成员默认不能创建子代理（`memberMaxDepth` 默认 0）。
- 交付回传三件套：改了什么、怎么验的（命令原文 + 通过 / 失败 / 跳过数）、哪些没验（Unverified）。指纹统一字节法：`git diff --output <file>` + `git hash-object <file>`；PS 5.1 下别用管道算（非 ASCII 会变 `?`）。
- 回归不提前唤醒 QA：devops 修完、captain 复核证据后再派 QA；依赖已把时机锁住的，别再提前 `add_member` 或发消息催。
- 自动 review / repair（profile 的 `reviewPolicy`）如启用，把 `codeMaxRounds` / `maxRepairAttempts` 设成与本节 3 轮上限一致。

## 模型与 effort

- 评审类（`expert`、`qa`）：高 effort + 高路由，错判代价是放行错需求 / 错代码。
- 执行类（`devops`）：低 / auto 路由，够用且省。
- 不要全员同档，也不擅自更换成员模型；建队时定，运行期不可改。

## 红线与反模式

**不可接受**

1. 用摘要或路径指针代替角色 core 全文（成员不会去读文件）。
2. 建「总管成员」「BotBuilder 成员」「助理成员」当默认。
3. 保留「Leader 往下派 DevOps / QA」的分层路由。
4. 把频道、routine、waitId、memory、vault、section、squad、access 搬进 prompt。
5. 省略门禁命令，改写成「跑一下测试」。
6. 任务不写轮次上限与只读约束；依赖靠「下游自己会等」。
7. 用 `kind=work` 冒充质量关卡。
8. 计划阶段就 approve；或一个会话开两个活动团队。
9. 把「提交 = 唤醒 `[[ccccc]]`」照抄进成员 prompt 而不看项目红线（有的仓库明令 AI 不代 commit / push；触发时按「项目裁剪段：提交红线」整段替换并在交付首行注明红线来源，不得声称已提交）。

## 自检

1. 每个成员 prompt 能 grep 到 core 首段与末段，末尾有 `来源：role-factory v<版本>`。
2. 每个成员 prompt 有平台适配段；对**展开后的 `executionPrompt`**（不是本 backend 文档）跑：

   ```text
   grep -nE '总管|Leader|派活|建单权|回 Leader|报总管|交 Leader|routine|waitId' <展开后的 executionPrompt 文件>
   ```

   应为 0 行；唯一允许的命中是来源行的 `references/roles/Leader.md`。带尾随空格的写法（`派给 ` / `总管只`）会漏匹配，不要用。
3. 展开后的 `executionPrompt` 内无频道、routine、waitId、memory、vault、section、squad、access。
4. 成员名全小写 ASCII，role 是中文全称。
5. 每个任务有非空 subject；实现 / 修复带 objective + acceptance + inScope + verify；review 带 reviewedTaskId。
6. 所有依赖在创建时给全，或证明补时任务仍「未启动、无 attempt」。
7. 每个任务描述含范围、判据、交付格式、轮次上限（如适用）、只读约束（如适用）。
8. 团队 description 不含会过期的状态句。
9. 计划阶段未 approve；批准在用户明确说开工之后的新回合。
10. 指纹口径统一为字节法，且至少一次由 captain 独立复算。

## 未核对

- 成员名字符集上限（本文按小写 ASCII 给建议）。
- `executionPrompt` 长度是否有限制。
- `tool_policy` 只读策略的实际可选值取决于 owner 配置，本技能不生成。
- profile 的外层挂载键（写进哪个配置文件、插件如何加载 `profiles`）未核对，按插件文档。
