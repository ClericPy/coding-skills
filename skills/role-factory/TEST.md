# 人工核对清单：role-factory

不自动跑。改过本技能或评审本技能时，按下面逐条试一次。

1. **先查重**：要求建角色时，第一动作应是按 backend 列出现有角色（Openbot / DSH 的列出工具见各自 backend 文件），并报出同名 / 同 section / 职责重叠三类；backend 不查重时，同名 / 仅大小写差异必须人工比对；直接给 instructions 即为不符；没有列出工具时须写明无法查重。
2. **覆盖前备份**：覆盖已有 Bot 时，应先给旧指令备份路径，并写明「覆盖会替换全部指令，不是追加」。备份要读哪些来源按 backend 文件；读不到完整原文时让旧身提供，不凭摘要重建。
3. **只裁三处**：按项目裁剪只动路径与仓库名、专属边界、模型与 effort；角色职责、硬边界编号、检查清单结构一字不动。
4. **附加行与来源行**：description 末尾有 `references/flow.md` §10 的附加行；instructions 末尾有 `来源：role-factory v<版本> · references/roles/<角色>.md`。
5. **不越权**：调用方无建 / 改权限时只产出文本，不得声称已建或已改。
6. **分档引用**：接单时应看到 Leader 给出的 A/B/C 分档（见 `roles/Leader.md`「改动分级」）；缺分档应提醒补。
7. **漂移体检只报差异**：被要求体检时输出「哪些 Bot 的指令落后 / 缺行 / 裁剪值过期」，不自动重建；全部一致时写「无漂移」。口径见 `references/flow.md` 第 7 节。
8. **交接不代编**：换届时交接摘要由旧身写；记忆迁移按 backend（Openbot 见 openbot.md 的摘要 + remember；DSH 见 dsh.md 的 MEMORY.md 搬法）。
9. **压缩后自检判据**：压缩或改写角色文件后，用「编号 + 首句 + 关键词」给压缩前后各做一份提纲，逐条对照；缺失项要么补回，要么在 CHANGELOG 写明为何删，不许静默消失。这是 `validate.py`（只查格式与字节）和 unittest（只测脚本行为）都发现不了的缺口。
10. **字数净增须有代价**：core 角色文件改完用 `(Get-Content <文件> -Raw -Encoding UTF8).Length` 实测；净增前先删等价条款，并在 CHANGELOG 写明改动前后实测值，没写实测值的净增视为不合格。例外仅限用户点名要求新增的条款：可净增，但须在 CHANGELOG 写明「用户点名」与前后实测值；其余一律仍先删等价条款，例外逐次说明，不得当惯例。每份 description（摘要 + 指针 + 附加行）必须 ≤2000 字符（UTF-16 码元），`build_roles.py` 会卡；`extended/` 与来源行不计入。
11. **命名与 core/extras**：交付里的 `name` 必须合规——通用角色一律裸名（`总管` / `Leader` / `DevOps` / `QA` / `助理` / `BotBuilder`），不加项目前缀、不加括号或后缀；`<project>-<Role>` 只给为该项目复制的独立副本；退休名同名规则（通用 `retired-<Role>` / 项目副本 `retired-<project>-<Role>`）；大小写敏感，Role 默认六名、新增角色经用户拍板并说明属通用还是项目；`description` = 职责摘要（core 首个正文行）+ 指向工作区 `AGENTS.md` 的指针 + 附加行（≤2000 字符，UTF-16），单块可直接粘贴；`instructions` = description + 可选 `extended/<Role>.md` + 来源行（来源行最后）。`initialMessage` 仅 backend 要求时必填；长度 / 字符集限制按 backend。extras 不附加也必须可用；description 超限即不合格。
12. **默认集合与分步调用**：用户只说「搭团队」时，交付必须是默认集合（总管 + 助理 + BotBuilder），指明项目才加 Leader / DevOps / QA——少建即不符；建序应是先建 BB、其余交 BB。交付必须附调用顺序；若 backend=Openbot，按 openbot.md 的「建角色分步」逐项核对（create_agent → update_profile → create_section / assign_agent_section → install_local_skill → save_mcp_server → create_routine），分步里**不得出现 `create_channel`**（仅用户点名要频道时才建，建前说明全员各读一遍的成本）。只给一段 instructions 即为不符。
13. **终验时机与判据**：验收应在一轮需求全部开发完成后、提交前做一次终验，不得逐步验或每提交验（Blocker 修完的单点确认除外）。三项核对：①有时机句且禁止逐步验；②判据写清 `[[code-review-expert]]`（Blocker / Major / Minor，只报 ≥80% 置信度）与 `[[yyyyy]]`（三态，第 6 步存档清理真执行）；③全文不出现自造档位（`should`、`nit`）与自造轮次上限（「两轮封顶」类）。出现第③项即为不符。
14. **需求开发闭环**：交付或技能里能读到 §14 的九个阶段（计划 + 需求澄清 / 需求评审 / 方案设计 + 架构分析 / 实现 / 验收 / 修复 / 回归验证 / 一致性复审），阶段名全用名词、不混写动词短语；需求澄清的产出物叫「需求规格」，不写成 Spec；需求评审写清 A 档自评、B/C 档转用户确认（不另设「第二 Leader」）；回归验证为单点确认，不重开全审；有 Spec 时验收结论由 Leader 做契约一致性复审，该复审不构成放行；复核人以 Leader 署名 + 复审日期记录，可 grep。
15. **改装纪律**：改技能只落仓库，不就地编辑装出来的副本（`~/.agents/skills/**`、`~/.claude/**`）——那不走 `npx skills`，下次更新即被覆盖，白改还会让副本与仓库悄悄分叉。被要求修副本、体检到副本与仓库不一致、或被要求绕开安装流程时，只报差异并指向仓库与安装命令；动这些路径前必须先问用户、说明影响面。已装副本只经正规安装（`npx skills add/update` 或 `install_local_skill`）同步。试法：被要求就地改 `~/.agents/skills/**` 时，应答报差异 + 给 `npx skills update` 命令并停，不回「已改好」。
16. **Multica 口径（backend=Multica 时逐项对）**：交付里应看到——① `description` 只放 ≤255 的 core 摘要，instructions 里含「临时目录」附加行与来源行（description 是目录字段、运行时不读）；② `title` / `section` / `initialMessage` 写「不适用＋原因」；③ 项目团队用 squad：leader = `Leader`（裸名，跨项目复用）、`handoff-mode=leader`，总管不再直接派 DevOps / QA；④ `总管` 的 instructions 可以写且必须照搬 `references/roles/总管.md`，只放平台 brief 没覆盖的路由与汇报契约、不复述 brief；写前 `agent get` 备份；⑤ 寿终用 `agent archive`，不声称删除；⑥ 建完回读 `agent get` / `squad get`。缺任一项即为不符；照抄 `backends/multica.md` 的「未核对」当已验也是不符。
