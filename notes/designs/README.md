# 设计落盘索引

B/C 档改动的 Spec 落在这个目录，命名 `<YYYY-MM-DD>-<slug>.md`；首行写状态，取值固定四个：`草案` / `待评审` / `已定稿` / `已作废`。

加一份就往下表加一行；状态变了改一行，不另起文件。作废的保留，别删——下游可能引过它的原文。

| 日期 | 主题 | 状态 | 指针 | 备注 |
| --- | --- | --- | --- | --- |
| 2026-11-28 | role-factory 一次建全团队（默认总管+助理+BB、项目加专家/DevOps/QA、通用与项目分组、语言白名单、频道默认不建、字段完整性） | 已验收 | [2026-11-28-role-factory-full-team.md](./2026-11-28-role-factory-full-team.md) | B 档；4 项已拍板；QA 判 PASS（head 0e0f5ce）；nit 与 Major/Minor 收口至 54b4d66，未 push |
| 2026-11-28 | QA 终验口径（提交前一次终验，按 code-review-expert / yyyyy 两技能契约，删自造档位与两轮封顶） | 已定稿 | [2026-11-28-qa-final-review.md](./2026-11-28-qa-final-review.md) | A 档但改 3 文件；J1–J9 已自检，已实现并验收（head 5a8823f；extended/QA.md 同步在后一笔） |
| 2026-11-28 | 两处 Minor 裁定（emoji 口径改基线一处；CONTRIBUTING 硬规则 6 加 core 自包含例外） | 已定稿 | [2026-11-28-rulings-minor.md](./2026-11-28-rulings-minor.md) | 行级编辑，已实现并验收（head 5a8823f） |
| 2026-11-28 | 需求开发闭环（需求澄清 / 需求评审 / 方案设计 / 架构分析 / 实现 / 验收 / 修复 / 回归验证；单一写入者；专家一致性复审不放行） | 已定稿 | [2026-11-28-dev-workflow-loop.md](./2026-11-28-dev-workflow-loop.md) | B 档；132 行；J1–J15；术语统一、轮次 1→2→3→4 不跳步、轮次硬上限（全审 2 次 / 修复 3 轮 / 同一 Blocker 连续 2 轮）、单一写入者三类例外、复核人署名进第 9 步；落地提交至 d4857f6（未 push） |
| 2026-11-29 | 任务完成提醒：等待条件只挑平台自判的事实（run 终态 / PR / 成员评论），先挂规则再派活，每次等待带有效期与到期自检，唤醒指令四要素，一目标一规则 | 已定稿（v1） | [2026-11-29-completion-reminder.md](./2026-11-29-completion-reminder.md) | B 档；TASK-13；落点 `roles/Leader.md` 一条 + `backends/multica.md` 新节 + `TEMPLATE-roles.md` 重生成 + CHANGELOG，role-factory 1.16.0 → 1.17.0；实现子任务挂 `--blocked-by` TASK-10 |
| 2026-11-29 | 建单粒度：治理子任务增殖——默认评论、建单举证、同目标不开第二张单、列表整洁度自检；总管建用户故事单、Leader 就地澄清为真实需求；配 Epic/Feature/Story/Sub-task 映射与 INVEST / DoR 判据 | 已定稿（口径 v7，作废三档表 / 落点层级 L / 常驻派单载体 / 「先问用户」） | [2026-11-29-issue-granularity.md](./2026-11-29-issue-granularity.md) | B 档；TASK-10；五处技能文件（含新增 `references/sub-issues.md`）+ `TEMPLATE-roles.md` 重生成 + CHANGELOG，role-factory 1.15.0 → 1.16.0；v5 去角色文件命令行、v6 补 `duplicate-of` 与顶层单确认、v7 顶层单改硬判据（有未关顶层单即禁止新建） |
| 2026-12-01 | Spec 起草权从 Leader 挪给 DevOps（第 3 步方案设计 / 架构分析换执行人；对应技术否决权与技术分歧收敛） | 草案 | [2026-12-01-spec-ownership-devops.md](./2026-12-01-spec-ownership-devops.md) | C 档；6 文件 + 生成物；两问已正面答（否决权改五类清单、判据映射表 + 三道机械闸）；待决 4 条；未开工 |
| 2026-12-14 | DSH backend 改名（`dsh-bot` / `dsh-agent-teams-plugin`）+ 新增官方 Agent 预设 / Agent Team backend（`dsh-presets`）；本地装 3 个预设实测 | 已定稿 | [2026-12-14-dsh-native-presets.md](./2026-12-14-dsh-native-presets.md) | B 档；实验 `@local/dsh-team-presets` 已装、三卡正常；Leader→devops 端到端通过；QA / Team 未验 |
| 2026-12-27 | Bug 修复补齐属性测试（property-based test）：每次修复作适用性判断，适用者补有界、种子可重现、可收缩的最小反例属性测试并固化回归；不适用说明原因，形式化仅可选；规则入 AGENTS §3 / 三角色 / flow §14 | 已定稿 | [2026-12-27-bug-property-testing.md](./2026-12-27-bug-property-testing.md) | B 档；R1–R8 映射；QA 第 1 轮 FINDINGS（F1/F2）已修；第 2 轮验收 PASS（0 Blocker / 0 Major / 0 Minor） |
| 2026-12-27 | TEMPLATE-AGENTS v2 核心稿替换与输出风格偏好迁出 | 已定稿 | [2026-12-27-template-agents-v2-output-style.md](./2026-12-27-template-agents-v2-output-style.md) | B 档；v2 71 行 / 14,514 bytes / 5,923 Unicode 字符（−38.3% 行 / −35.8% bytes / −36.2% 字符）；A 与行为变化已确认，已实施 / 进入验收（以 CHANGELOG 为准） |

索引随仓库走；`notes/designs/` 下的具体 Spec 默认不入库，所以表里的指针可能只在本机存在——换机前自己迁移。
