状态：已定稿（v1.1）
档位：B 档（角色文件 + backend 文件 + 生成物 + CHANGELOG，超出 A 档「≤2 文件」）
需求来源：TASK-13 描述（用户故事 + 三条观察事实）；v1.1 并入 TASK-14 评论 16:19 / 16:23 / 16:24 的用户追加要求（交付即回传、交付三件事、父单状态同步、机制归 backend）。

v1 → v1.1 变更：用户在两轮追问里把「提醒」扩成「交付回传 + 状态纪律」，因此新增应然 6/7 与判定 7–10；原「不做」里「不给 DevOps / QA 加翻状态义务」保留（那两个角色文件仍不动），但取消对 `Leader.md` 与 backend 的同类限制——总管 16:24 的落点修正已把机制写作指派给 `multica.md`、平台无关判断指派给角色文件。

# 任务完成提醒：等待条件只挑平台自己看得到的事实

## 为什么

用户派活后必须自己回头轮询，漏了就白等——本仓这一轮已经静默两次：TASK-1 / TASK-5 下游跑完单子停在 `in_progress`，TASK-10 的 QA 终验 PASS 已落评论而单子仍 `in_progress`（15:50 后只有用户手动改）。两次都卡在同一个前提：**提醒条件绑在「下游会主动翻状态」这条软约定上**，而平台不保证任何人翻状态。

## 现状

REALITY: 等待规则 缺失 finding `roles/Leader.md` 的「团队调度」只有派活内容与收结论顺序，没有任何「派活后怎么等、多久没动静算异常」的规则。 skills/role-factory/references/roles/Leader.md:21
REALITY: 平台写法 缺失 finding `backends/multica.md` 从「工具映射」到「字段与限制」没有 wakeup 小节；全仓 `grep -rn "wakeup\|until-" skills/role-factory/` 0 命中（`唤醒` 的现有命中全是 `[[ccccc]]` 技能唤醒，与提醒无关）。 skills/role-factory/references/backends/multica.md:50
REALITY: 实测反例 finding TASK-10 上两条提醒都是 `other_issue in_review` 条件——`01a227f9-afeb` 等 TASK-11、`01a227fd-c3fd` 等 TASK-12；前者 `fire_count` 1 后再没动静，后者靠人工翻状态才成立，三条规则最终都被用户手动 `disabled`。 — 
REALITY: 事件可用 finding `multica issue wakeup events` 列出 `task.completed` / `task.failed` / `task.cancelled`；`wakeup create --help` 原文「For task events, use `--task-id` for one run or `--filter-agent-id` for its agent」——run 终态是平台事实，不需要下游配合。 — 
REALITY: 唤醒只叫醒 agent finding `wakeup create --help` 的目标只有 `--agent-id`，没有 member 目标；成员要收到提醒，只能靠被唤醒的 run 落一条评论。 — 

## 应然

### 1 等待条件只挑平台判得了的事实

| 等的是什么 | 用什么（平台自判，不需要对方配合） |
| --- | --- |
| 下游那一步干完没有 | `--event task.completed,task.failed,task.cancelled --filter-agent-id <派单对象>` |
| 代码是否可发 | `--until-pr checks` / `--until-pr merged` / `--until-pr conflicts` |
| 成员什么时候回话 | `--event comment.created --filter-actor-type member --filter-actor-id <用户 id>` |
| 子单收口 | `--until-children-done`（只在父单汇总时用；它要 `done`，`done` 是人关的，不当单步提醒） |

**不用 `--until-status in_review` 等下游交付**：那是「对方会翻状态」的假设，两次事故就出在这里。状态翻转降级为看板记录，不承担提醒；判断「提醒失效」的判据是「对方 run 已终态而我这个等待方没醒」，不是「单子没翻状态」。

### 2 顺序：先挂规则再派活

`--filter-agent-id` **不回放历史事件**，规则必须在下游 run 开始前挂好。落地顺序：`wakeup create`（挂在被派活的那张单上，因为 event 只看注册单）→ 回读 `wakeup list` 核对 `issue_id` 与 `filter_agent_id` → 再 mention / assign 起 run。

### 3 静默有上限

每条等待都带 `--expires-in` + `--on-timeout wake`：事件先到就立刻醒，事件没到就到期醒一次自检。没有有效期的规则等于把「等」变成「无限期静默」。默认值取 2h（单轮派活）/ 4h（修复轮连续订阅），实测依据：TASK-10 单轮 6–10 分钟（15:43–15:49 三条规则），2h 约 12 倍余量。

### 4 唤醒指令写四要素

被唤醒的 run 不看这段逻辑就会只判「完成」然后静默。指令文件固定四行：读哪张单的哪条交付 → 判什么（Spec 段名或判定项）→ 结论写到**用户在看的哪张单**（通常是派活的父单 / 用户故事单）→ 收口即 `wakeup delete`。要用户拍板才在评论里带 `mention://member/<id>`，平时不 mention，避免额外噪音。

### 6 交付三件事（backend 写机制，角色文件写判断）

等待是被动兜底，主动回传才是主路径：交付方在交付时把**状态、证据、下一个责任方**一次交代完，等待方就不必猜。

- backend（`multica.md`）写机制：自己做完 → 状态到 `in_review`；交给下游 → 保持 `in_progress` 并在评论点名承接人；评论写证据 + `mention://agent/<下一责任方>`。附一段状态语义：`in_review` 是给验收人看的、`done` 由人关、`cancelled` 是终态、`todo` / `backlog` 不构成信号。
- 角色文件（`Leader.md`）只写判断，不出现 `in_review` / `todo` / mention / wakeup 等机制词：交付要留证据、要明确下一个责任方、不许把单子留在「别人以为还在进行中」的状态里。

依据：TASK-14 的 QA 终验 F1（`01a2282b`）——缺这条时父单 TASK-13 仍 `in_progress` 而子单已 `in_review`，没有任何判据要求同步。

### 7 汇总方同步父单

Leader 作为汇总方，子单收口（进待验收或终点）后要同步父单的状态与结论，否则父单永远挂着「进行中」。角色文件写平台无关的一句话，具体状态名指回 backend。

### 5 一条目标一条规则，完成即删

同一目标重复挂规则会双醒（TASK-10 15:43 与 15:45 就挂了两条等同一件事）。挂前 `wakeup list` 查重；目标达成或派单作废即 `wakeup delete`，不留残余定时规则。

## 范围

做：
- `skills/role-factory/references/roles/Leader.md`：在「团队调度」段内加一条「派活后怎么等」（语义判据，**不写命令行**——TASK-11 的 F2 口径）。
- `skills/role-factory/references/backends/multica.md`：新增「等待与提醒（wakeup）」小节，放上表的条件选择、命令原文、顺序、指令模板、清理。
- `TEMPLATE-roles.md` 重生成、`CHANGELOG.md` 记一条、`role-factory` version 1.16.0 → 1.17.0。
- （v1.1）`multica.md` 补「交付三件事 + 状态语义」；`roles/Leader.md` 补一句平台无关的「子单收口同步父单」，并清掉混进角色文件的机制事实（`assignee` 不起 run、`run 终态事件不回放`、`同一 agent 串行`）。

不做：
- 不改平台（无 multica 源码），不改仓根 `AGENTS.md` 的 MULTICA-RUNTIME 自动块。
- 不给 `roles/DevOps.md` / `roles/QA.md` 加「交付必须翻 in_review」的新义务——提醒不依赖它，加了反而把软约定又写死一次；机制只写进 backend。
- 不引入定时轮询（`--kind every` / `--cron`）：按周期烧 run 换「可能发现」，与「平台自判事实 + 到期自检」重复。

## 输入

- TASK-13 的三条观察事实；`wakeup list` 的实际规则记录；`wakeup events` 与 `wakeup create --help` 的能力清单。

## 输出

- 角色文件里一条可执行的等待规则 + backend 文件里一节可照抄的命令写法 + Spec 入 `notes/designs/README.md` 索引。

## 判定（可判真假）

1. `grep -c "task.completed" skills/role-factory/references/backends/multica.md` ≥ 1；`grep -n "先挂规则再派活\|先挂等待" skills/role-factory/references/roles/Leader.md` ≥ 1。
2. `grep -c "multica issue wakeup" skills/role-factory/references/roles/Leader.md` = 0（角色文件保持 0 命令行）。
3. 等待小节同时出现四种事实源，并有一句明确否定「用 `--until-status in_review` 等下游交付」。
4. 示例命令里同时出现 `--expires-in` 与 `--on-timeout wake`。
5. 指令模板四要素齐全（读哪条 / 判什么 / 结论落哪 / 删规则）。
7. `multica.md` 有交付三件事（改状态 + 评论证据 + 通知下一责任方）与状态语义段（`in_review` 给谁看 / `done` 人关 / `cancelled` 终态）。
8. `roles/Leader.md` 有平台无关的「子单收口同步父单」判据，且该文件 `grep -c "in_review\|todo\|mention\|wakeup\|assignee"` 的命中只允许出现在跨引用节名里（存量 `:36` 属 TASK-10，不计）。
9. `CHANGELOG.md` 条目与仓库最终状态一致（措辞、字符数 / 行数、`git hash-object`），且两条按时间新的在上。
10. 条件规则示例（`--until-issue`）旁有回读证据：实测 `expires_at` 落到有效期后、`on_timeout` 为设定值。
6. `uv run --no-project scripts/validate.py --strict` → 0 error 0 warning；`pytest tests -q` → 基线 70 passed / 3 skipped；`build_roles.py` 连跑两次同 sha1；`TEMPLATE-roles.md` 与角色源一致；version 与 CHANGELOG 同步。

## 失败模式

- 规则挂晚 / 挂错单 → 事件不触发；到期自检是唯一兜底，所以「先挂再派」是硬顺序，不是建议。
- 规则永不清理 → 残余定时任务（每条连续规则默认上限 20 次 fire），可发现手段是 `wakeup list`。
- 醒来自检却不落评论 → 用户仍然静默；靠指令模板第 3 要素堵住。
- 只订阅 `task.completed` 不订阅 `task.failed` → 失败仍然静默；三种终态一起订阅。

## 回滚

纯文档改动，`git revert` 单笔提交即回到旧口径；平台侧无写入（规则是 issue 上的数据，随单删除 / 关闭自动失效）。

## 依赖与顺序

**必须先于本单落盘的是 TASK-10 那笔提交**：v5 建单粒度的改动（`Leader.md`、`multica.md`、`CHANGELOG.md`、`TEMPLATE-roles.md` 等 7 改 2 增）还留在工作区等用户确认，本单要改同一批文件。并行改会把两件事混进同一个 diff，违反「提交只含本次改动」。实现子任务已挂 `--blocked-by TASK-10`，TASK-10 关闭后自动启动。

## 待决

- 默认有效期 2h / 4h 是经验值（依据见「静默有上限」），若实际派单更慢，按单改 `--expires-in`，不改这条默认。
- 用户若要求「提醒」必须直达本人而不是落 issue 评论，那是产品需求（member 级唤醒），当前平台没有该入口，另开单。

## 六问

1. 真需要吗？是——同一失败模式已发生两次（TASK-1 / TASK-5 / TASK-10，后者 15:50 后靠用户手动改状态）。
2. 边界？只改仓库真源两处 + 生成物 + CHANGELOG + 本 Spec；不改平台、不改运行时 brief、不改 DevOps / QA 职责。
3. 能否更小？不能。只改 `Leader.md` 一条会有判据没有写法（角色文件禁写命令行），照抄不出来；`TEMPLATE-roles.md` / `CHANGELOG` / version 是仓库门禁要求。
4. 失败会怎样？最坏一次派单静默（规则没挂上）；有 `--expires-in` 兜底则最多延迟到有效期。可发现手段：`wakeup list` 回读、到期自检 run、用户在父单上的评论。
5. 有无现成做法？有——平台 wakeup 的 event / condition 机制本来就提供 run 终态与 PR 事实，不需要自建轮询、不需要新依赖。
6. 谁验收、用什么判？QA 按「判定」1–6；第 1 条还要真派一次活的实证，由 Leader 在自己的派单里自证，不算验收（自证不等于验收）。

## 取舍记录

| 备选 | 代价 | 结论 |
| --- | --- | --- |
| A 等 run 终态事件 + 到期自检 | 需要「先挂再派」的顺序纪律；连续规则要清理 | **选定**：平台自判、延迟秒级、不依赖对方配合 |
| B 等 `--until-status in_review`（现状） | 对方不翻状态就永久静默；两次事故证明 | 否：把提醒建在软约定上 |
| C `--kind every` 定时轮询 | 每个周期一次 run，成本随等待时间线性涨；仍有检测延迟 | 否：与「事实到即醒」重复，省不下 token |

翻转条件：平台若提供 member 级提醒入口，A 的「落评论转达」一节改为直接唤醒成员。
