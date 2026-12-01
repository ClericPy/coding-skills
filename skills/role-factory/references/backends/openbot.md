# Openbot backend

主流程见 `../flow.md`；本文件写 Openbot 的实测工具、字段与限制。证据来自 Electron 主进程 bundle、`openbot.db` 表结构与两次超长探针；未确认项见文末。

## 工具映射

| 通用动作 | Openbot |
| --- | --- |
| 列出现有角色 | `list_agents` |
| 读单个角色 | `read_agent`：返回 id / name / title / description / provider / model / accountId / backupModels / usageLimitReturn / access / permissions / permissionLevels / computerUse / computerUseReady / notifications / browserProfile（含候选名）/ skills / routines / mcpServers；**不含** memory、频道成员、工作区指令、initialMessage |
| 建角色 | `create_agent`：必填 `name` / `description` / `initialMessage`；可选 `title` / `avatarSeed` / `avatarHue` / `provider` / `model` / `reasoningEffort`；返回带 `id` 的完整记录 |
| 改身份 / 模型 / 边界 | `update_profile`：可改 name / title / description / access / permissions / computerUse / notifications / backupModels 等 |
| 分组 | `create_section` → `assign_agent_section` |
| 删除 | `delete_agent`：owner 卡片审批；无 disable / archive |
| 模型 | `list_models` |
| 技能 | `list_local_skills` / `install_local_skill(skillId, revision, agentId)` / `revise_skill` / `set_skill_enabled` |
| MCP | `save_mcp_server`：全局注册表；stdio 与 http+headers；env 只能 Marketplace Apps |
| 浏览器 profile | `set_browser_profile`：shared / own / named |
| 记忆 | `remember`：只写本 agent；256 条；essential 预算 8192 字节 |
| 频道 | **不建**（建团队流程禁止）；仅用户点名时 `create_channel` / `channel_set_instructions`；`list_channels` 只用于查重 |
| 任务 / 消息 | `start_task` / `message_task` / `close_task` / `send_message` |
| 定时 | `create_routine`：hourly / daily / weekdays / weekly / monthly / interval / advanced / custom / once；最密 3 分钟 |
| Webhook | `create_webhook_routine`：`eventType` 自由字符串 + `filters`（JSON Pointer + value 全匹配） |
| 接力 / 等待 | `connect_routine_agents` / `await_event` |
| 交付 | `attach_files_to_response` / `organize_library` / `publish_site` / `html_render` / `capture_screen` / `recording_start` / `generate_image` / `generate_video` / `crm_*` |

## 载体与收口（落在工具上）

- 载体 = `start_task` 起的任务会话：brief 一次写全（拥有 / 禁改 / 计划 / 预算 / 只读清单 / 完成定义 / 验收人实名），交付时用 `attach_files_to_response` 附证据。
- 收口 = 该任务回传的 task report（结论 + 证据）或 `close_task`；只回一句「做完了」不算收口。
- 同一目标不并行两个 run：一个目标一个任务会话，后续增量用 `message_task`，不开第二个 `start_task`。

## 建角色分步

1. `create_agent(name, description, initialMessage, title?, avatarSeed?, avatarHue?, provider?, model?, reasoningEffort?)` → 记下返回的 `id`。
2. `update_profile(id, ...)` 补 `access` / `permissions` / `computerUse` / `notifications` / `backupModels`；只有用户能放宽 `access=full`、`computerUse=true`。
3. `create_section`（若不存在）→ `assign_agent_section(id, section)`。
4. `install_local_skill(skillId, revision, id)`；`set_skill_enabled` 是 per-agent。
5. `save_mcp_server` 写全局注册表；per-agent 启用由用户在 Marketplace 勾选，Bot 侧不能 per-agent 禁用。
6. `create_routine` / `create_webhook_routine` / `connect_routine_agents`。**不建频道**（见下节）；建团队分步里没有 `create_channel` 这一步。
7. 记忆：`remember` 只写自己；无跨 agent 读写，也没有导入 / 导出。

## 建团队：不建频道

- 建团队流程里**不建频道**：`create_channel` / `channel_set_instructions` 不是建角色的一步，任何「顺手建个群好派活」都是错的。
- 仅用户点名「要一个群 / 频道」时才建，且建前说明「频道的所有成员都会各读一遍，成本翻倍」并等用户确认。
- 理由：频道 instructions 每个成员各读一遍，一次发送全员各烧一份 token；任务、交付块、验收结论一律不发频道，流转只走 用户 ↔ 总管 ↔ 单个角色。
- 历史教训：2026-11-27 团队首次组建时按旧版分步默认建了频道，属错误操作。
- 锁定归组用 `assign_agent_section`：**建了分组才 assign 进去**，不拿频道当分组。

## 备份

- `read_agent` 取 name / title / description / model / access / permissions / computerUse / notifications / browserProfile / skills / routines / mcpServers；`initialMessage` 不回读。
- description 原文另读 DB `projection_agents.agent_json`；长指令读工作区 `AGENTS.md`；技能 `list_local_skills`；Routine `list_routines`；频道 `list_channels`。
- `read_agent` 不含 memory / 频道成员；记忆只能本 agent 读写，不能跨 agent 备份。要保留就由旧身写进交接摘要，新身 `remember` 重建。

## 关键限制

- `name`：1–80 字符，字符集不限（中文、`-`、`@`、`.`、`·`、空格均可）；带 `·` 与空格的 name 实测可用（现网 `QA · coding-skills` 回读正常）；**后端不查重**，`QA` / `qa` 可并存；改名立即释放旧名，id 稳定；提及 / 路由按 id，name / title 是显示。
- `title`：≤120 字符；`description`：≤2000 字符（JS UTF-16 码元），超限报错不截断，Markdown 换行保留；`initialMessage` 必填。
- `access`：workspace / full；权限档 workspace / ask / full；只有用户能放宽；新 agent 继承创建者的 access 与 computerUse 上限。
- 技能：本机共享技能库，按 `skillId` + `revision` 固定；`revise_skill` 发新 revision，已装副本不自动升级；安装落 `<workspace>/.agents/skills` 与 `.claude/skills`，拒绝覆盖被改过的文件。
- MCP：全局注册表，无 agent 列；`save_mcp_server` 支持 stdio / http+headers，env 只能 Marketplace Apps；无需重启，下一轮生效；Bot 侧不能 per-agent 禁用。
- 浏览器 profile：shared / own / named；换 profile 会关闭该 agent 已打开的 tab；每次变更 owner 审批。
- 记忆：只读写自己；`projection_agent_memories` 按 `agent_id`，无外键级联；256 条；essential 入 prompt 时按 8192 字节截断。
- 频道：`leadAgentId` 频道级；频道 instructions 每个成员都读；`isolated=true` 时频道记忆留在频道；`start_task` 是自有独立会话（独立 tab、无 Computer Use、共享工作区），结果以 task report 回本 chat；`message_task` 续、`close_task` 停并归档。
- Routine：定时最密 3 分钟；时区 IANA，缺省用消息发送者时区；webhook `eventType` 自由字符串 + filters JSON Pointer；签名密钥用户在 Routines 设置取，Bot 不接触。
- 删除：`delete_agent` 走 owner 卡片审批，删聊天与文件；UI 称连记忆 / Routine / 工作区一起删，DB 无级联，代码路径未确认；无 disable / archive。

## 体检

- 会话体积 / 新起一段：未核对 Openbot 是否有对应能力；没有就说明「本环境不支持体检」，不猜。
- 模板漂移：按 `../flow.md` §7 读 `read_agent.description` 与工作区 `AGENTS.md` 比四项；只报差异，不改指令、不重建。

## 等待与提醒

- **默认不开等待**：队友回话、代码检查结果这类「会自己回来」的事实，不开等待——`send_message` 的回复会作为新消息回来，派完活结束本轮即可。
- **只等平台自己看得到的外部事实**：长构建、稍后才有结果的外部动作（约 15 分钟以上、跨轮），用 `openbot.await_event({note})` 开一个等待，写明等什么，然后结束本轮；等待会显示在用户界面上。
- **唤醒来源只有两种**：你自己的某个 routine 下一次运行（可用 `routineId` 锁定单一 routine），或本地脚本发出带 `waitId` 的事件。**没有「队友回话」「提交完成」这类通道**，所以不要拿它等队友。
- **上限靠 routine**：等待本身没有超时；要「到期自检」就把周期写成 routine，否则它只会一直等下去。
- **查询与收口**：`openbot.list_waits()` 列自己的等待（给 `agentId` 可看别人的）；事件到了或不再需要时 `openbot.close_wait({waitId})`，不收口会一直挂在用户界面上。

## 未核对

- emoji 在 description 2000 上限内的计数方式（按 JS UTF-16 应为 2 码元，未单独实测）。
- `read_agent` 回读 description 是否截断。
- `QA` / `qa` 并存时 UI 是否拦截；@提及与路由用 name 还是 title（工具层用 id）。
- 改名撞名造成的 UI 歧义。
- agent 总数上限 `INPUT_LIMITS.agents`。
- 跨 agent 读记忆是否有 service 层拦截（工具层禁止）。
- `delete_agent` 是否真删除记忆 / Routine（DB 无外键级联）。
- 三档权限的继承关系（agent 档 vs 会话档）。
- `access=workspace` 是否限制 MCP / CLI / 网络。
- 同 agent 装两份同名技能的行为；禁用后技能文件是否仍下发。
- 浏览器 profile 与 Vault 凭据的绑定；named profile 能否删除。
- 频道 instructions 与 agent instructions 的优先级。
- `expectsReply` 超时 / 唤醒语义；task 硬超时。
- webhook routine 失败重试策略；`await_event` 超时。
- 交付各工具的配额 / 计费上限。
