状态：已定稿（口径 v8：治理子任务增殖；总管建用户故事单、Leader 就地澄清为真实需求；命令行只进 backend 小节；v6 补 duplicate-of 清理动作与顶层单建前确认；v7 把顶层单改硬判据——有未关顶层单即禁止新建；v8 补默认值：默认 comment 不建单 + 建单三证 + 两反例，承接方式归 Leader）
档位：B 档（5 处技能文件 + 生成物 + CHANGELOG，超出 A 档「≤2 文件」）
需求来源：TASK-10 描述 + 评论 `01a2280b-7af0`（F6 duplicate-of、F7 顶层单建前确认）、`01a2280d-4415`（F7 补强：改硬判据，不靠问用户）；`t10-default.md` 16:15（F7 默认值：comment 优于建单 + 三证 + 两反例）、 `01a227d8-3a1d`（业界口径 v2）、`01a227e8-a97a`（目标校准：主线是抑制增殖）、`01a227ea-07b2` + `01a227eb-5c64`（`[[grill-me]]` 门）、`01a227ea-bf52`（建单权归 Leader）、`01a227ec-c0ca`（定案：用户故事 ≠ 真实需求）。首版「三档表」与「落点层级 L」均已作废。

# 建单粒度：什么时候不该新建 issue

## 为什么

本单要治的不是「怎么拆得更细」，是**子任务增殖把任务列表搞乱**：随口一句活被当新单、同一目标并开两张单、chat 里口头派活（无归属、无状态、别处看不见）。所以重心在**抑制建单**——默认走评论，建单要举证。业界术语（`Epic / Feature / Story / Sub-task`、`INVEST`、`DoR`、`backlog refinement`、`vertical slice`）只用来给这套判断提供现成词汇，不自造维度。

分界：**用户故事 ≠ 真实需求**。总管能把用户原话转成用户故事（角色 / 目标 / 价值 / 验收线索），只有 Leader 能把它澄清成真实需求（验收判据 / 范围 / 依赖 / 分层）。两张不是两张单——是同一张单的两次改写。

## 现状

REALITY: 收单 无判据 finding 总管只写「收单块四件事：范围、输入、输出、判定」，没有「这活该不该建单、建在哪层」的判据，也没有「默认评论、建单举证」的方向。 skills/role-factory/references/roles/总管.md:18
REALITY: 拆单 无反面 finding Leader 有「团队调度」，但没有「何时只加评论 / 改描述 / 加 checklist」的分支，也没有建单前举证要求。 skills/role-factory/references/roles/Leader.md:21
REALITY: 平台写法 分散 finding multica.md 只有「派活：issue create --assignee」，没有 mention 触发条件、edit-description 防覆盖、manager→Leader 转发的载体。 skills/role-factory/references/backends/multica.md:23
REALITY: 拆分测试 缺失 finding 口径假定「仓库已有 `references/sub-issues.md`」，实测该文件在 role-factory 包与安装副本里都不存在（`references/` 只有 `backends/` 与 `roles/`）；仓内唯一一份在 `.pi/skills/multica-platform/references/sub-issues.md`，而 `.pi/` 被 `.gitignore` 忽略、不随 role-factory 分发。 skills/role-factory/references/roles/Leader.md:33
REALITY: 指针 缺失 finding SKILL.md「细节」段没有建单粒度的入口。 skills/role-factory/SKILL.md:95

## 应然

### 分工：总管建用户故事单，Leader 就地澄清

- **总管**：把用户原话转成一张用户故事单（角色 / 目标 / 价值 / 我的验收线索），`--assignee` 指给 Leader；不写实现方案、不做技术判定、不判层级、不判承接方式（子任务 / 顶层 / 落评论都归 Leader）、不跑 `[[grill-me]]`、不自行拆解目标。这张单本身就是派活载体，不需要额外的常驻派单 issue。总管只跑一条机械自检：列未关顶层单，同目标域有就禁止新建顶层单，然后把故事单交给 Leader 挂进去。
- **Leader**：接单后跑 `[[grill-me]]` 澄清，**就地**把这张单的描述改写为真实需求（验收判据 / 范围 / 依赖 / 分层），子任务挂它下面；能用一张单表达就不拆。
- 冲突时以 `roles/Leader.md` 为准（Leader 是需求 owner），总管只补事实、不回退需求。
- 机制依据（backend 小节）：同一张单的 follow-up 续用原有会话与上下文，新单从空上下文重新开始——连续性本身就是成本，所以默认不建单。

#### 顶层单的硬判据（F7 + 补强）

**有未关的顶层单，就不另起顶层单**——这条可机械判定，不靠征询：

1. 建单前先列**未关的顶层单**（`multica issue list` 里 status ≠ done / cancelled 且 `--parent` 为空）。只要它仍未关闭、且新需求与它同属一个目标域：**禁止新建顶层单**，能承接就挂成它的子任务，承接不下就落它的评论。
2. 只有目标域里**一张未关顶层单都没有**时才允许起新顶层单；此时须在正文写一句「现有未关顶层单是哪几张、为什么都不承接」。
3. 归属：`roles/总管.md` 一句（建单前自检）+ `roles/Leader.md` 一句（接单时复核，冲突以 Leader 为准）。
4. 例外只剩一种：新需求不属于任何既有目标域（独立产品线 / 独立对外契约），此时按第 2 条写清不承接理由即可，仍不问用户。

Layer 判定本身归 Leader；总管的这一条是**自检**，不是层级终判。

Leader 侧对应两句：接到的用户故事单**若不是顶层单，就地挂到相关父单下**（`--parent` 或就地改写父单描述），不另起顶层单；**存在未关顶层单且同目标域时同样禁止新建顶层单**，能挂挂子任务、挂不上落评论。确实构成顶层单时才跑 `[[grill-me]]`。

### 抑制增殖四条（Leader 正文，全部可执行）

1. **默认 comment，不是建单**：同一张单里的信息累积成一条上下文，后来接手的人或下一次 run 一次读全；拆新单等于把上下文清零重建。需求补充、口径修正、追加验收点、临时接线，一律进既有单的评论或描述。**唯一例外**：新到且没有既有单可挂的请求，仍建一张用户故事单作派活载体（这就是总管那一次改写），此后默认只加评论。
2. **建单必须举证三条**，缺一条就留在原单 —— ① 不可拆性：无法作为原单的一句验收项存在（需要独立验收人 / 独立 owner / 独立状态机）；② 上下文自足：新单自己能讲清背景，不需读者回头翻原单；③ 不复用原单：已核过没有可承接的未关顶层单。另在父单评论里指回 `references/sub-issues.md` 三条拆分测试中命中的那一条。反例也入判据：「任务量不大但想拆开看」不构成理由；「comment 已经很长」也不构成——长 thread 是连续性，不是脏。
3. **同一目标不开第二张单**：已有单能做就补进去；确需新开，先在父单评论里指回被替代的单，禁止并行两张同义单。已经重复建出来的，按重复标记关闭并指回保留的那张（Markdown 写法：语义是「关掉重复单并指回原单」，平台命令见 `references/backends/multica.md` 建单粒度小节的重复单清理一行）。
4. **列表整洁度自检**：交付时说明本单是否新增 issue，新增的每一张要能指回第 2 条的拆分理由；答不出来视为未通过。

### 映射：Multica 落点 ↔ 业界类型

| Multica 落点 | 业界对应 | 判定（按顺序，命中即停） | 平台动作 |
| --- | --- | --- | --- |
| 描述更新 / 评论 | backlog refinement（DoR 维护） | ① 不是新工作项 → 改验收口径落描述，临时接线 / 单点提醒落评论 | `issue edit-description`（整篇替换走 `issue update --description-file --description-base-revision`）；评论 + `mention://agent/<uuid>` |
| 单内工作（评论 + mention） | 父 Story 里的执行步骤 | ② 不能独立合并与验证（三条测试未全过，判据见 `references/sub-issues.md`）→ 留在父单 | 父单评论 + mention 责任 agent |
| 子任务 | `Story` / `Sub-task` | ③ 能独立交付，且从属于某张未关父单 | `issue create --parent <父单>`；父单只汇总不实现 |
| 顶层单 | `Epic` / `Feature` | ④ 能独立交付且不从属任何未关单；**且同目标域没有未关顶层单**（有则禁止新建，改挂子任务或落评论） | 顶层单，**建前过 `[[grill-me]]` 并在正文写「未关顶层单有哪几张、为何都不承接」** |

### 两条硬约束

1. **INVEST 的 Independent + Valuable 是拆分闸门**：每一块必须「自己就能合并、能被验」，且是 vertical slice（按用户可见行为切）。按后端 / 前端 / 接口分层拆，两块都过不了第一项，禁止。三条拆分测试与 vertical slice 的正文在 `references/sub-issues.md`，技能里只引用，不复述。
2. **嵌套深度上限 2 层**。第 3 层一出现即说明父目标切错，回父单重切目标，不继续下钻。

### DoR 门 = `[[grill-me]]`

建**顶层单**之前先跑 `[[grill-me]]`，把 DoR 五项问穿：目标一句话说得清、验收判据可判、范围（做 / 不做）明确、依赖与顺序知道、有一个 owner。问不清 → 不建单，只回问题。项目内拆子任务不套这层闸门（每次拆分都盘问一遍成本过高）。

### 命名与引用约束

- 不自造轴名：不写「落点层级 L」「三档」这类自造维度，直接用 `Epic / Feature / Story / Sub-task`、`INVEST`、`DoR`、`backlog refinement`、`vertical slice`。
- 术语只写名词不写解释：术语后不跟「这就是 …」「（…的含义是 …）」这类注释性从句；判据句（按用户可见行为切、第 3 层回父单重切）保留。
- 引术语不引网址：写术语名即可，不贴 INVEST / DoR 的外部链接。
- 落点是 core 角色文件正文（`references/roles/*.md`），不是 `references/roles/extended/` 补充段，`build_roles.py` 拼接生成时须自带该口径。
- 需要用户拍板时写「在评论里明确问 + 本轮停手」，全文不出现「弹窗」二字。

## 范围

做：

1. `skills/role-factory/references/roles/总管.md` —— 收单段改为「建用户故事单并指派给 Leader」；明写不写方案、不判层级（层级判定归 Leader）、不跑 `[[grill-me]]`、不拆子任务；补 F7 硬判据：建单前先列未关顶层单，同目标域存在未关顶层单即禁止新建，能挂挂子任务、挂不上落评论；无未关顶层单时才允许新建并写明「都不承接」的理由。
2. `skills/role-factory/references/roles/Leader.md` —— 接单后 `[[grill-me]]` 就地改写描述为真实需求（防覆盖写法指向 backend 小节）；判定顺序补齐 ① 改描述 / 评论这一档；写层级判定 + 抑制增殖四条 + INVEST 闸门 + 嵌套 2 层 + 引用 `references/sub-issues.md`；注明冲突时以本文件为准；补 F7 对应两句：接到的用户故事单若不是顶层单就地挂到相关父单下、不另起顶层；存在未关顶层单且同目标域时同样禁止新建顶层单。
3. `skills/role-factory/references/backends/multica.md` —— 「建单粒度」四动作写法与边界 + **重复单清理**（`multica issue status <id> cancelled --duplicate-of <原单>`）+ 派活载体（用户故事单即载体：`issue create --assignee <Leader>`；Leader 用 `issue update --description-file --description-base-revision` 就地改写，不新建第二张）；补两条约束：`--description-file` 路径须在当前工作目录内（否则加 `--allow-external-file`）；base revision 只在「开启了在线描述编辑且本次不改其它字段」时做合并，否则描述被别人改过即整篇拒。
4. `skills/role-factory/references/sub-issues.md` —— **新增**：三条拆分测试 + vertical slice，改写自 `.pi/skills/multica-platform/references/sub-issues.md`，≤20 行。
5. `skills/role-factory/SKILL.md` —— 「细节」段一行指针；`metadata.version` 1.15.0 → 1.16.0。
6. `TEMPLATE-roles.md` —— `python skills/role-factory/scripts/build_roles.py` 重生成，不手改。
7. `CHANGELOG.md` —— 「未发布」顶部一条 `docs:`，记改动、1.16.0、门禁输出。
8. 本文件 + `notes/designs/README.md` 索引一行。

不做：其它角色文件、`tests/**`、`references/flow.md`、`.pi/**`、安装副本 `~/.agents/skills/**`。

## 输入 / 输出

输入：TASK-10 描述 + 评论 `01a227d8-3a1d`、`01a227e8-a97a`、`01a227ea-07b2`、`01a227ea-bf52`、`01a227eb-5c64`（最终口径）。
输出：五处成稿（分工 + 抑制增殖四条 + 映射表 + 两条硬约束 + grill-me 门 + 转发载体），外加重生成物与变更记录。

## 判定（可判真假）

1. `grep -rn "弹窗\|落点层级\|三档" skills/role-factory/references/roles/总管.md skills/role-factory/references/roles/Leader.md skills/role-factory/references/backends/multica.md skills/role-factory/SKILL.md skills/role-factory/references/sub-issues.md` = 0（`references/backends/openbot.md:78` 的「三档权限」是存量文案，不在范围）。
2. `grep -c "Epic\|Feature\|Story\|Sub-task" skills/role-factory/references/roles/Leader.md` ≥ 1，且该文件含 ①②③④ 判定顺序与 DoR 五要素（目标 / 判据 / 范围 / 依赖 / owner）。
3. `grep -n "grill-me" skills/role-factory/references/roles/Leader.md` 命中；`grep -rn "grill-me\|grilling" skills/role-factory/references/roles/总管.md` = 0。
4. Leader.md 含抑制增殖四条，机械校验：`grep -c "默认评论\|默认 comment\|举证\|同目标\|列表整洁度"` ≥ 4 个关键词各命中 ≥ 1。
5. `skills/role-factory/references/sub-issues.md` 存在、≤20 行、含三条拆分测试与 vertical slice；Leader.md 引用它而不复述测试原文（`grep -c "独立可合并"` 在 Leader.md 应 ≤1）。
6. `skills/role-factory/references/backends/multica.md` 写清：`mention://agent/<uuid>` 在评论里是触发该 agent 的唯一方式（纯文本 `@名`、代码块内均不触发）；`edit-description --old/--new` 改当前描述，整篇替换走 `update --description-file --description-base-revision`（取自 `issue get` 的 `description_revision`）；`--parent` 建子任务、`--stage N` 表达先后、`done` 留给人类；转发载体四步齐全。
7. `skills/role-factory/SKILL.md`「细节」只有一行指针不复述判据；version 1.16.0。
8. `uv run --no-project scripts/validate.py --strict` → 7 技能 0 error 0 warning。
9. `uv run --no-project --with pytest -m pytest tests -q` → 70 passed / 3 skipped。
10. `python skills/role-factory/scripts/build_roles.py` 连跑两次，两次 `git hash-object TEMPLATE-roles.md` 相同（未提交工作区里该文件相对 HEAD 本来就是 `M`，不能用 `git status` 判幂等）。
11. `git diff --stat` 只含上述文件 + 本 Spec。
12. 术语后无解释性从句：`grep -n "这就是 \|它是父\|（子任务的子任务）\|（顶层单的"` 在五处文件 0 命中。
13. 口径落 core 正文：四处技能文件不在 `references/roles/extended/` 下，且 `grep -c "接单\|建单粒度" TEMPLATE-roles.md` ≥ 2。
14. **列表整洁度自检**：交付评论必须写明「本单新增 issue：N 张（列 id）」，每张指回命中的拆分测试；用评论返工不新开单时写「0 张」。
15. 分工可判：`grep -n "用户故事" skills/role-factory/references/roles/总管.md` 命中且含「角色 / 目标 / 价值 / 验收线索」四要素；`grep -c "grill-me\|grilling\|--parent" skills/role-factory/references/roles/总管.md` = 0；`grep -n "判层级" skills/role-factory/references/roles/总管.md` 只允许命中否定句（如「不判层级」）。
16. `grep -rn "常驻派单" skills/role-factory/references/` = 0（旧口头径已作废）。
17. `grep -n "就地\|真实需求\|不新建第二张" skills/role-factory/references/roles/Leader.md` 命中；`grep -c "description-base-revision\|--assignee\|<id>\|--description-file" skills/role-factory/references/roles/Leader.md skills/role-factory/references/roles/总管.md` = 0（命令行只在 backend 小节）。
18. F6：`grep -c "duplicate-of" skills/role-factory/references/backends/multica.md` ≥ 1，且同一小节出现「重复单」语义句；`grep -cr "duplicate-of" skills/role-factory/references/roles/` = 0（命令不进角色文件）。
19. F7：`grep -n "不是顶层单" skills/role-factory/references/roles/Leader.md` 命中且同句含「父单」；`grep -c "未关的顶层单\|未关顶层单" skills/role-factory/references/roles/总管.md skills/role-factory/references/roles/Leader.md` 两份各 ≥ 1；`grep -c "禁止新建顶层单\|不另起顶层"` 两份各 ≥ 1。
20. F7 硬判据落字：`grep -n "挂不上落评论\|落它的评论\|落评论" skills/role-factory/references/roles/总管.md` 命中，且该段同时出现「子任务」；`grep -n "都不承接\|为何都不承接\|不承接的理由" skills/role-factory/references/roles/总管.md` 命中（无未关顶层单时须写理由）。
21. 默认值与三证落字：`grep -c "不可拆性" skills/role-factory/references/roles/总管.md skills/role-factory/references/roles/Leader.md` 两份各 ≥1；`grep -c "上下文自足" ` 两份各 ≥1；`grep -c "不复用原单"` 两份各 ≥1；`grep -c "想拆开看"` 两份各 ≥1；`grep -c "comment 太长\|comment 已经很长"` 两份各 ≥1；两份文件均含「默认 comment」，且**不得出现「总管挂子任务」语义**（承接方式归 Leader）。
22. 派活载体与默认值的边界写清：`grep -n "没有既有单可挂\|无既有单可挂\|新到的请求" skills/role-factory/references/roles/总管.md` 命中（否则「默认 comment」与「建用户故事单」字面冲突）。

## 失败模式

- 手改 `TEMPLATE-roles.md` → 与源漂移；必须重生成。
- 把 mention 链接放进代码块 / 行内代码 → 不触发通知。
- 给 `edit-description` 编造 `--description-base-revision`（该命令只有 `--old` / `--new` / `--replace-all`）→ 指令不可执行。
- 复述 `sub-issues.md` 的三条测试 → 两处真源漂移；只引用。
- 总管段仍留层级判定、grill-me 或子任务拆分 → 与「只有 Leader 产出真实需求」冲突，两个 owner 互相等。
- 把用户故事单与真实需求单建成两张 → 同目标两张单，正是本单要治的增殖。
- 用「先问用户」代替硬判据 → 用户明确否掉了这条：有未关顶层单时不许新建，问了也不该建。
- 抑制增殖四条只写「默认评论」不写举证 → 闸门失效，增殖照旧。
- 忘记 bump version 或 CHANGELOG → 安装侧无法识别版本。

## 回滚

全部落在工作区、未提交：`git checkout -- <文件>` 撤销改动，删新增的 `sub-issues.md`、本 Spec 与索引行即可；无外部副作用。

## 依赖与顺序

改五份技能文件 → 重生成 `TEMPLATE-roles.md` → 写 CHANGELOG → 门禁 → QA 终验 → `[[ccccc]]` 提交（不 push 由用户定）。

## 待决

D2 已决（QA 第 2 轮 F2）：角色文件里的 Multica 命令按方案 A 去掉，只留语义动作，命令行与参数归 `backends/multica.md`；判定 17 的 grep 目标随之改为语义句 + 「角色文件 0 个命令行」。理由：`openbot.md` / `dsh.md` 没有描述修订概念，粘贴式安装会拿到不存在的参数——与第 1 轮 F2（`--parent`）同一失效模式。翻转条件：若某 backend 也支持描述修订，仍按「语义在角色文件、命令在 backend 小节」写，不回到角色文件里放命令。

D1 已决：新增 `skills/role-factory/references/sub-issues.md`（原三选一中的方案 1）。理由：抑制增殖第 2 条要求建单时「指回三条测试中的哪一条」，正文缺失则该要求不可执行，而 2（跨技能引用被 gitignore 的 `.pi/` 文档）与 3（内联进 Leader.md）都会让唯一真源被复制或断链。放弃代价：本单多一个新增文件。翻转条件：用户要求 role-factory 不新增参考文件 → 改回方案 3 并接受两处重复。

## 六问

1. 真需要吗？是——用户点名，实测已出现「随口一句当新单 / 同目标并开两张单」的增殖。
2. 边界？五处技能文件 + 生成物 + CHANGELOG + 本 Spec；其它角色文件与 `tests/**` 不动。
3. 能否更小？不能——落点由需求指定；分工（总管转发 / Leader 建单）不落两处则两个 owner 互相等。
4. 失败会怎样？闸门失效 → 增殖照旧；或两个 owner 都以为对方建单 → 需求悬空。可工作区回滚，无外部副作用。
5. 有无现成做法？有——业界术语 + 仓内 `.pi/skills/multica-platform/references/sub-issues.md` 的三条测试，改写入包内即复用；用户故事 / 真实需求的分层本就是 INVEST 的 Story 与 DoR 的两态，不新造。
6. 谁验收、用什么判？QA；判据见上「判定」17 条，含列表整洁度自检。

## 架构取舍

- 分工写两处各一次：总管.md 只定义「建用户故事单」，Leader.md 只定义「澄清为真实需求 + 层级判定 + 抑制增殖」，不交叉复述；冲突以 Leader.md 为准。
- 平台写法只进 backend 文件：`mention://`、`--description-base-revision`、`--parent` / `--stage`、`--assignee`、派活载体的命令行都是 Multica 专有。**通用角色文件只写动作的语义**（「指派给 Leader」「就地改写这张单的描述，防覆盖写法见 `backends/<backend>.md` 的派活载体小节」），命令行与参数边界一律留在 backend 小节——这条优先于「范围 / 判定」里任何要求命令出现在角色文件里的写法。
- 拆分方法论归 `references/sub-issues.md` 一处，角色文件只引用。
- 不可逆点：无，全部文档改动。