# DSH 原生预设 backend（Agent Presets + Agent Team）

适用：DeepSeek Harness 当前官方机制——会话按「模式」选一个 Agent 预设（`standard` / `chat` / `ptc` / `minimal` / `cordis`，`cordis` 即 UI 的「创造模式」），根会话可开 Agent Team 拿共享任务板。

不适用：DSH Bot / DS Bot（`dsh-bot.md`，`list_bots` / `create_bot` / `~/.dsh/bot/state.json`）、第三方插件 `dsh-agent-teams`（`dsh-agent-teams-plugin.md`，`agent_teams_*`）。工具面对不上就是 backend 选错了，别降级硬凑。

## 工具映射

| 通用动作 | 本 backend |
| --- | --- |
| 列出现有角色 | `plugin_manager list_plugins`（找 `preset-<id>` 行，看 `fiberPhase`）；要读声明用 `cordis_inspect` 的 Config `listConfigs`（`name=@deepseek-ai/dsh-agent-preset`） |
| 建角色 | 写 bundle（`package.json` + `cordis.patch.yml`）→ `plugin_manager install_bundle`，`target` = bundle 目录绝对路径 |
| 改角色 | 改 bundle 的 `cordis.patch.yml` 后 `remove_bundle` + `install_bundle` 重装；需要覆盖官方声明时按行 id 整份重述 `config`（见「改与删」） |
| 分组 | 不适用；roster 只看 `order`，没有分组工具 |
| 删除角色 | `plugin_manager remove_bundle`（整包移除）；已启动会话保留其 revision |
| 设默认（新任务用哪个） | Agent presets 设置页的默认项；等价于 `agent-preset-registry` 的 `default` / `selectedDefault` |
| 团队任务板 | 根会话「模型与推理」菜单开 Team；工具 `team_task_create` / `team_task_list` / `team_task_get` / `team_task_update` |

## 与 DSH Bot / DS Bot 的差别（写指令前先认清）

| 维度 | DSH Bot / DS Bot | 原生预设 |
| --- | --- | --- |
| 实体 | 有 Bot 对象与 roster | 没有 Bot 对象；预设只是会话模式 |
| 身份字段 | `name` / `title` / `section` / `avatar` | 只有 `id`（小写字母、数字、连字符）、`config.name`、`config.description`、`order` |
| 指令载体 | `instructions` 字符串 | `plugins` 列表：`persona.prefix` + 工具 / 技能 / 委派 |
| 模型与 effort | 挂在 Bot 上 | 会话层选；子 agent 可用委派字段覆盖，预设本身不带模型 |
| 记忆 / 定时 / 频道 | 平台对象或工具 | 不适用；只有会话日志与 Team 任务板 |
| 团队 | 分组 + 派活工具 | 子 agent 树 + 每根会话的 Team 开关 |
| 生效范围 | 建/改即对之后的任务生效 | 已启动会话（含子 agent）固定其 revision；新会话才吃新定义 |

## 机制事实

### 预设声明

一个声明就是一个 Loader 行：`id: preset-<preset-id>`、`name: '@deepseek-ai/dsh-agent-preset'`，`config` 字段：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `id` | 是 | 预设身份，小写字母 / 数字 / 连字符；会话记录的是它 |
| `plugins` | 是 | 子插件列表（persona、工具、技能、compaction、委派…） |
| `name` | 否 | 显示名（模式选择器与设置页） |
| `description` | 否 | 显示说明；不参与运行时判断 |
| `order` | 否 | roster 位置 |

装载方式：`plugin_manager install_bundle` 装的 bundle 里用 `- insert:` 插入声明；覆盖官方声明就用行 id `preset-standard` 等整份重述 `config`。**不要手写 profile 的 `package.json` / `cordis.patch.yml`**——`install_bundle` 自己跑包管理与选择。

### 会话与 revision

- 新建会话时选预设；已启动会话切换要 `agentPresets.select`，能否在途切换取决于会话状态，不做假设。
- 预设定义「eagerly activated 一次，由选中它的 Agent 共享」；后续改定义只影响**之后创建**的 Agent，已启动的保持 revision。
- 子 agent 默认加入父会话当前预设 revision；显式选预设则挂当前可用 revision，即使 id 与父相同。

### 子预设与委派

`@deepseek-ai/dsh-tool-subagent` 的两个配置把角色带进子 agent：

| 字段 | 含义 |
| --- | --- |
| `agentPreset` | 该工具**所有**子 agent 的默认预设 id. 不填 = 继承父会话 |
| `allowedAgentPresets` | 非空 id 白名单，暴露成模型可传的 `agent_preset` 参数；与 `agentPreset` 同用时默认值必须在白名单里 |

约束：仅 in-process spawn 支持；`subagent_fork` 与 ACP / Codex / Claude Code 等外部 backend 拒绝 `agentPreset`，也拒绝 `agent_preset`。子 agent 用 `spawn` 时不继承父对话，派单要一次写全；要继承历史只能用 `fork`，但 fork 保不住独立预设。

### Agent Team

- 每个**根会话**单独开关（模型与推理菜单里的「智能体团队协作 / Use Agent Teams」）；新会话默认关。
- 开：根与所有后代拿到 `team_task_*` 与协作提示；成员仍是 `subagent` / `subagent_fork` 起的子 agent，没有第二套 roster。
- 关：只隐藏工具，任务保留；不是删除。任务与模式选择写在根会话日志里，需要持久化服务。
- 能力：任务认领 / 完成 / 释放 / 重开、依赖 DAG、根改派、写范围重叠告警；`maxTasks` 默认 256。
- 边界：同一进程一个 checkout，无 worktree / 文件锁 / 自动释放所有权；通知只达在线成员。

## 角色落点（开发三人组）

| 角色 | 落点 | 说明 |
| --- | --- | --- |
| 总管 | 不建预设 | 由用户与根会话代；升级、范围变更、需拍板由根会话做 |
| Leader | 根会话预设 `leader` | persona = Leader core 全文；工具面给读写 + `subagent` allowlist；是项目内唯一调度者 |
| DevOps | 子预设 `devops` | persona = DevOps core；`agentPreset: devops` 或 `agent_preset: devops`；唯一写入者 |
| QA | 子预设 `qa` | persona = QA core；`tool-fs` 关 `write` / `edit` / `applyPatch` 做工具级只读；可跑命令 |
| 助理 / BotBuilder | 不适用 | 编码任务不需要；本平台没有 Bot 对象，预设走 bundle 安装（需 Full access 或批准） |

模型与 effort：预设不带，根会话在模型菜单选；子 agent 由委派工具的 `modelSelection` 字段或 Host 设置给默认路由。评审类偏高 effort、执行类默认，按活裁。

模糊的「搭团队」请求在原生预设上只给 Leader / DevOps / QA，不建总管 / 助理 / BB。

团队交付不交 manifest：交 preset bundle + 九层绑定；manifest 的 captain / 成员表字段不适用。

### 会话模式，不是 bot 分身

- 一套 Leader / DevOps / QA 预设跨项目复用；预设是会话模式，没有项目分组、也没有「每个项目一份 bot 副本」这回事。
- 默认预设保持 `standard`；Leader 由新会话手选，不改 `default` / `selectedDefault`。
- 只有项目指令确有差异时才复制独立预设并换 id；否则同一套到处用。

### 用户提问与压缩

- 本套三预设中只有 Leader 根会话挂 `tool-ask-user`；DevOps / QA 子预设不挂。DSH 对 live child 调 `ask_user_question` 返 `DELEGATED_CALLER`，要求把未决决定写进最终结果。
- Leader 的 compaction group 含 `command-compact`（`/compact`）；子预设只自动压缩（`compaction-basic` + `tool-result-pruner`），不挂 human command。
- Leader 另有 `command-goal` + `tool-goal`（`/goal`）与 `planning` 组（`/plan`、`exit_plan_mode`）；DevOps / QA 子预设不挂，需要时由 Leader 下传计划。

## 建预设分步

1. **查重**：`plugin_manager list_plugins` 找 `preset-<id>`；别用官方已占的 id（`standard` / `chat` / `ptc` / `minimal` / `cordis`）。
2. **写 bundle**（放稳定目录：默认推荐 `~/.dsh/bundles/<bundle-name>/`，用户指定其它稳定路径时从用户；见「限制」）：

   ```text
   <bundle>/
   ├── package.json          { name, version, private, type: module, dsh.bundle.patch }
   └── cordis.patch.yml      - insert: [ { id: preset-<id>, name: '@deepseek-ai/dsh-agent-preset', config: … } ]
   ```

   `config.plugins` 至少给 `persona`（角色 core 全文进 `prefix`）与工具面；需要团队再给 `tool-subagent` 行。工具行可以从官方预设抄，**但必填的 `config` 要一起抄**——漏一个必填键，预设 mount 直接失败（见「限制」）：

   完整三预设示例（插件行与 2026-12-14 本机装通版本一致，`persona` 为占位）→ `references/presets/dsh-team-presets.patch.yml`。按它整份复制再替换 persona，不要只照字段表拼。

   ```yaml
   - id: tool-subagent
     name: '@deepseek-ai/dsh-tool-subagent'
     config:
       provider: spawn
       toolName: subagent
       agentPreset: devops
       allowedAgentPresets: [devops, qa]
   ```

3. **安装**：`plugin_manager install_bundle`，`target` = bundle 绝对路径。结果看 `application`（`applied` 只表示安装 / 激活完成，不等于预设 mount 成功）与 `warnings`；本地目录会被记成 `link:` 依赖。预设是否可用还要看 Agent presets 页卡片与新会话（见自检第 2 条）。
4. **验行**：`plugin_manager list_plugins` 应出现 `preset-<id>` 且 `fiberPhase: active`；`cordis_inspect` 的 Config 列表应多一条。**不算端到端**——子 agent 是否真带灵魂要新会话验。
5. **新会话验收**：选 `leader` → 工具面出现 `subagent` 且带 `agent_preset` 枚举 → `subagent(agent_preset="devops", prompt=…)` → 子 agent 自述 DevOps 身份与工具面 → `agent_preset="qa"` 验只读审查；同时确认命令菜单有 `/compact`、`/goal`、`/plan`（DevOps / QA 子预设不含这些 human command）。开 Team 再验 `team_task_create`。
6. **回滚**：`plugin_manager remove_bundle`，`target` = 包名。

## 改与删

- 改 persona / 工具 / 预设内插件配置：改 bundle 的 `cordis.patch.yml` → `remove_bundle` → `install_bundle`（同目录重装会被 `already-installed` 拒，with HMR 下必须走移除再装）；不要依赖设置页改配置（配置查看按 `dsh-client-ui-agent-preset` README 是只读，`dsh-web-app` README 另有说法，未核对）。这类改动同样只对新 Agent 生效。
- 删：`remove_bundle`。已启动的会话不受影响；预设从 roster 消失。默认项指向它时的回退行为未核对（见「未核对」），先改默认项或确认回退再删。

## 角色绑定清单（九层，按本平台填）

| 层 | 填法 |
| --- | --- |
| identity | 预设 `id` + `config.name`；`section` / `title` / `avatar` 不适用 |
| instructions | `persona.prefix` 放角色 core 全文；需要工作区规则再挂 `agent-instructions`；`description` 只写一句摘要 |
| intelligence | 模型、effort 在会话层；预设不填。子 agent 路由由委派工具字段或 Host 默认决定 |
| boundary | 角色硬边界留 persona 内；工具级约束（QA 只读）写在 `plugins` |
| capability | 工具面 = `plugins` 列表；技能用 `skill-filesystem` + `tool-skill` |
| memory | 不适用（没有 Bot 记忆；会话日志与 Team 任务板） |
| triggers | 不适用（没有 routine / schedule 对象） |
| collaboration | `subagent`（独立预设）+ Team mode（共享任务板） |
| delivery | 子 agent 完成通知带回最终答复；产物落工作区或系统临时目录 |

## 限制

- 预设是**会话模式**，不是可长期引用的实体；不要把 `name` / `title` / `section` 的旧契约硬套。
- 本地 bundle 以 `link:` 依赖装进 profile：**源目录删了预设就坏**。放稳定路径，默认推荐 `~/.dsh/bundles/<bundle-name>/`（用户指定其它稳定路径时从用户），不要用系统临时目录。
- **工具行的必填 `config` 不能省**：例 `tool-fs-search.sampleOverCapGlobResults` 无默认值（其 README 写 required），漏写后预设 mount 报 `invalid config: $.sampleOverCapGlobResults missing required value`；UI 卡片红，但 `list_plugins` 的声明行仍 `active`。抄 shipped 工具行时连 `config` 一起抄，装完逐张卡看诊断。
- 安装要 Full access 或逐次批准；安装会在 Host 进程执行插件代码。
- 工具级只读只限制 `write` / `edit` / `apply_patch`；shell 仍可写文件，`tool-bash` / `tool-pwsh` 要不要给按角色定。
- 子 agent 不能再派活是默认（委派深度 1）；别写「Leader 子 agent 再拆单」。
- 团队不提供工作区隔离、自动释放、跨进程协调。

## 未核对

- `persona.prefix` 的长度上限（本次 2–4 KB core 原文安装无报错；devops 端到端已验，leader / qa 未单独验）。
- Team mode 下任务工具与预设工具面的叠加细节。
- `remove_bundle` 后默认项指向该预设时的回退行为。
- profile 外链 bundle 里 `skill-filesystem.customSkillDirs` 的 `!!js` 能否用 `baseUrl` 解析到 `@deepseek-ai/dsh-agent-preset`（本地 Node 从 bundle 目录解析失败，但未在 DSH 内单独复现；本次预设未使用该项）。
- 0.1.2 补 `command-compact` / `command-goal` / `tool-goal` / `planning` 后的 Agent presets 卡片与新 Leader 会话 `/compact`、`/goal`、`/plan` 验收（0.1.0 的卡片与 `agent_preset` 已验；0.1.2 只核 install applied 与三行 active）。

## 自检

1. 三份 DSH backend 名字各管一件事：Bot / 原生预设 / AgentTeams 插件，路由不混。
2. `install_bundle` 返回 `application: applied`，`list_plugins` 出现 `preset-<id>` 且 active；再逐张卡看 Agent presets 页是否报错——声明行 active 也可能是红卡，安装日志与 active 都不算可用。
3. 端到端至少一条：新会话选预设 → 派子 agent → 子 agent 自述角色与工具面；没跑就写「未核对」，不写「已生效」。
4. 预设 id 不与官方五个冲突；`agentPreset` 在白名单内；子 agent 用 spawn。
5. 源目录是稳定路径（默认推荐 `~/.dsh/bundles/<bundle-name>/`，用户指定的路径从用户），交付里给出 `remove_bundle` 回滚命令。

**验证边界**：Agent 侧只能看到 Loader 声明行与 Config 条目；预设的 mount 健康在 `pluginInventory/list`（浏览器 Remote），没有模型工具入口。所以「已生效」必须由 UI 卡片无诊断 + 新会话端到端支撑，缺一项就写「未核对」。

**本机实测（2026-12-14）**：0.1.0 时三预设安装 `application: applied`、Agent presets 页三张卡无诊断；Leader 根会话的 `subagent` 暴露 `agent_preset`（枚举 `devops` / `qa`，默认 `devops`），`agent_preset: devops` 起子 agent 成功并自述 DevOps 身份；`qa` 与 Team 任务板未实测。0.1.2 补命令后只核了安装 applied 与三行 active；0.1.2 的卡片与 `/compact`、`/goal`、`/plan` 新会话验收未核对。
