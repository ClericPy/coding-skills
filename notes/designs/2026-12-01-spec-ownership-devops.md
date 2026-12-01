# Spec 起草权从 Leader 挪给 DevOps（方案设计 / 架构分析第 3 步换执行人）

状态：已定稿（按本文件施工，已随 `b9d2882` / `905328d` 落地）
日期：2026-12-01
档位：C 档（改角色分工契约，跨 6 文件 + 生成物）
基线：HEAD `e05c83e` + 工作区未提交的「角色提示词第二轮减肥」9 项 M

## 1 为什么

用户提出「Leader 只做需求 owner 与评审，方案设计与架构分析交给 DevOps，别让 Leader 客串架构师」。总管已代用户拍板方向（Multica 残留清掉、两个评审分开、Spec 起草挪给 DevOps），要求先出草案、再决定是否放施工。

现状是「需求 → 方案 → 评审」由 Leader 一节全包，问题不在工作量，在**同一个人既写方案又评方案**：`skills/role-factory/references/flow.md:46` 明写「Leader 一节同时管需求与架构（需求 → 方案 → 评审）」，而 `skills/role-factory/references/flow.md:47` 又写「产出方与验收方绝不可合」。两条同节并存，等于把「方案评审」的独立性架空了。

## 2 现状（REALITY）

阅读约定：`finding` = 现状与应然不符、本轮要改；`pass` = 已核实成立、本轮不动。

- REALITY: 第 3 步执行人 finding `skills/role-factory/references/flow.md:186` 写「**方案设计 + 架构分析**（Leader，同一步下的两小节，两个名词都保留）」
- REALITY: 第 2 步不动 pass `skills/role-factory/references/flow.md:185`「**需求评审**（Leader 自评或总管派的第二人）」——本轮不换人，只换第 3 步
- REALITY: 合并默认 finding `skills/role-factory/references/flow.md:46`「默认合一：Leader 一节同时管需求与架构（需求 → 方案 → 评审）」
- REALITY: 单一写入者 finding `skills/role-factory/references/flow.md:200` 例外①「Leader 写 Spec 与评审记录（`notes/designs/`）」
- REALITY: Spec 落点指针 finding `skills/role-factory/references/flow.md:164`「判法与命名见 `roles/Leader.md`「Spec 落点」，本节不重复」
- REALITY: 阶段表 finding `skills/role-factory/references/flow.md:153-154`「受理 → 派工（A 档）或写 Spec（B/C 档）」「Spec → 六问 → 方案评审 → 交 DevOps」，两行都没写「谁写」
- REALITY: 角色产出 finding `skills/role-factory/references/roles/Leader.md:3` 职责「需求澄清 → 需求评审 → 方案设计 → 架构分析」，`:6`「方案与选型：写 Spec…1–3 个备选写取舍与代价」，`:34-39`「Spec 落点」整节
- REALITY: DevOps 边界 finding `skills/role-factory/references/roles/DevOps.md:3`「实现、修 Bug、配环境、自证、提交、运维；做到可评审即交 Leader 转 QA」——没有写 Spec 的职责
- REALITY: 不动职责的硬规则 pass `skills/role-factory/references/flow.md:53`「不动：角色职责、硬边界编号、检查清单结构」——本轮属有意变更，见 §9 披露要求
- REALITY: 等待工具 finding `references/backends/openbot.md` 无「等待与提醒」节，而 `roles/Leader.md:18` 三处指向它，本节标题在 `references/backends/multica.md:83`
- REALITY: 等待语义 pass `openbot.await_event` 只被两种来源唤醒——某个 routine 的下一次运行，或本地脚本带 `waitId` 的事件；无「队友回话」唤醒通道
- REALITY: 角色自包含 pass `skills/role-factory/scripts/build_roles.py:9-12` 要求六份 core 可直接粘贴使用

## 3 应然

第 3 步「方案设计 + 架构分析」执行人从 Leader 改为 DevOps，产出物与判据不变；Leader 保留第 1 步需求澄清、第 2 步需求评审、第 9 步一致性复审。阶段名一个不改（`skills/role-factory/references/flow.md:182` 术语行原样保留），只换执行人与收口位置。

## 4 范围

做：

1. `roles/Leader.md:3` 职责首行：删「方案设计 → 架构分析」；`:5-7` 三条 bullet 中，「方案与选型」改写为「需求与判据」，「开工前评审」保留并补「判 Spec 是否满足需求、判据是否被偷换」；`:34-39`「Spec 落点」整节移交给 `DevOps.md`，Leader 侧只留一行指针。
2. `roles/Leader.md:18` 等待协议整段替换（见 §6），删 2h/4h 硬时限、状态位、「挂规则先查重」等 Multica 机制。
3. `roles/DevOps.md:3` 职责补「B/C 档出 Spec 草案（背景 / 现状 / 应然 / 1–3 备选 + 取舍 + 代价 + 回滚 + 架构分析），交 Leader 评审」；新增「Spec 落点」段（原 Leader 那段原样搬），并在硬边界区补一条编号外不新增的括注不算越界——**硬边界编号 1–10 不动、不追加**。
4. `references/flow.md:186` 执行人 `(Leader)` → `(DevOps)`；该行「落 `notes/designs/` 并入索引」不变。
5. `references/flow.md:46` 改为「Leader 管需求与需求评审，方案与架构归 DevOps；需求 → 评审 → 方案 → 评审」，否则本节仍在把第 3 步还给 Leader。
6. `references/flow.md:200` 例外① 改为「Leader 写需求规格与评审记录（`notes/designs/`）」；Spec 由 DevOps 写，属第 200 行正文的「DevOps 写入」，不再需要例外。
7. `references/flow.md:164` 指针改为「判法与命名见 `roles/DevOps.md`「Spec 落点」」。
8. `references/flow.md:153-154` 两行补执行人：受理行「或由 DevOps 写 Spec（B/C 档）」，Spec 行「六问由 Leader 核 → 方案评审（Leader）→ 交 DevOps 实现」。
9. `references/flow.md:189` 验收那行补一句「判据以 Leader 的需求规格为准，Spec 自增判据不采纳」。
10. `references/backends/openbot.md` 新增「等待与提醒」一节（§7）。
11. `TEMPLATE-roles.md` 重生成；`skills/role-factory/SKILL.md` version 1.19.0 → 1.20.0；`CHANGELOG.md` 置顶一条。

不做：

- 不改阶段名词表（`flow.md:182`）。
- 不改 `flow.md` §12 里除 153/154 两行以外任何一行，不改 §5 提交纪律、§6 换届、§7 体检。
- 不动任何角色硬边界编号与条数（Leader 13 / 总管 8 / DevOps 10 / QA 6 / BotBuilder 8 / 助理 8）。
- 不动 QA 的验收归属、不动总管核证据的地位。
- 不新增角色、不建频道、不改平台 instructions（等提交授权后由本团队按 `来源` 行重贴）。

## 5 输入 / 输出

- 输入：用户对话与 `flow.md` §14 现文；`notes/designs/` 内既有 6 份 Spec 的字段习惯。
- 输出：六份 core 中 2 份的改动 + `flow.md` 8 处 + `openbot.md` 新节 1 处 + 生成物 + CHANGELOG；Leader 的需求规格仍是第 1 步的唯一产物。

## 6 `roles/Leader.md:18` 替换原文（历史草稿，以磁盘文本为准）

本条已由 §12.1 取代：实际落盘的两段见 `roles/Leader.md:18-19`，逐字版在 `C:\Users\lidon\OpenBot\Shared\Transfers\WO-2026-12-01-spec-ownership-devops-delivery.md`。下面的草稿含两句被 `references/backends/openbot.md` 否决的口径（「成员回话」可等、「每个等待有上限」），不要照抄。

```
- 交付即回传：每次交付——做完了、阻塞了、要等人——都在回传里写清当前状态与下一步接手人；交付必须留证据（改了什么、怎么验的、哪些没验），拆出的块收口后把结果同步给承接它的那一方。派活一句话给全（拥有 / 禁改 / 计划 / 预算 / 只读清单 / 完成定义 / 验收人实名），派活后先确认这一单真的开始跑了，只登记了负责人不算派活。
- 等待只做兜底：只等平台自己看得到的事实（对方那一轮跑完 / 代码检查结果 / 成员回话 / 事实事件），不等「对方会去翻状态」，状态位只当看板记录。每个等待有上限，到期自检一次；事件先到就立刻醒。一目标一规则，挂前查重，目标达成或派单作废即收口。本平台写法见 backend 的「等待与提醒」。
```

（现段 554 字 → 两段约 300 字；删掉的是 2h/4h 硬时限、状态位清单、按人订阅、唤醒后四步、提醒失效判据——这些是 Multica 的机制，OpenBot 上无对应物。）

## 7 `references/backends/openbot.md` 新增节正文（照抄，勿改写）

```markdown
## 等待与提醒

- **默认不开等待**：队友回话、代码检查结果这类「会自己回来」的事实，不开等待——`send_message` 的回复会作为新消息回来，派完活结束本轮即可。
- **只等平台自己看得到的外部事实**：长构建、稍后才有结果的外部动作（约 15 分钟以上、跨轮），用 `openbot.await_event({note})` 开一个等待，写明等什么，然后结束本轮；等待会显示在用户界面上。
- **唤醒来源只有两种**：你自己的某个 routine 下一次运行（可用 `routineId` 锁定单一 routine），或本地脚本发出带 `waitId` 的事件。**没有「队友回话」「提交完成」这类通道**，所以不要拿它等队友。
- **上限靠 routine**：等待本身没有超时；要「到期自检」就把周期写成 routine，否则它只会一直等下去。
- **查询与收口**：`openbot.list_waits()` 列自己的等待（给 `agentId` 可看别人的）；事件到了或不再需要时 `openbot.close_wait({waitId})`，不收口会一直挂在用户界面上。
```

要点原文（供核对，勿直接粘贴）：

- **队友回话不需要挂等待**：`send_message` 的回复会自动作为新消息回来；给队友派活后结束本轮即可，别用等待代替。
- **长外部事件**：超过约 15 分钟、跨轮才出结果的事（长构建、稍后再查），用 `openbot.await_event({note})` 开一个等待并在用户界面显示，写明等什么，结束本轮。
- **唤醒来源只有两种**：你自己的某个 routine 下一次运行（`routineId` 可锁定单一 routine），或本地脚本发出带 `waitId` 的事件。**没有「队友回话 / 提交完成」这类唤醒通道**，所以不要拿它等队友。
- **上限靠 routine**：等待本身没有超时；要「到期自检」就得把周期写成 routine，否则它只会等下去。
- **查询与收口**：`openbot.list_waits()` 列自己的等待（给 `agentId` 可看别的 agent 的）；请求完成或做不了时 `openbot.close_wait({waitId})`，不收口会一直挂在用户界面上。

## 8 判定（可判真假）

1. `grep -n "方案设计\|架构分析" skills/role-factory/references/flow.md` 只剩 `:182` 术语行与 `:186` 带 `(DevOps)` 的那行，不出现「（Leader」。
2. 承接方明确：`grep -n "出 Spec\|写 Spec" skills/role-factory/references/roles/DevOps.md` 至少 1 处；`grep -n "写 Spec" skills/role-factory/references/roles/Leader.md skills/role-factory/references/flow.md` 的每个命中行都不得把 Spec 写给 Leader（`flow.md:153` 那一行必须含「DevOps」）。
   - 改后实测（2026-12-01）：本条原写成「`roles/DevOps.md` 至少 1 处 `写 Spec`」，而实现用的是「出草案」，纯字面命中为 0——判据措辞过窄，已改成上面这种语义判。
3. `grep -rn "Spec 落点" skills/role-factory/references/` 的命中只允许出现在三处：`roles/DevOps.md` 的定义处，以及 `flow.md:164`、`flow.md:186` 两个指针行。
4. 六份硬边界编号连续且条数与 §4「不做」一致（脚本 `scripts/validate.py` 现有检查 + 人工计数）。
5. `references/backends/openbot.md` 有 `## 等待与提醒` 节，且 `roles/Leader.md` 里「backend 的「等待与提醒」」所指的节在该文件存在。
6. `validate.py --strict` 0 error 0 warning；`pytest tests -q` 与基线同为 70 passed / 3 skipped；`TEMPLATE-roles.md` 由脚本两次生成同 hash。
7. 六份仍自包含：无一句必须去读另一个角色文件才能执行（`build_roles.py:9-12`）。

## 9 失败模式与回滚

- **最坏情况**：Spec 由实现者写，判据被悄悄放宽，验收拿到一份自洽但跑偏的方案 → 见 §11 的判据映射表，缺行即打回。
- **第二坏**：`flow.md:53`「不动角色职责」被后来者当成违规 → CHANGELOG 置顶条必须原句写「本轮有意变更分工：第 3 步执行人 Leader → DevOps，§3「不动角色职责」不适用于本次」，否则下次体检会判违规。
- **第三坏**：`flow.md:46` 与 `:200` 漏改，第 3 步在另一处又被还给 Leader，改动等于自我抵消 → §8 判定 1、2 就是为这个漏改设的。
- **回滚**：全部为文本改动，`git revert` 单笔即可；无数据迁移、无外部状态。生成物 `TEMPLATE-roles.md` 随脚本重生成，不手工恢复。

## 10 依赖与顺序

1. 先落「减肥」那 9 项 M 的提交（当前工作区指纹 `ffa013db…`），否则本轮 diff 会与前一轮混在一起，QA 无法按指纹绑范围。
2. 再改 `roles/DevOps.md` 与 `roles/Leader.md`（同一次提交，两者互为指针，分开提交会中间态断链）。
3. 再改 `flow.md` 8 处 + `openbot.md` 新节。
4. 重生成 `TEMPLATE-roles.md`、升 `SKILL.md` 版本、写 CHANGELOG。
5. QA 终验 → 提交（不 push）→ 提交后按 `来源` 行同步 6 份角色工作区 `AGENTS.md` 与 6 处平台 instructions。

## 11 两问的正面回答

### 11.1 第 3 步换人后，谁有权技术否决

总管口径「可逆技术选择 DevOps 自定；技术分歧由出方案并承担代价的 DevOps 先定，专家只能在事实层面挑战；契约与不可逆改动才允许专家否决并记账」——**同意主干，但「契约」与「不可逆」这两个形容词必须换成清单，否则每次分歧都要先吵一句「这算不算契约」**。建议机械口径：

- **DevOps 自定**：文件放置、命名、库用法、内部结构、实现顺序、可逆的默认值。
- **事实挑战（不是否决）**：Leader 与 QA 用 `file:line` 或可复现命令指出「这条方案会撞上某处既有语义」。挑战一旦可复现，就转为**必须修**，DevOps 不能以「技术上更好」驳回；驳回只能靠「给出另一条可复现证据」。两轮各说一条还不收敛 → 交总管，总管再定不了就转用户，不进入第 3 轮。
- **专家否决（记账）**：限五类——新增依赖、改门禁或阈值、改公开接口语义 / 数据格式、不可逆数据操作、跨项目契约。否决要写在 Spec 待决段并记入账本，DevOps 可换方案但不得绕过。
- **理由**：否决权给专家是因为代价由别人承担（用户、其他项目、不可逆数据），不是因为专家更懂实现。清单外的事项专家只有挑战权，没有否决权。

### 11.2 判据怎么不被实现带偏

三道机械闸，全部可 grep：

1. **判据映射表（Spec 内必填）**：Leader 需求规格里每条判据编号 `R1…Rn`，DevOps 的 Spec 必须给一张表：`| R 编号 | 本方案如何满足 | 验证手段（命令 / 测试名 / file:line） |`。表里**不得出现未在需求规格登记的新编号**；满足不了写「无法满足 + 原因 + 建议改哪条判据」，由 Leader 决定改判据还是改方案。
2. **评审只核这张表**：Leader 第 2 步以外的「方案评审」只做一件事——逐行核 `R` 是否齐、验证手段是否可跑；缺行即打回。判据本身不在这一轮改。
3. **验收只按 Leader 判据**：`flow.md:189` 补一句「判据以 Leader 的需求规格为准，Spec 自增判据不采纳」，QA 遇到 Spec 与需求规格判据不一致时按需求规格判、并把不一致写进审查块。
4. **机械化**：`grep -c "^| *R[0-9]"` 数量等于需求规格判据数；QA 侧把这张表当输入之一，与 diff 对照。

## 12 待决（4 条已由总管裁定，施工按此为准，不再自行取舍）

1. **「方案评审」由谁做——Leader**。产出方与验收方不可合：DevOps 写方案、Leader 评方案，Leader 核的是判据映射表有没有缺行。第 2 步需求评审不动。
2. **`flow.md:46` 与 `:47`**：`:46` 的「默认合一」改为**「默认分开」**；≤1 文件且无契约影响的改动允许合一，但须在交付里记明；`:47` 原样保留。`flow.md:53`「不动角色职责」改为「分工表述变更须由总管记账」。
   - 同一节的 `:54` 同步改写：原文「需要拆时…拆成「需求」与「方案评审」两个 Bot」在默认分开下自相矛盾（两个视角已分属 Leader 与 DevOps），改为「把两个评审视角拆成两个 Bot」。这不是破坏 `:47`，而是 `:54` 的前提被 `:46` 改掉了。
3. **一致性复审（`flow.md:192`）——仍是 Leader**，不换人。
4. **等待——默认不开**。跨轮只等平台看得到的外部事实（routine 下次运行、带 `waitId` 的本地事件）；等队友回话一律不开等待，本轮做完或结束回合。§7 正文按此写定。

## 13 六问

1. 真需要吗——是：用户明确要求，且 `flow.md:46` 与 `:47` 已自相矛盾。
2. 边界——第 3 步执行人与其产出物归属；阶段名、验收归属、硬边界编号不动。
3. 能否更小——不能：只改 `:186` 会导致 `:46`、`:200`、`:164`、`:153-154` 四处仍把 Spec 还 Leader，改动自我抵消。
4. 失败会怎样——判据被实现者放宽；已由 §11.2 三道闸兜住，最坏是退回一轮方案评审。
5. 有无现成做法——仓内即有：`notes/designs/` 的 Spec 字段与 `flow.md:164` 的落点判定，整段搬给 DevOps，不新造。
6. 谁验收、用什么判——QA 按 §8 七条判；提交由 DevOps 唤醒 `[[ccccc]]`；本轮不 push。
