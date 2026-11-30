# Multica backend（多 agent 工作区）

用户明确说 Multica，或调用方跑在 Multica 平台（有 `multica` CLI、workspace）时读本文件。工具名、字段与顺序以本文件为准；本文件没写的，先 `multica <命令> --help` 确认存在，不存在就报缺口，不自造。

本文件的实测环境：Multica CLI + 单 runtime `Pi (ld)`（provider `pi`，local）。标「实测」的是 2026-11-29 真建过一轮的结果；没标的属平台文档口径，见文末「未核对」。

## 与通用模型的三个硬差异（先看这段）

1. **没有 `title`、没有 `section`、没有 `initialMessage`**。显示名就是 `name`，分组用 **squad** 表达。角色绑定清单里这四项一律写「不适用＋原因」，不硬凑。
2. **`description` 是目录字段，运行时不读**（平台文档：≤255 码点）。role-factory 的 description 串（摘要 + 指针 + 附加行）不能只放这里：
   - `description` = core 首个正文行摘要（≤255，实测 19–114 都过）；
   - `instructions` 首段 = core 全文（自带摘要行），末尾补「临时目录」附加行与来源行。**附加行必须进 instructions**，否则运行时看不到。
3. **`总管` 是平台内置系统 agent**（`system_key: mika`，建时 `instructions` 为空，行为由平台 system prompt 托管），**但它的 instructions 可以写**：`agent update <mika-id> --instructions <全文>` 已实测生效，回读非空（先前「不可写、不要写」的结论不成立，已废弃）。写的内容照搬 `references/roles/总管.md`（core + `extended/总管.md` + 附加行 + 来源行），与平台 brief 叠加：brief 已经覆盖的（怎么读 issue、怎么回评论、子 issue 拆分规则）**不重复写**，只写 brief 没有的那层——路由、停手条件、六字段交接、跨项目拉齐。平台更新 brief 后要重新核对两处不冲突。

## Leader 与项目团队（Multica 落地方式）

角色名一律裸名（`Leader` / `DevOps` / `QA`），跨项目复用同一批 agent，不按项目加前缀；项目归属用 squad 表达，不用改名表达。这是 Multica 的例外，不是通用默认（通用默认是裸名 `<Role>`，项目副本才是 `<Role> · <project>`，见 `flow.md` §0）。只有用户要按项目粘贴不同指令（同一角色多套提示词）时才复制独立副本 `agent create --name <project>-<Role>`，那时才加前缀。

- 每个项目的开发团队 = 一个 **squad**：`name` = `<project>`，`leader` = `Leader`，成员 = `DevOps`、`QA`；多项目就是多个 squad 共用这三个 agent。
- 用户在 squad 里放哪个人是平台事实，先 `squad list` 核对，不要凭假设。
- `squad update <id> --handoff-mode leader`：成员答完自动回 Leader，成员之间不直接派活。这就是「上下文限定在 Leader 手里」的平台级实现，比写在每个 role 的 instructions 里可靠。
- squad 的 `instructions` 会进 Leader briefing 与每个成员的 brief：写路由契约（总管 → Leader → DevOps / QA；跨项目契约、范围变更、需拍板回总管），别写角色职责（职责在各自 instructions 里）。
- 派活：`multica issue create --title ... --assignee <project> --project <project-id>`（指给 squad 时平台路由到 `leader_id`）；leader 内部再 `--assignee DevOps` / `QA` 派子 issue，名称照抄 agent 实际名（副本才带项目前缀）。
- 总管不直接派 DevOps / QA 的开发单；Leader 不可用时才直派，并在 issue 里写明原因。

## 建单粒度：改描述 / 评论 mention / 建子任务 / 建顶层单

四个动作的判据（业界工作项类型 Epic / Feature / Story / Sub-task）与抑制增殖四条在 `references/roles/Leader.md` 的「拆单与抑制增殖」，总管的派活边界在 `references/roles/总管.md` 的「接单与派活」，本节只写平台写法。三个通用判断（载体 / 收口判定 / 派活回传）的判据在 `references/flow.md` 第 11.1 节「载体契约」，本节只写 Multica 的落点：

| 通用概念 | Multica 落点 |
| --- | --- |
| 载体 | `issue` 实体：编号 + 标题 + 描述（`description_revision` 防覆盖），链接可跨单引用；一次交接 = 一张单 |
| 收口判定 | `status` 取值 `backlog` / `todo` / `in_progress` / `in_review` / `done` / `cancelled`（语义见本文件「状态语义」）；改状态只是看板记录，证据是评论里的交付三件事 |
| 派活 / 回传 | `--assignee <名>` 指人（squad 时路由到 `leader_id`）；评论里 `[@X](mention://agent/<uuid>)` 起 run（wakeup）；回传 = 评论 + 附件。

动作归属：总管只起一次 `issue create --assignee <Leader>`（用户故事单），改描述、建子任务、建顶层单只有 Leader 起。

| 动作 | 命令 | 边界 |
| --- | --- | --- |
| 改描述 | `multica issue edit-description <id> --old <text> --new <text>`（多行走 `--old-file` / `--new-file`，全部替换加 `--replace-all`）；整篇重写用 `multica issue update <id> --description-file <f> --description-base-revision <N>`，`N` 取 `multica issue get` 的 `description_revision` | 单子本身不变，只改验收口径 / 边界 / 待决；不必新建单。`--description-file` 的路径须在当前工作目录内，目录外要带 `--allow-external-file`；base revision 只在「开启在线描述编辑且本次不改其它字段（也不带 `--attachment`）」时才做合并，否则描述被别人改过就整篇拒——撞车时重读再改，不整篇覆盖 |
| 评论 mention 派单内活 | [@X](mention://agent/<uuid>) + 一句任务（拥有 / 完成定义 / 验收人） | 不新建 issue、不改状态、不产生独立验收物 |
| 建子任务 | `multica issue create --parent <父单> --status todo --assignee <名>` | 父单只汇总不实现；`--stage N` 表达先后，并列同档不加 stage |
| 建顶层单 | `multica issue create --title ... --assignee <名> --project <id>` | 建前跑 `[[grill-me]]` 把 DoR 五项问穿（口径在 `references/roles/Leader.md`）；`done` 留给人类 |
| 重复单清理 | `multica issue status <id> cancelled --duplicate-of <原单>` | 已经重复建出来的，关掉其中一张并指回保留的那张；效果：原单的关联列表里会出现这张重复单，而 plain cancel 不留关联（`--duplicate-of` 只挂在被关闭的那一张上） |

- **在评论里，mention 是唯一触发方式**：`[@X](mention://agent/<uuid>)` 才会给该 agent 起新 run；纯文本 `@名`、代码块或行内代码里的链接都不触发，要派活就写在正文里，别包进反引号。另两种起 run 的途径是 `issue assign`（改归属）与 `issue status` 推到 `todo`；但**建单时自带的 assignee 不触发执行**（实测：TASK-14 建单即带 assignee 与 `todo`，13 分钟无 run），派活别只依赖建单参数，要显式点名或改归属。
- `edit-description` 没有 `--description-base-revision` 这个参数：防覆盖靠它只替换命中的那段文本，改的是**当前描述**；整篇替换才走 `issue update --description-file`，带上 base revision 防覆盖别人刚改的内容。
- **comment 优于建单的平台依据**：同一张单的 follow-up 续用原有会话与上下文，新单从空上下文重新开始——连续性本身就是成本，所以默认不建单（三条举证与反例在 `references/roles/Leader.md` 的「拆单与抑制增殖」）。
- `--stage N` 表达先后：后序 stage 要等前序全部进入 `done` / closed 才起；并列同档不加 stage。`done` 留给人类。

### 层级：顶层单与子任务

- 判法：能从属于某张未关父单、且自己可独立验收 → 子任务 `multica issue create --parent <父单> --status todo --assignee <名>`，父单只汇总不实现；不属于任何未关父单，或跨仓 / 跨 owner / 改对外契约 / 不可逆 / 对外发布 → 顶层单 `multica issue create --title ... --assignee <名> --project <id>`（不带 `--parent`）。判不出层级先问清，别建。
- 上限 2 层：子任务下再挂子任务就是第 3 层，一出现说明父目标切错，回父单重切，不继续下钻。
- 建顶层单前的机械自检：先列未关单（`multica issue list`，子命令与过滤参数以 `--help` 为准，未核对），去掉带父单的那些；同目标域里还有未关顶层单就禁止新建，把请求挂进去（建子任务或落评论），正文写一句「现有未关顶层单是哪几张、为什么都不承接」。
- 新建后把链接回填到上一张单的评论里（`multica issue comment` 写法见「等待与提醒」节），后来者一次读全。

### 派活载体：用户故事单 → 就地改写成需求 → 子任务

总管和 Leader 写的是同一张单的两次改写，不是两张单：

1. 总管 `multica issue create --title <用户故事> --assignee <Leader> --project <id>`：正文四要素（角色 / 目标 / 价值 / 我的验收线索），不写实现方案、不写验收判据。这张单就是派活载体，不另设转用单。
2. Leader `multica issue get <id>` 取 `description_revision`，跑 `[[grill-me]]` 澄清后就地改写这张单：`multica issue update <id> --description-file <f> --description-base-revision <N>`（`N` 即上一步的值）；不新建第二张同义单。文件路径须在当前工作目录内，存到目录外要加 `--allow-external-file`；base revision 的合并只在「在线描述编辑已开且本次不改其它字段（也不带 `--attachment`）」时生效，否则描述被别人改过就整篇拒——撞车重读再改，不整篇覆盖。
3. 需要拆时子任务 `multica issue create --parent <这张单> --status todo --assignee <名>`，父单只汇总不实现；`--stage N` 表达先后，并列同档不加。
4. 描述分歧以 Leader 的版本为准（需求 owner），总管在评论里只补事实；两级同时改描述靠 base revision 撞车，冲突时后者重读再改，不整篇覆盖。

## 工具映射

| 动作 | 命令 | 备注 |
| --- | --- | --- |
| 列出现有角色 | `multica agent list --output json` | 返回 `name` / `status` / `archived_at`；查重只能靠 `name`，同 section 判定不适用 |
| 读角色全文 | `multica agent get <id> --output json` | `instructions` 可全文回读（实测 3179 字符） |
| 建角色 | `multica agent create --name <n> --runtime-id <rid> --description <d> --instructions <全文>` | `--runtime-id` 必填；中文 name 可用 |
| 改角色 | `multica agent update <id> [--name/--description/--instructions/--model/--thinking-level/...]` | 只改传入的字段 |
| 软删除 / 恢复 | `multica agent archive <id>` / `multica agent restore <id>` | **没有 delete 子命令**；归档可恢复，等于「待下线」 |
| 分组 | `multica squad create --name <p> --leader <agent>`；`squad member add <sid> --member-id <id> --type agent --role <文本>`；`squad update <sid> --handoff-mode leader --instructions <文本>` | 没有 section 工具，squad 就是分组 |
| 绑技能 | `multica agent skills add <agent-id> --skill-ids <id>`；`multica skill list/import/refresh` | `create` 不收技能，必须分两步 |
| MCP / 环境变量 | `multica agent mcp ...` / `multica agent env set ...` | 密钥走 `--*-stdin` / `--*-file` |
| 派活 | `multica issue create ... --assignee <name-or-id>` | 建单时带的 assignee 不保证起 run（实测：TASK-14 带 assignee + status `todo`，13 分钟无 run）；要起 run 用评论 mention 或 `issue assign` 改归属 |
| 运行历史 / 用量 | `multica agent tasks <id>`；`multica runtime usage` / `runtime activity` | 单会话上下文体积没有接口 |
| runtime 列表 | `multica runtime list` | `runtime get` 不接受 `--output`（实测报 `unknown flag`） |

## 等待与提醒（wakeup）

提醒只挑**平台自己判得了的事实**，不挑「对方会去翻状态」。两条实测背景：本仓两次静默（TASK-1 / TASK-5 下游跑完停在 `in_progress`；TASK-10 的 QA PASS 已落评论、单子仍是 `in_progress`）都因为规则等的是 `--until-status in_review`——状态位是看板记录，不是完成信号。另两条实测：建单时带的 assignee 不保证起 run（TASK-14 16:00 建单带 assignee、status `todo`，16:13 前无任何 run）；同一 agent 一次只跑一轮，后来的任务停在 `waiting_local_directory` 排队（与 runtime 并发上限无关，本环境 `max_concurrent_tasks` 为 null）。

### 四种事实源

| 等的是什么 | 用什么 | 备注 |
| --- | --- | --- |
| 下游那一步跑完没有 | `--event task.completed,task.failed,task.cancelled --filter-agent-id <下游 agent id>`；只等一轮用 `--task-id <run id>` | 三种终态一起订阅，只订 completed 会让失败静默 |
| 代码是否可发 | `--until-pr checks` / `--until-pr merged` / `--until-pr conflicts` | 只认已关联的 PR；GitHub only（`conflicts`） |
| 成员什么时候回话 | `--event comment.created --filter-actor-type member --filter-actor-id <用户 id>` | 等 agent 回话则 `--filter-actor-type agent` |
| 子单收口 | `--until-children-done`，`--stage N` 限定到第 N 档 | 只在父单汇总时用；它要 `done`，`done` 是人关的，不当单步提醒 |

**不用 `--until-status in_review` 等下游交付**：那是「对方会翻状态」的假设，两次事故都出在这里。判「提醒失效」的判据是「对方 run 已终态而等待方没醒」，不是「单子没翻状态」。

### 交付即回传优先，等待只做兜底

成员干完就地 mention 等待方 / 下一责任方（`[@名字](mention://agent/<目标 id>)`，id 从 `agent list` 取；谁收这份交付就 mention 谁，交 QA 就点名 QA），一句话写清状态与下一步接手人：mention 当场起一次 run，秒级，且不依赖任何人轮询。等待规则只用于两种情形——要等的事不会有人主动回传，或交付迟迟不来要有超时兜底。**不建 `--kind every` / `--cron` 的周期轮询**：每个周期烧一次 run，与「事实到即醒」重复。

### 交付三件事（缺一件等于没交付）

1. **改状态**：自己做完 → `in_review`；交给下游 → 状态保持 `in_progress`，评论里写明承接人（改归属也要留评论）；阻塞 → `blocked`，评论写明卡在什么上、下一步等谁。做完不改状态，单子就留在别人以为「还在做」的地方。
2. **写证据**：交付评论写清改了什么、验证命令与输出、未验证与风险。
3. **通知下一责任方**：评论里带 `mention://agent/<下一责任方 id>`。mention 当场起 run；**只改状态不会叫人**（建单时带的 assignee 实测也不触发，见本节开头）。

### 状态语义

`in_review` = 给验收人看的「等我判」信号；`done` 由人关，agent 不自己关；`cancelled` 是终态；`todo` / `backlog` 是排期位，不构成完成或失败信号；`in_progress` = 起 run 后到交付前的工作位。父单不会自动随之变化，要由协调者手动改（TASK-13 挂着 TASK-14，后者已交付，TASK-13 仍是 `in_progress`）。

### 命令原文（挂在被派活的那张单上）

```bash
# 等下游这一轮跑完；到期还没等到就醒一次自检
multica issue wakeup create <issue-id> \
  --event task.completed,task.failed,task.cancelled \
  --filter-agent-id <下游 agent id> \
  --expires-in 2h --on-timeout wake \
  --instruction-file <指令文件>

# 等另一个单收口（条件规则，实测同样接受 --expires-in / --on-timeout wake）
multica issue wakeup create <issue-id> \
  --until-issue <前置单 id> --until-issue-state ended \
  --expires-in 72h --on-timeout wake \
  --instruction-file <指令文件>
```

- 目标 agent 默认是当前认证身份，要叫醒别人加 `--agent-id <id>`。
- 有效期按等待类型给：单轮派活 2h、连续修复轮 4h（实测单轮 6–10 分钟，2h 约 12 倍余量）。没有有效期的规则等于无限期静默；`--on-timeout wake` 让它在到期时醒一次自检，而不是静默结束。
- 条件规则的有效期与超时已实测（16:41 探针，规则已删）：`--until-issue <单> --until-issue-state ended --expires-in 1h --on-timeout end` 建成功，回读 `expires_at` = T+1h、`on_timeout=end`；把 `end` 换成 `wake` 即到期唤醒自检。
- 边界：`--until-issue` 不能指向规则自己所在的那张单，会报 `watch another issue, not this one`（QA 16:46 探针撞到）。
- 中文指令走 `--instruction-file`，不内联。

### 顺序：先挂规则再派活

`--filter-agent-id` **按 agent 过滤时不回放历史事件**，下游 run 已经开始才挂就永远等不到；只等某一轮就挂 `--task-id <run id>`，它在注册时补查该 run 的终态。顺序固定为：

1. `wakeup create` 挂在**下游被派活的那张单**上（事件只看注册的单）；
2. `multica issue wakeup list <issue-id> --output json` 回读，核对 `issue_id` / `filter_agent_id` / `expires_at` / `on_timeout` / `last_error`；
3. 再 mention 或改归属起 run。

### 唤醒指令写四要素

被唤醒的 run 只看指令，不会自己推理上下文。指令文件固定四行：读哪张单的哪条交付 → 判什么（Spec 段名或判定项）→ 结论写到**用户在看的哪张单**（通常是派活的父单 / 用户故事单）→ 收口即 `wakeup delete`。要用户拍板才在评论里带 `mention://member/<用户 id>`，平时不 mention，免得多烧一个 run。

### 清理

- 一目标一规则：挂前先 `wakeup list` 查重——同一目标挂两条会双醒（TASK-10 在 15:43 与 15:45 等同一件事就挂了两条）。
- 目标达成或派单作废即 `multica issue wakeup delete <规则 id>`。单子进 `done` 时关联规则是否自动禁用**未复核**，别当保障：交付前一律 `wakeup list` 回读，残条目手动删。
- 连续规则默认 `max_fires` 20，`fire_count` 在 `wakeup list` 里可查：>0 说明已经醒过，别再当「没发生」。

## 字段与限制（实测 + 平台口径）

- `name` 必填，中文 / 英文都行（实测 `助理`、`Leader`、`DevOps`、`QA`）。没有独立显示名，`name` 就是显示名。**Multica 例外：无 section，项目副本也用裸名**（通用默认本就是裸名，项目副本通常带 `<Role> · <project>` 后缀，见 `flow.md` §0；跨项目复用不复制副本），不加项目前缀、不加括号或后缀（`coding-skills-QA`、`Leader(coding-skills)` 这类写法一律不建）；`<project>-<Role>` 只给项目级独立副本。`name` 在工作区唯一：同名已存在时 `agent create` 直接报 `Request conflict: an agent named "<name>" already exists`，先查重再建。
- `description` ≤255 码点、目录用、运行时不读（见上）。超限未实测。
- `instructions` 无长度上限（实测 3k 字符正常）。**Windows 上 CLI 传入后换行被写成 CRLF**，比对文本先归一化，别当成漂移。
- 权限：`--permission-mode private | public_to`（默认 `private`）。团队可见可调 = `--permission-mode public_to --public-to-workspace`；忘了加就只有 owner 能调，成员和 Leader 都指不动。
- 模型：`--model` 空 = runtime 默认（实测写入为空串）。Pi runtime 的标识形如 `magpie/group/low`；`--thinking-level` 必须与该模型配对，daemon 不认会拒。**本技能不替用户选模型**，给推荐并标【推荐】。
- `max-concurrent-tasks` 1–50，默认 6。
- 记忆 / 频道 / 定时 / browser profile / webhook：agent 上没有对应字段，写「不适用＋原因」。定时任务走 `multica autopilot`（另一入口，未实测）。
- 技能库是**工作区副本**（`multica skill import` 导入、`skill refresh` 同步），不是仓库源。导入会与仓库 `skills/` 分叉，与「改技能只改仓库源」的红线冲突 → 默认不导入，写「不适用＋原因」；用户点名要技能库副本时，先说明分叉风险与 `skill refresh` 的同步法再导。本仓 `skill list` 实测为空。
- 临时文件：issue / comment 正文文件写 workdir，不写 /tmp（平台规矩覆盖上面的通用口径）。

## 建角色分步（实测顺序）

`--instructions` 用**文件**传入，不要内联长文本：`--instructions "$(cat <tmp>/<role>.instructions.md)"`（Git Bash）。生成器（临时目录，一次性）按 role-factory 产物契约拼：description = 摘要；instructions = core + `extended/<Role>.md` + 附加行 + 来源行。

1. 查重：`agent list --output json`，报同名 / 职责重叠；查询失败就写明无法查重，不假装查过。
2. 覆盖前备份：`agent get <id> --output json > <tmp>/role-<name>-<时间戳>.json`，回复里给路径；说明「替换全部 instructions」。
3. 建：`agent create --name ... --runtime-id ... --description ... --instructions "$(cat f)" --permission-mode public_to --public-to-workspace`。
4. 绑技能 / MCP：按能力包清单；没有工作区技能就写缺口，不建空绑定。
5. 组队：`squad create` → `squad member add` → `squad update --handoff-mode leader --instructions ...`。
6. 回读核对：`agent get` 看 name / description / permission / 指令尾行；`squad get` 看 leader / member_count / handoff_mode。

`总管` 也走同一套生成：用它的 mika id 执行 `agent update --instructions`，正文照搬 `references/roles/总管.md`，仍只写 brief 没覆盖的路由与汇报契约；写前先 `agent get` 备份现有 instructions（建时不填，长度可跌到 0）。

## 换届与体检

- 换届：旧身 `agent update --name retired-<name>` 腾名字（Multica 无 section，不用 `· 待下线`） → 新建同指令新身 → 旧身写交接摘要 → `agent archive` 旧身（可 `restore`）。没有跨 agent 记忆迁移（无 memory 字段），摘要由旧身写、用户决定留不留归档身。
- 体检：`agent get` 读 description / instructions，比 role-factory 的四项（来源行版本、标题、附加行与来源行、项目裁剪值）。**会话体积没有接口**：写「本环境不支持会话体积体检」，不拿 `runtime usage` 冒充单会话指标。全部一致写「无漂移」。

## 红线

- `总管` 的 instructions 可以写（已实测），但要**照搬** `references/roles/总管.md` 的路由与汇报契约，不自己编一套与平台 brief 冲突的规矩；平台 brief 已覆盖的内容不重复。
- 归档不是删除；不替用户 archive / 改权限，除用户点名。
- 不导入技能库副本（分叉），不动 `~/.agents/skills/**`。
- Windows 上中文别走 `--content-stdin` / PowerShell 5.1 管道；用文件 + `$(cat file)`（实测 UTF-8 无损）。
- **网络超时先确认落库**：本环境实测过 TLS handshake 与 HTTP 超时（`GODEBUG=tlsmlkem=0` 可缓解 TLS 一档）。命令超时报错不等于没生效——先 `agent list` / `squad list` 查一遍，再决定是否重发，否则会建出重复角色。
- 一次建全由调用方直接建时，交付里写「未自举（未走 BotBuilder）」；Multica 上 BB 调 `agent create` 的自举路径未实测。

## 未核对

- `description` 超 255 码点的报错文案与是否截断。
- agent 之间的调用是否受 `permission-mode` 限制（本次全建为 `public_to` 工作区可见，未验证 private 下的路由）。
- `agent create` 同名报 `Request conflict: an agent named "<name>" already exists` 已实测；`archive` 后能否用裸名重建、`restore` 是否恢复权限与技能绑定未验证。
- `issue create --assignee` 传 squad 时用 id 还是 name、是否真的路由到 `leader_id`（文档如此，未实跑）。
- Leader 在 squad 内派子 issue 时，成员 run 是否继承 squad instructions 全文。
- `总管` 写入 instructions 后与平台 brief 叠加的实际行为（只知写入生效、回读非空，未实跑一轮路由看是否冲突）。
- 多个 squad 共用同一套 `Leader` / `DevOps` / `QA` 时，成员收到的是哪个 squad 的 instructions（单 squad 已验证，多 squad 并行未实跑）。
- `autopilot` 定时、MCP 生效、`skill refresh` 行为、`thinking-level` 各模型可取值的全集。