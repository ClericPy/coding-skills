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

角色名一律裸名（`Leader` / `DevOps` / `QA`），跨项目复用同一批 agent，不按项目加前缀；项目归属用 squad 表达，不用改名表达。只有用户要按项目粘贴不同指令（同一角色多套提示词）时才复制独立副本 `agent create --name <project>-<Role>`，那时才加前缀。

- 每个项目的开发团队 = 一个 **squad**：`name` = `<project>`，`leader` = `Leader`，成员 = `DevOps`、`QA`；多项目就是多个 squad 共用这三个 agent。
- 用户在 squad 里放哪个人是平台事实，先 `squad list` 核对，不要凭假设。
- `squad update <id> --handoff-mode leader`：成员答完自动回 Leader，成员之间不直接派活。这就是「上下文限定在 Leader 手里」的平台级实现，比写在每个 role 的 instructions 里可靠。
- squad 的 `instructions` 会进 Leader briefing 与每个成员的 brief：写路由契约（总管 → Leader → DevOps / QA；跨项目契约、范围变更、需拍板回总管），别写角色职责（职责在各自 instructions 里）。
- 派活：`multica issue create --title ... --assignee <project> --project <project-id>`（指给 squad 时平台路由到 `leader_id`）；leader 内部再 `--assignee DevOps` / `QA` 派子 issue，名称照抄 agent 实际名（副本才带项目前缀）。
- 总管不直接派 DevOps / QA 的开发单；Leader 不可用时才直派，并在 issue 里写明原因。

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
| 派活 | `multica issue create ... --assignee <name-or-id>` | `--status todo` 会立刻起 run |
| 运行历史 / 用量 | `multica agent tasks <id>`；`multica runtime usage` / `runtime activity` | 单会话上下文体积没有接口 |
| runtime 列表 | `multica runtime list` | `runtime get` 不接受 `--output`（实测报 `unknown flag`） |

## 字段与限制（实测 + 平台口径）

- `name` 必填，中文 / 英文都行（实测 `助理`、`Leader`、`DevOps`、`QA`）。没有独立显示名，`name` 就是显示名。**通用角色一律裸名**，不加项目前缀、不加括号或后缀（`coding-skills-QA`、`Leader(coding-skills)` 这类写法一律不建）；`<project>-<Role>` 只给项目级独立副本。`name` 在工作区唯一：同名已存在时 `agent create` 直接报 `Request conflict: an agent named "<name>" already exists`，先查重再建。
- `description` ≤255 码点、目录用、运行时不读（见上）。超限未实测。
- `instructions` 无长度上限（实测 3k 字符正常）。**Windows 上 CLI 传入后换行被写成 CRLF**，比对文本先归一化，别当成漂移。
- 权限：`--permission-mode private | public_to`（默认 `private`）。团队可见可调 = `--permission-mode public_to --public-to-workspace`；忘了加就只有 owner 能调，成员和 Leader 都指不动。
- 模型：`--model` 空 = runtime 默认（实测写入为空串）。Pi runtime 的标识形如 `magpie/group/low`；`--thinking-level` 必须与该模型配对，daemon 不认会拒。**本技能不替用户选模型**，给推荐并标【推荐】。
- `max-concurrent-tasks` 1–50，默认 6。
- 记忆 / 频道 / 定时 / browser profile / webhook：agent 上没有对应字段，写「不适用＋原因」。定时任务走 `multica autopilot`（另一入口，未实测）。
- 技能库是**工作区副本**（`multica skill import` 导入、`skill refresh` 同步），不是仓库源。导入会与仓库 `skills/` 分叉，与「改技能只改仓库源」的红线冲突 → 默认不导入，写「不适用＋原因」；用户点名要技能库副本时，先说明分叉风险与 `skill refresh` 的同步法再导。本仓 `skill list` 实测为空。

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

- 换届：旧身 `agent update --name retired-<name>` 腾名字 → 新建同指令新身 → 旧身写交接摘要 → `agent archive` 旧身（可 `restore`）。没有跨 agent 记忆迁移（无 memory 字段），摘要由旧身写、用户决定留不留归档身。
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