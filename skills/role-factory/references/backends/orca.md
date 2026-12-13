# Orca backend

主流程见 `../flow.md`；本文件写 Orca 的用法、落点与限制。证据来自用户实际运行的 Orca（总管 / 助理 / BotBuilder / Leader / DevOps / QA 六个角色）与命令原文；本机未安装 Orca（2026-12-12），平台事实未逐条复测，未核对项见文末。

## 用法（先看这段）

1. **隔离单位是 chat，不是 bot**。bot = 角色（SOUL 每次会话重新加载，职责恒定）；chat = 一通电话（上下文独立、互不可见、只增不删）。一需求一套 chat（每个参与角色各一个，互不复用）；同一 chat 不接第二个需求，也不在 Home Chat 里干活。
2. **项目单位是整套角色，不是单个 bot**。一项目一套 `<角色> · <项目>`（Leader / DevOps / QA）：上下文与记忆文件都是 bot 级的，一套角色接两个项目就会串单、串记忆；第二个项目再建一套。总管 / 助理 / BotBuilder 跨项目复用，不按项目复制（按项目裁剪过 SOUL 的除外）。
3. **一个需求的完整链路**：需求工作树（代码住哪）→ item（对账口径，标题 `<项目> · <需求>`）→ 三个 chat（Leader / DevOps / QA 各一个，id 回写 item）→ 干完 `worktree rm`、item 关闭，chat 留着不删。
4. **派活永远走 item + chat**：`orca orchestration send --to bot:<角色> --chat new --item <n> --type handoff`，故事单第一行写项目名与需求工作树绝对路径；后续消息用 `--chat <id>`。
5. **worker 不进这套**：Orca 的 worker 是临时进程、没有 SOUL，只在超长任务里当切片用；角色职责一律由 bot 承载。

## 与通用模型的三个硬差异（先对这三条）

1. **指令落点是 SOUL.md，不是 description + instructions 两段**。`--purpose` 只放一句目录摘要（core 首个正文行），不加「完整规则见工作区 AGENTS.md」指针——Orca 的 `AGENTS.md` 由平台自动生成，不含角色规则；完整规则（core + 可选 `extended/<角色>.md` + 附加行 + 项目锚点 + 平台段 + 来源行）写进 `SOUL.md`。**SOUL 是唯一真源**。
2. **项目归属靠命名 + `--worktree`，不靠 section / squad**。Orca 没有 team 对象：同一项目 = 同一 `<项目>` 后缀 + 同一项目工作树；`--worktree` 建时定、事后不可改。
3. **bot 与 chat 都不可删除、只增**。没有「用完删角色 / 删会话」的流程；数量靠命名、`--worktree` 绑定和拆套控制。

## 落点与命名

- 角色指令 = `~/.orca/bots/<dir>/SOUL.md`；先 `orca bot list`，若输出不含目录，列 `~/.orca/bots/` 并对 SOUL 首行确认，仍不确定问用户，不猜目录名。
- 工作区的 `AGENTS.md` 由 Orca 自动生成，不含角色规则：不往里写角色规则，也不在 `purpose` 里指向它。
- `name`：项目套 `<角色> · <项目>`；总管 / 助理 / BotBuilder 用裸名。字符集与长度限制未核对。
- `purpose`：core 首个正文行，一句；完整规则在 SOUL，不重复。

## 绑定清单口径

| 层 | Orca 落点 |
| --- | --- |
| 身份 | `name`、`purpose`；`title` / `initialMessage` / `avatar` 未核对；`section` 不适用（分组用 `--worktree` 表达，平台是否有同名字段未核对） |
| 指令 | `SOUL.md`（唯一真源）；`purpose` 只是一句目录摘要 |
| 智力 | `orca bot set`（模型 / effort）；`backupModels` / `account` 未核对 |
| 边界 / 能力包 / 记忆 / 触发 / 协作 / 交付 | 有对应字段就填，没有写「不适用＋原因」，不硬套；记忆是 bot 级，所以项目套不跨项目复用 |

## 建与改

- 建项目套：`orca bot create --offer --name '<角色> · <项目>' --purpose '<一句>' --worktree <该项目工作树>`；用户（owner）点卡片后才创建——本技能只出参数，不代点。
- `--worktree`（项目工作树）是 Orca 唯一的分组手段，建时定、事后不可改；建错只能新建一套。总管 / 助理 / BotBuilder 是否也带 `--worktree` 未核对，按用户现有拓扑办。
- 改 SOUL 即生效（下次会话加载）；改前把原文备份到系统临时目录（`role-<name>-<时间戳>.md`），回复里给路径。
- 模型与 effort 用 `orca bot set`，不写进 SOUL；参数名以 `orca bot set --help` 为准（未核对）。

## 无 team 对象：组队靠命名 + 项目锚点

- 组队 = 同一 `<项目>` 后缀 + 同一 `--worktree`；不要找 section / squad / team 命令，不存在。
- 项目套里三份角色（Leader / DevOps / QA）的 SOUL 都必带同一段「项目锚点」：仓库路径、分支 / 项目工作树、门禁命令、验收人（实名），以及一句「一套角色只接一个项目，第二个项目另建一套」。
- 不只 Leader 写：任何一份缺锚点，它就会把项目 A 的事带进项目 B；三份都写才叫隔离。

## 团队表达（不交 manifest）

- Orca 没有 team 对象：不交 team manifest；交付用一套角色清单（三份 `name` + 项目锚点 + item/chat 链路）代替。
- `SKILL.md` 的 manifest 字段（captain / 成员 id / DAG）不适用，不要硬套。

## 生命周期：只增不删

- bot 与 chat 都不可删除、只增；没有软删除 / 归档动作可依赖（是否有隐藏命令未核对）。BotBuilder 在 Orca 不执行删除，只出新建 / 换届建议。
- 数量控制：命名（`<角色> · <项目>`）、`--worktree` 绑定、拆套；不设计「用完删角色 / 删 chat」的流程。
- 换届（覆写 `../flow.md` §6 第 1 步的「改名必须做」，仅 Orca）：旧身不能删。先核两件事——`orca bot set --help` 是否给改名参数、`orca bot create --help` 或文档是否写重名策略；查不到就问用户，不拿最小创建试（bot 不可删）。
- 项目套退休名保留项目后缀（如 `Leader · <项目> · 待下线`；具体格式未核对），不能只写 `<Role> · 待下线`，否则多项目撞名。
  - 能改名：按 `../flow.md` §6 改名腾位后建新身。
  - 不能改名且重名被拒：换届不可执行，报缺口停，不建新身、不假设同名并存。
  - 不能改名但允重名：建新身、旧身停派，交付里写明「旧身保留，路由按 `orca bot list` 的标识区分（未核对）」。

## 派活与回传

- 载体 = item：故事单就是 handoff body，不另建文件。
- 派活：`orca orchestration send --to bot:<角色> --chat new --item <n> --type handoff`；后续消息用 `--chat <id>`。派活内容一次给全（拥有 / 禁改 / 计划 / 预算 / 只读清单 / 完成定义 / 验收人实名）。
- 故事单第一行写项目名与需求工作树绝对路径；同一 chat 不接第二个需求。
- 叫停：向当前 handoff 回「停手」。
- 回传：走当前 chat 的最终消息，不调 `orca bot reply`；交付块六字段与结论三态照角色原文。
- worker 只当超长任务切片，不承载角色职责、不接 item 派活。

## item 映射

下表按用户现有 Orca 观察；状态全量 / 合法值未核对（见文末）。

| 状态 | 谁置 | 何时 | 对账口径 |
| --- | --- | --- | --- |
| Planned | Leader（总管建单后交给 Leader） | 需求评审通过、拆好子项，尚未派 DevOps | 标题 `<项目> · <需求>`；正文有验收判据与验收人 |
| In progress | 当前执行者（DevOps / QA） | 已派活、有 chat 在跑 | chat id 已回写 item；交付块未齐 |
| Waiting | 当前执行者 | 等外部事实（构建、第三方、其他角色回话） | 写清等谁、等什么、谁来唤醒 |
| Needs you | 任何角色 | 需用户拍板 / 授权 / 提供凭据 | 写全选项与推荐；停派，不再往下走 |
| Done | 验收人（QA / 派单接手人 / 用户本人） | 交付块六字段齐、验收 PASS、提交完成（push 按授权） | 置 Done；随后 `worktree rm`；chat 保留 |

- 状态只是对账口径，证据在交付块与该 chat 的最终消息；状态改了不等于交付成立。
- 验收结论只能由验收人出，执行者自跑门禁不算验收；Done 由验收人置，Leader 与实施者不代置。

## 工作树

- **项目工作树**：`orca bot create --worktree` 用的长期工作树，建时定、事后不可改；同一项目共用一棵。
- **需求工作树**：`orca worktree create` / `orca worktree rm`，一需求一个；接需求时先建（先于 item），Done 后删。
- `rm` 会为未推送提交兜底建 `detached-*` 分支；交付里列出这些分支，让用户决定清不清（清理命令未核对）。
- QA 的审查副本建在 `%TEMP%\qa_<项目>_<轮次>`，审完自删；QA 不改需求工作树。

## 平台段（每份 SOUL 必带，占位符替换后逐字保留）

```text
- 派活：orca orchestration send --to bot:<角色> --chat new --item <n> --type handoff；后续消息用 --chat <id>。
- 事项：orca item（开单 / 改状态；子命令以 orca item --help 为准）。
- 叫停：向当前 handoff 回「停手」。
- 回话：走当前 chat 的最终消息，不调 orca bot reply。
```

`<角色>` / `<n>` / `<id>` 为占位符，替换为实际值；其余逐字保留。

## 建角色分步

1. **查重**：`orca bot list`，按 name 与 `--worktree` 报同名 / 同项目 / 职责重叠；没有列出工具就写「无法查重」，不假装查过。
2. **备份**：只覆盖旧身时，读 `~/.orca/bots/<dir>/SOUL.md` 原文存系统临时目录，回复里给路径。
3. **定项目锚点**：仓库路径、分支 / 项目工作树、门禁命令、验收人。
4. **组内容**：`purpose` = core 首个正文行（一句）；SOUL = core + 可选 `extended/<角色>.md` + 附加行 + 项目锚点 + 平台段 + 来源行（来源行最后）。
5. **建**：`orca bot create --offer --name '<角色> · <项目>' --purpose '<一句>' --worktree <该项目工作树>`；用户点卡片后才创建。
6. **核对**：`orca bot list` 对目录；`orca bot set` 配模型与 effort（不写 SOUL）。
7. **接需求**：总管接单建 item（没有总管时 Leader 建），Leader / DevOps / QA 各开一个 chat，id 回写 item；同一 chat 只接一个需求。
8. **收口**：验收人置 Done → `worktree rm` → 交付块里记未推送的 `detached-*` 分支；chat 保留。

建序：默认集合先建 BotBuilder，其余由 BB 按本节出 offer；BB 能否调用 Orca 命令未核对，不能就由调用方出参数、用户点卡片。用户点名开发团队时只建 Leader / DevOps / QA，交付注明「未自举」。

## 体检

- 模板漂移：读 `<dir>/SOUL.md`，比来源行版本、首行标题、附加行与平台段、项目锚点四项；只报差异，不改指令、不重建。
- 会话体积：Orca 无对应能力（未核对）；没有就说明「本环境不支持体检」，不猜。

## 未核对

- `name` / `purpose` 的长度与字符集；重名是否被拒；`orca bot list` 是否返回目录名。
- 总管 / 助理 / BotBuilder 是否也绑 `--worktree`。
- `orca bot set` 是否支持改名、归档；模型 / effort 的参数名。
- `orca item` 的子命令全集与状态合法值；状态能否自定义；`orca bot list` 输出是否含目录名（不含时按「落点与命名」回退）。
- chat 不可删除是 UI 限制还是后端限制。
- `orca worktree rm` 的 `detached-*` 分支清理命令。
- worker 的「无 SOUL」边界与可用场景。
- 会话体积 / 上下文上限，以及是否有官方体检入口。
