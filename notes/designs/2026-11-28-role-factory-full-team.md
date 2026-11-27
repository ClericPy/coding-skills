已实现·QA 已验收（head ec765ed）　（2026-11-28 修订：用户已拍板 4 项待决 + 2 处新口径）　〔2026-11-28 命名契约已被 f12c319 取代：通用角色 `name` 为 `<Role>` 无项目前缀，项目角色仍 `<project>-<Role>`；本记录第 18 / 28 / 47 / 116 行按当时规则保留〕

# role-factory：一次调用建全团队（含通用分组、语言与字段完整性）

## 为什么

用户在 coding-skills 实操后提四条：①通用角色（总管/助理/BB）没有分组落点，总管落在未分组、靠手挪；②侧栏「未分组」里的 `coding-skills` 被当成多余分组；③各角色 description 是否按技能要求配全；④诉求是「一次把角色建到位」，不要最小团队口径，默认建总管+助理+BB，指明项目再补专家/DevOps/QA，先建 BB 再由 BB 建其余。当前技能按「照单不全建」写，与④正面冲突；另经用户拍板追加两项：角色与分组名随对话语言翻译、建团队时禁止建频道（仅点名才建）。

## 现状（REALITY）

- REALITY: 默认集合 finding 明写「不是照单全建」，推荐组合按最小团队给 `skills/role-factory/SKILL.md:39`、`skills/role-factory/SKILL.md:45`
- REALITY: 通用分组规则 finding 全文只定义 `section`=项目分组名（与 project 同名），无「通用」分组落点 `skills/role-factory/SKILL.md:50`、`references/flow.md:7`、`references/flow.md:101`
- REALITY: 频道策略 finding 建角色分步把频道写成必做动作「用 create_channel / channel_set_instructions」，无任何「不建 / 仅点名才建」约束 `references/backends/openbot.md:34`；历史教训：2026-11-27 团队首次组建时据此刻度默认建了频道，属错误操作（`list_channels` 现存 1 个团队频道）
- REALITY: 自举建序 finding 无「先建 BB、其余由 BB 建」规则；BB core 只写「按 role-factory 执行模式」`references/roles/BotBuilder.md:5`
- REALITY: 角色可选标记 finding 助理/BB 标题带「·可选」、PREAMBLE 写「两个可选」 `references/roles/助理.md:1`、`references/roles/BotBuilder.md:1`、`scripts/build_roles.py:33`
- REALITY: description 契约 finding 现网 4 个 Bot 的 description 为摘要+指针，与「core + 附加行」契约不符 `references/flow.md:9`；用户已定摘要+指针为标准，故改契约而非改 Bot
- REALITY: 来源行版本 finding 四份工作区 AGENTS.md 末行 `v1.5.2`，技能现为 `1.10.0` `skills/role-factory/SKILL.md:5`（旧身不整改，见下）
- REALITY: 命名契约 finding 现网名为 `总管`/`QA` 等，不匹配 `<project>-<Role>` `references/flow.md:6`；用户定为增强制校验、现网由用户自己重建
- REALITY: 字数闸门 finding「字数只降不升」禁止净增，与新增默认集合/语言规则冲突 `skills/role-factory/TEST.md:14`
- REALITY: 频道身份 pass `a84a7d1a-…` 是频道「coding-skills」，非分组（`list_channels`、`list_sections`）；技能缺「建团队不建频道、建了才归组」规则
- REALITY: 侧栏分组 pass 现有「待下线 / coding-skills / 通用」三个；总管→通用，专家/DevOps/QA→coding-skills（`list_sections`）

## 应然（目标形态）

1. **默认集合**：一次调用默认建 总管 + 助理 + BotBuilder；用户指明工作目录/项目要开发团队时，追加 专家 + DevOps + QA。
2. **建序（自举）**：先建 BotBuilder → 其余角色由 BB 按本技能执行模式建。退化路径写死：无建权限 ⇒ 调用方自己按清单建并注明「未自举」；BB 建失败或用户未启用 BB ⇒ 停在「总管 + 缺口报告」，不静默降级。建团队流程中**不建频道**（见第 6 条）。
3. **分组**：「通用」分组放 总管 / 助理 / BotBuilder；项目分组 `<project>` 放该项目开发团队（专家/DevOps/QA）；分组名随语言翻译，`section` 与 `title` 同源。
4. **命名（增强制）**：`name` 必须 `<project>-<Role>`，不合规报错并给合规候选，不自动改名；现网不合规已由用户在验证时重建，本轮不建整改单。
5. **description**：`职责摘要 + 「完整规则见工作区 AGENTS.md」指针 + flow.md §10 临时目录附加行`，≤2000。
6. **频道（硬禁止）**：建团队流程里不得建频道。只有用户明确点名「要一个群 / 频道」时才执行，且执行前先说「所有成员都会各读一遍，成本翻倍」并等用户确认。禁止把任务、交付块、验收结论发到频道；任务流转只有「用户 ↔ 总管 ↔ 单个角色」。理由：默认建频道是错误操作，一次发送全员各读一遍，白烧 token。

## 语言白名单（判定依据＝用户对话语言）

| 对象 | 处理 | 中文对话 | 英文对话 |
| --- | --- | --- | --- |
| 角色名/标题/正文称呼 | 译 | 总管 / 专家 / 助理 | Manager / Architect / Assistant |
| 角色 QA / DevOps / BotBuilder | **不译**，始终英文 | QA / DevOps / BB | 同 |
| 侧栏分组 | 译 | `通用` | `General` |
| 项目分组名 | 不译（英文 kebab） | `coding-skills` | 同 |
| `name` 的 Role 段 | 用该语言定稿名 | `coding-skills-总管` | `coding-skills-Manager` |
| 路径/命令/字段名/代码标识 | 不译 | 原样 | 原样 |

## 字段完整性检查表（Openbot 实测，2026-11-28）

| 层 | 项 | 判定 | 本次 4 个角色实际 |
| --- | --- | --- | --- |
| 身份 | name | 必填，严格 `<project>-<Role>` | ❌ 现网为 `总管`/`QA`（用户将重建） |
| 身份 | title | 必填，`<Role> · <section>`（通用角色取「通用」，项目角色取项目名；2026-11-28 总管裁定） | ✅ `<Role> · coding-skills（摘要）` |
| 身份 | description | 必填，摘要+指针+§10 附加行 ≤2000 | ⚠️ 摘要+指针齐，缺附加行 |
| 身份 | initialMessage | backend 必填（Openbot） | ⚠️ 不可回读，未核对 |
| 身份 | avatar | 不填（有 avatarSeed 亦可） | — 未设 |
| 身份 | section | 必填 | ⚠️ 总管=通用（规则缺失）、其余=coding-skills |
| 指令 | instructions（AGENTS.md） | 必填，末行来源行 | ✅ 42/42/58/48 行，来源行在 |
| 智力 | provider/model/effort | 必填 / effort 建议 | ⚠️ pi + deepseek-v4.1-flash，effort 未核对 |
| 智力 | backupModels/account | 有条件 | ⚠️ null / default |
| 边界 | access/permissions | 必填，仅用户可放宽 | ✅ full / full |
| 边界 | computerUse/notifications | 必填 | ✅ true / true |
| 能力包 | skills | 有条件 | ⚠️ `read_agent` 为空，工作区有 3 个托管技能，未核对 |
| 能力包 | MCP / browser profile | 有条件 | ✅ computer_use / shared |
| 记忆 | memory/tables/vault/keys | 必填（口径） | ⚠️ `read_agent` 不含，未核对 |
| 触发 | routines | 不填（默认无） | ✅ [] |
| 协作 | channel/lead/instructions | 条件（不建频道则写不适用＋原因） | ✅ 同一频道，lead=总管 |
| 交付 | artifacts/tools/self-check | 不适用＋原因 | — 未写 |

## 范围

做：改规则文字（默认集合、建序、分组、语言白名单、频道策略、description 口径、命名增强制）、BB/助理「可选」标记、`build_roles.py` 摘要提取与 PREAMBLE、重生成 `TEMPLATE-roles.md`、README 两行、CONTRIBUTING 一行、TEST.md 第 10 与第 12 条、CHANGELOG。
不做：六份 core 的职责与硬边界编号不动（唯一例外：删「（可选）」字样，见清单 15）；**不整改现网 4 个 Bot**（用户自行清理重验）；不创建任何频道；不改 `validate.py` 检查项与阈值；不碰已安装副本。

## 判定（DevOps 交付逐条给输出）

- J1 `grep -c "照单全建" skills/role-factory/SKILL.md` = 0；默认集合与建序（先 BB）可读到。
- J2 分组规则含「通用放 总管/助理/BB、项目分组放该项目三职能」≥1 处，且 `flow.md` §0/§9 的 `section` 行不再只说「项目分组名」。
- J3 频道写成「不建 / 仅用户点名时建、建前说成本并等确认、不用于派活」，含 token 理由一句。
- J4 两条退化路径（无权限、BB 失败）各一句「报缺口停下 / 降级继续」写死。
- J5 字段检查表进 `references/binding.md` 或 flow.md，含「必填/有条件/不填」三态。
- J6 `validate.py --strict` 0 error 0 warning；`tests/test_verify.py` 全过；`tests/test_install.py` 全过或离线跳过；`build_roles.py` 二次运行无 diff；六份 core 摘要拼装 ≤2000。
- J7 description 口径为「摘要+指针+附加行」，`references/flow.md:9`、`SKILL.md:63` 已同步；`build_roles.py` 的 `summary_of()` 取**首个正文行**（跳过 `#` 标题与空行，去 `>` 与「职责：」前缀）作摘要，并卡总长 ≤2000。
- J8 `grep -rn "不译" skills/role-factory` 能读到白名单（QA/DevOps/BotBuilder 不译；总管/专家/助理 与 通用分组随语言）。
- J9 `grep -rn "create_channel" skills/role-factory/` 每处命中附近都能读到「仅用户点名」或「不建」；`openbot.md` 建团队分步里已删除该步骤（保留则必须标注「仅用户点名时」）。
- J10 `grep -rn "频道的所有成员都会各读一遍" skills/role-factory/` 命中 ≥1，且历史教训句可读到。

## 改动清单（交 DevOps 照做）

1. `SKILL.md:39` 改默认全建；44–48 推荐组合改写为「默认集合 / 加开发团队 / 多项目并行」。
2. `SKILL.md:50` 补分组与语言白名单一句（指向 flow.md §0）。
3. `SKILL.md:54-56` 前置一步「0 建序」：先建 BB → 其余交 BB；两条退化写死。
4. `SKILL.md:63` description 改为「摘要+指针+附加行」。
5. `flow.md:7`、`:101`：分组、语言、频道策略；§0 增分组取值（通用 / `<project>` / 待下线）与语言白名单表。
6. `flow.md` 新增「建全流程」小节：默认集合、建序、退化、禁止建频道、禁止把任务/交付块/验收结论发频道、交付核对。
7. `openbot.md:31`：删掉建团队分步里的 `create_channel` 步骤（保留则标注「仅用户点名时」）；写「所有成员各读一遍、成本翻倍」说明与「历史教训：2026-11-27 首次组建默认建频道，属错误操作」；「建了才 assign 进分组」。
8. `助理.md:1`、`BotBuilder.md:1`：`·可选` → `·默认`；说明句改「默认建，随项目扩展」/「默认先建，由它建其余」。
9. `build_roles.py:33` PREAMBLE 改写；新增 `summary_of()`：跳过 `#` 标题与空行、取首个正文行、去 `>` 与「职责：」前缀作摘要，拼「指针 + §10 附加行」后 ≤2000。摘要不另写，改摘要即改 core。
10. 重跑 `build_roles.py` 生成 `TEMPLATE-roles.md`（勿手改）。
11. `README.md:14`、`:47`：去「可选」，补默认全建、分组与语言口径。
12. `TEST.md:14` 第 10 条改为「净增须先删等价条款并在 CHANGELOG 写明实测值」；第 12 条补默认集合核对与「无 create_channel 步骤」核对。
13. `CHANGELOG.md` 记 `feat:`，含字数前后与门禁输出。
14. `tests/`：仅 `test_verify.py:714` 拷 TEMPLATE 比对，预计不改；validate 报错只改生成物、不改校验逻辑。
15. `references/roles/总管.md:36`：交棒行「零碎排查→助理（可选）」删「（可选）」二字，其余不动（已裁定，见下节）。
16. `CONTRIBUTING.md:13`：目录说明里的「可选助理 / BotBuilder」改为与默认集合一致，只改这一句，不动硬规则条文。

## 分档与批次

B 档：单仓、文本与生成物，约 12 文件、authored ≈200 行（生成物不计）。两批：批 1（1–9）规则与角色源，回退 `git checkout -- skills/role-factory`；批 2（10–13）重生成＋文档＋CHANGELOG，回退同上且生成物可重跑。批 2 依赖批 1 定稿文案。

## 失败模式 / 回滚

摘要超 2000 或 core 首行不是定稿摘要 ⇒ `build_roles.py` 报错，先删等价条款再看是否需加「摘要：」行。PREAMBLE 变更未重跑 ⇒ validate 报 TEMPLATE 不一致，重跑即可。README 未同步 ⇒ 索引检查红。回滚：全为跟踪文件，`git checkout -- <path>`；无数据迁移、无外部副作用。

## 依赖与顺序

专家出 Spec（本文件）→ 总管复核 → DevOps 批 1 → 重生成 → 批 2 → QA 验收（Spec 用 `[[code-review-expert]]` 口径，闸门用 `[[yyyyy]]`）→ 总管登记。

## 已定（本轮）

1. 命名：增强制校验 `<project>-<Role>`，不合规报错给候选；现网不整改。
2. description：摘要 + 指针 + 附加行（原契约作废）。
3. 语言：译 总管/专家/助理 与 通用 分组；QA/DevOps/BB 与 project 名不译；`section` 与 `title` 同源。
4. 频道：硬禁止默认建；仅用户点名「要群 / 频道」才建，建前说成本并等确认；任务链只走「用户↔总管↔单角色」。
5. 现网 4 个 Bot 与来源行版本落后：不建整改单，用户验证时重建。

## 待决

无阻塞项。

## 已裁定（2026-11-28，DevOps 回问两处）

1. **摘要取哪一行**：取首个正文行，不取 markdown 标题。「各 core 补独立摘要句」被否决（增字数、与 TEST.md 第 10 条冲突），故 `summary_of()` 现实现为准，Spec 措辞已改。
2. **总管交棒行**：授权删「（可选）」两字（清单 15）。一致性修正，不属于职责/硬边界编号变更；仅删词，字数只降。
3. **CONTRIBUTING.md:13**：纳入范围（清单 16），与 README:14 同类文本同步，只改这一句。

## 六问

1 真需要吗：是，用户实操已踩三次。2 边界：只改 role-factory 文本与生成物。3 能否更小：已砍到 13 文件（含两处一句一致性修正），core 职责段不动。4 失败会怎样：门禁红，一条命令回滚。5 有无现成做法：复用现有 PREAMBLE 生成链与 binding.md 九层，不新增机制。6 谁验收：QA 按 J1–J10 与两道门禁判，结论只认 QA / 接管人 / 用户。