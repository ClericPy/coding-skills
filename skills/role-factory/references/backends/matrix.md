# backend 能力矩阵（现有文档索引）

只汇总 [default](default.md)、[Openbot](openbot.md)、[DSH Bot / DS Bot](dsh-bot.md)、[DSH 原生预设](dsh-presets.md)、[DSH AgentTeams 插件](dsh-agent-teams-plugin.md)、[Multica](multica.md)、[Orca](orca.md) 七份 backend 文件已写明的能力、状态与未核对项；不是本轮新实测，不替代对应文件。工具名、字段、命令和红线以各自文件为准；标「未核对」的不得写成已验。本轮不联网、不新增平台适配。

## 选型（先现状，不按能力迁移）

- **推荐**：已有平台 / 团队沿用现状；用户指定平台读对应文件。平台未指定或需平台中立交付时用 default（generic），按调用方实际工具出参数，缺工具报缺口，不猜工具名。
- **备选**：用户已在某平台时只用该平台对应的专用文件；DSH Bot / DS Bot、DSH 原生预设、DSH AgentTeams 插件三者不混，AgentTeams / 原生预设的成员坍缩按对应文件。没有因下表功能多寡而迁移平台或重造团队的建议；不要用 default 冒充已有平台工具。

## 能力 / 状态 / 未核对

| Backend | 对象与指令载体 | 建 / 改 / 删与生命周期 | 分组、团队与派活 | 文档状态（原文件记录，非本轮实测） | 未核对入口 / 备注 |
| --- | --- | --- | --- | --- | --- |
| default（generic） | 调用方自己的角色；无固定对象名 | 无固定工具名；列 / 建 / 改 / 分组 / 技能 / MCP / 记忆 / 频道 / 定时 / 删除按调用方平台能力；缺工具报缺口 | 按调用方平台；不支持就写不适用，不假装有 | 无专用平台，未记录实测；通用缺口口径 | 平台字段限制逐次确认（见文件与 binding.md） |
| Openbot | Agent（id 稳定）；description + 工作区指令 / 数据库长指令等；initialMessage 建时必填、不回读 | `list_agents` / `read_agent` / `create_agent` / `update_profile`；`delete_agent` 走 owner 审批，无 disable / archive；技能、MCP、浏览器 profile、记忆、routine 见工具映射 | `create_section` / `assign_agent_section`；任务 `start_task` / `message_task` / `close_task`；建团队流程不建频道 | 文件记有工具 / 字段探测来源（Electron bundle、DB、两次探针）；未补现网逐项复测 | 文末「未核对」：回读截断、权限继承、并发重名 UI、删除级联、workspace 限制等；以 `openbot.md` 为准 |
| DSH Bot / DS Bot | Bot（`instructions`、`state.json`）；DS Bot 记忆走 `bot_recall` / `bot_remember` 等；会话体积在 sessions 路径 | `list_bots` / `create_bot` / `update_bot`；停用当前可用 `stop_bot`（Main）；删除与设 Main 只能用户 GUI，无 Bot 侧删除工具 | `update_bot.section`；DS Bot 可多组并发、每 Bot 工作目录、worktree（可选，不是默认） | DS Bot 并发 / 多组按 DS Bot 项目 README，当前 profile 未装、未实测；DSH 工具、状态路径与体检阈值见文件 | 以 `dsh-bot.md` 标注的 DS Bot 未实测部分和文件限制为准；不要声称群聊并行为已验 |
| DSH 原生预设 | 会话模式，非 Bot 实体；身份 id / config.name，指令 persona.prefix + 工具 / 技能 / 委派；无 title / section / initialMessage | `plugin_manager list_plugins` + `cordis_inspect` 查声明；写 bundle → `install_bundle`，改后 `remove_bundle` + 重装；`remove_bundle` 可移除；已启动会话固定 revision | 无分组工具，roster 看 order；子 agent 树 + 根会话 Team 开关，`team_task_*` 任务板；`agentPreset` 仅 in-process spawn，子 agent 默认不能再派活 | 2026-12-14 本机实测口径：0.1.0 安装 applied、三张卡无诊断、Leader→devops 端到端通过；qa / Team 未实测；0.1.2 仅核安装 applied 与三行 active，卡片 / 新命令未验收 | `dsh-presets.md`「未核对」：persona 上限、Team 工具叠加、remove 默认项回退、0.1.2 卡片 / `/compact` `/goal` `/plan` 等；不把 applied / active 当端到端 |
| DSH AgentTeams 插件 | captain + 成员（一个会话同时一个活动团队）；每个成员 `executionPrompt` 内联全文；无 description / title / section / initialMessage | `agent_teams_*` 建队 / 加成员 / 改 prompt / 任务 / 依赖 / 改派 / 归档团队按权限矩阵；captain 专属开单与归档；成员不能给成员开单 | 用团队自身而非 section / squad；captain 收总管职责与 Leader 派活面，默认成员 expert / devops / qa，助理仅用户点名；任务 DAG / 依赖 / 改派见文件 | 文件按插件权限矩阵与产物契约记录；未记独立实机验收日期，不据矩阵声称已验 | `dsh-agent-teams-plugin.md`「未核对」：成员名字符集上限、executionPrompt 长度、tool_policy 可选值取决于 owner、profile 外层挂载键 |
| Multica | Agent（裸名，squad 归属）；description 是 ≤255 目录字段，运行时不读；instructions 为全文载体 | `multica agent list` / `get` / `create` / `update`；`archive` / `restore` 无 delete；技能库默认不导入；总管为平台内置可写 instructions | squad 是分组 / 团队，`handoff-mode=leader`；派活靠评论 mention 或 assign，建单自带 assignee 不保证起 run；等待按平台事实 | 2026-11-29 单 runtime `Pi (ld)` 实测一轮；其它为平台文档 / 未实测口径；会话体积无接口 | `multica.md`「未核对」：description 超限、private 路由、归档恢复权限、多 squad 复用、自举 `agent create`、autopilot 等 |
| Orca | bot = 角色，SOUL.md 唯一真源；purpose 仅一句摘要；chat 隔离、item 对账；无 team 对象 | `orca bot create --offer` 用户点卡片，改 SOUL / 模型用命令；bot 与 chat 只增不删，无软删除；换届能否改名 / 重名按文件分支报缺口 | 项目以 `<角色> · <项目>` + 同一 `--worktree` + 三份 SOUL 项目锚点表达；派活 / 回传走 item + chat；不交 manifest | 记录来自用户实际运行 Orca 的六角色与命令；本机未安装（2026-12-12），平台事实未逐条复测 | `orca.md`「未核对」：name / purpose 字符集长度、重名与改名、bot set 归档、item 状态合法值、chat 删除边界、worktree detached 清理、会话体积 |
