# DSH backend 改名 + 官方 Agent 预设 / Agent Team 落点

状态：已定稿（用户 2026-12-14 要求先落 Spec、再实测预设、再把过程沉淀为技能；按本文件施工）
日期：2026-12-14
档位：B 档（skill 文档 + 一次 profile 预设安装；不改代码）
基线：HEAD `5b58c82`，工作区干净，`uv run --no-project scripts/validate.py --strict` 0 error 0 warning

## 1 为什么

`skills/role-factory` 里三个 DSH 相关 backend 的名字都和官方当前命名撞车，且没有一个是本机正在跑的机制：

1. `references/backends/dsh.md` 只讲 legacy Bot（`list_bots` / `create_bot` / `~/.dsh/bot/state.json`），名字却叫「DSH」，读者会以为它覆盖整套平台。本机没有任何 Bot 工具，照它施工必然卡住。
2. `references/backends/dsh-agent-teams.md` 讲第三方插件 `dsh-agent-teams`（`agent_teams_create` / `executionPrompt`），与官方包 `@deepseek-ai/dsh-agent-team`（单数）只差一个 `s`；本机未装该插件，工具面也没有 `agent_teams_*`。
3. 本机实际机制是官方 Agent 预设（`@deepseek-ai/dsh-agent-preset`，模式选择器里的标准 / 聊天 / 创造 / PTC / minimal）+ Agent Team（`@deepseek-ai/dsh-agent-team`，根会话开关 + `team_task_*`），技能里没有对应 backend。

用户要求：先改名避免和官方混淆，再自己创建一次预设验证，最后把实测过程沉淀进技能，不靠推测写文档。

## 2 现状（REALITY）

阅读约定：`finding` = 本轮要改；`pass` = 已核实成立、本轮不动。

- REALITY: 文件名 finding `skills/role-factory/references/backends/dsh.md`（3,866 B，legacy Bot）、`dsh-agent-teams.md`（20,715 B，插件 captain + 成员），见 `ls`。
- REALITY: 路由 finding `skills/role-factory/SKILL.md:10`、`:99-101`、`references/flow.md:5`、`:103`、`:154-155`、`:179`、`TEST.md:12`、`:21`、`README.md:46` 全部沿用这三个名字。
- REALITY: 本机工具面 pass 当前会话无 `list_bots` / `create_bot` / `agent_teams_*`；有 `plugin_manager`、`subagent`、`subagent_fork`、`list_agents`、`send_message`、`wait_agent`。
- REALITY: 预设 roster pass 运行中 host 只有 5 个 `@deepseek-ai/dsh-agent-preset` 声明：`standard` / `chat` / `ptc` / `minimal` / `cordis`；`cordis` 即 UI 的「创造模式」（`client-ui-agent-preset` README:32、`:46`）。
- REALITY: 默认预设 pass profile 的 `cordis.patch.yml` 写 `default: standard`、`selectedDefault: standard`。
- REALITY: 团队开关 pass `dsh-agent-team` README:28、`:30`：根会话「模型与推理」菜单开 Team mode，新会话默认关；关闭只隐藏 `team_task_*`，不删任务。
- REALITY: 子预设能力 pass `dsh-subagent` README:74-76：in-process spawn 接受独立 `agentPreset`，fork 与外部 backend 拒绝；未选时子 agent 加入父会话当前预设 revision。
- REALITY: 委派行配置 pass `dsh-tool-subagent` README:52-54、`:69-71`：`agentPreset` 给该工具所有子 agent 一个默认预设，`allowedAgentPresets` 把可选 id 暴露为 `agent_preset` 参数；仅 in-process spawn 支持。
- REALITY: 无 openspec pass 仓根无 `openspec/`，按 `roles/DevOps.md`「Spec 落点」落 `notes/designs/`。
- REALITY: 端到端需新会话 pass 本会话已固定 `standard` 预设 revision，安装新预设不影响运行中的 Agent；子 agent 拿到角色灵魂需新会话验收（2026-12-14 已补验，见 §3.3 端到端段）。

## 3 应然

### 3.1 改名（三份 DSH backend 名字各说一件事）

| 现名 | 新名 | 覆盖范围 |
| --- | --- | --- |
| `dsh.md` | `dsh-bot.md` | legacy Bot 平台（`list_bots` / `create_bot` / `state.json` / Main / 换届 / 体检） |
| `dsh-agent-teams.md` | `dsh-agent-teams-plugin.md` | 第三方插件 `dsh-agent-teams`（captain + `executionPrompt` 成员），仅装了该插件时适用 |
| （无） | `dsh-presets.md` | 官方 Agent 预设 + Agent Team：`plugin_manager` 安装 `preset-<id>` 声明、`agent_preset` 委派、`team_task_*` 共享任务板 |

### 3.2 技能改动

1. 三份 backend 文件按上表改名 / 新增；`dsh.md` 与 `dsh-agent-teams.md` 用 `git mv` 保历史。
2. `SKILL.md`：backend 路由、description、细节索引三处同步；版本 `1.22.0` → `1.23.0`。
3. `references/flow.md`：backend 路由（§0）、建角色分步指针、§13 点单与 AgentTeams 例外、§14 项目内路由共 5 处同步。
4. `TEST.md`：第 8、17 条改新名；新增第 19 条「本机原生预设口径」。
5. `README.md`：技能表 role-factory 行的 backend 枚举改「DSH Bot / DSH 原生预设 / DSH AgentTeams 插件」。
6. `CHANGELOG.md` 置顶一条，记实测值。
7. `TEMPLATE-roles.md` 不动（角色原文未改，不重跑 `build_roles.py`）。

### 3.3 预设实验（已执行）

产物：实验 bundle 目录（当前 `@local/dsh-team-presets@0.1.2`，首装 0.1.0；profile 以 `link:` 依赖引用，源目录不可删）。

| 预设 id | 角色 | 工具面 | 委派 |
| --- | --- | --- | --- |
| `leader` | Leader core 全文进 persona | 示例插件子集 + fs 读写 | `subagent`：`agentPreset: devops`、`allowedAgentPresets: [devops, qa]` |
| `devops` | DevOps core 全文 | 示例插件子集 + fs 读写 | 无（子 agent 不再派活） |
| `qa` | QA core 全文 | 示例插件子集；`tool-fs` 关 `write` / `edit` / `applyPatch` | 无 |

「示例插件子集」指 `references/presets/dsh-team-presets.patch.yml`；未含 `tool-schedule` / `tool-workflow` / `tool-cordis` / `tool-document` / `tool-plugin-manager` / `subagent_fork`（`/goal`、`/plan` 在 Leader 预设内）。

实测（首装返回）：`application: applied`；`pnpm` 记录 `+ @local/dsh-team-presets 0.1.0 <- <bundle 目录>`；当前 0.1.2 重装 `application: applied`（见 CHANGELOG）。
实测（`cordis_inspect` Config，`@deepseek-ai/dsh-agent-preset`）：8 条声明，新增 `include:preset-leader` / `preset-devops` / `preset-qa`。
实测（`plugin_manager list_plugins`）：三行均 `enabled: true`、`fiberPhase: active`，无诊断。

第一次安装后用户在 UI 看到三张预设卡「加载失败」——声明行 active 不等于预设 mount 成功，此前把「行 active」当成了「可用」，这是本轮的方法错误。

第一次误判：我按「bundle 目录解析不到 `@deepseek-ai/dsh-agent-preset`」推定是 `skill-filesystem.customSkillDirs` 的 `!!js` 失败（本地 `node -e` 只能证明解析不到，不能证明 DSH 内该表达式会抛），删掉三处后重装——预设依旧失败，证明该推定不成立，不能写成根因。

实际诊断（用户从 UI 卡片贴回）：`devops` 卡报 `tool-fs-search (@deepseek-ai/dsh-tool-fs-search): invalid config: $.sampleOverCapGlobResults missing required value`。该键在包 README 里明确 required、无 fallback，我抄工具行时省了 `config`。已给三份预设的 `tool-fs-search` 补 `sampleOverCapGlobResults: false` 并重装；用户 2026-12-14 01:10 后确认三张卡正常。

端到端（用户 Leader 根会话，2026-12-14）：Leader 根会话的 `subagent` 工具暴露 `agent_preset`（枚举 `devops` / `qa`，默认 `devops`）；`subagent(name="devops-probe", agent_preset="devops", ...)` 调用成功，子 agent 原话自述「我是 DevOps 子 agent：只改 Leader 派单范围内仓库里的文件……不做评审或验收……绝不 push」。`qa` 预设与 Team mode 任务板尚未实测。

剩余未核对：`agent_preset: qa` 的只读工具面与 Team mode 任务板；其余已验（见上，§7 第 6 条）。

## 4 范围

做：§3.1、§3.2 的文本改动 + 预设实验；安装已执行（用户 2026-12-14「我们先自己创建一下预设试试」授权）。

不做：

- 不改六份角色 core、不重跑 `TEMPLATE-roles.md`、不动 `build_roles.py`。
- 不改预设实验里三个预设的正文（本次是机制验证；是否长期保留待用户决定）。
- 不把实验 bundle 目录纳入本仓库（它是 profile 级 bundle，不是技能文件）。
- 不改历史 CHANGELOG / 历史 `notes/designs/` 里的旧文件名（记录不追改）。
- 不 push（提交由用户指令单独执行）。

## 5 新 backend 正文要求（`dsh-presets.md`）

必须写清、且每条有来源或实测：

1. **适用 / 不适用**：本机是官方预设 + Team mode；不适用 legacy Bot 与 `dsh-agent-teams` 插件。
2. **与 Bot 的差别**：预设是会话模式，不是实体；没有 `name` / `title` / `section` / `initialMessage` / memory / routine；模型与 effort 在会话层选，不挂在预设上。
3. **机制事实**：声明格式（`id` / `name` / `description` / `order` / `plugins`，id 小写字母数字连字符）；预设 revision 对已启动会话固定；子 agent 继承父预设，或用 `agentPreset` / `allowedAgentPresets` 独立选；fork 不支持预设。
4. **角色落点**：Leader = 根会话预设；DevOps / QA = 子预设；总管职责由根会话代；助理 / BotBuilder 不适用。
5. **建 / 改 / 删流程**：workspace 写 `package.json` + `cordis.patch.yml`（`insert` 或按行 id 覆盖），`plugin_manager install_bundle`；源目录必须长期存在（`link:` 依赖）；`remove_bundle` 回滚；禁止手写 profile 的 `package.json` / `cordis.patch.yml`。
6. **委派与团队**：`agentPreset` 是默认灵魂、`allowedAgentPresets` 才会给模型 `agent_preset` 参数；Team mode 每根会话开关，成员仍是子 agent，任务板工具 `team_task_create` / `list` / `get` / `update`，同 checkout 无隔离。
7. **角色 → 工具面映射**：persona 放 core 全文；QA 用 `tool-fs` 的 `write: false` / `edit: false` / `applyPatch: false` 做工具级只读；Leader 的委派行给 allowlist。
8. **绑定清单三态**：`name` → 预设 id + 显示名；`title` → `config.name`；`section` → 不适用（roster 只有 order）；`instructions` → `plugins`（persona + 工具）；`initialMessage` → 不适用；模型 / effort → 会话层。
9. **未核对项**：persona 长度上限、`agent_preset` 实际工具参数、Team 任务工具在预设下的可见性。
10. **自检**：安装后 `plugin_manager list_plugins` 三行 active；新会话选预设；`subagent` 带 `agent_preset` 起子 agent；回读子 agent 的自我描述。

补：完整可粘贴示例落 `references/presets/dsh-team-presets.patch.yml`（三个预设全部插件行与实测装通版本一致，persona 为占位）。Agent 侧看不到预设 mount 健康——`pluginInventory/list` 是浏览器 Remote，没有模型工具入口；技能只把「声明行 + Config」当存在性证据，把「UI 卡片无诊断 + 新会话端到端」当生效证据。

## 6 输入 / 输出

- 输入：本 Spec；两份不改名的 backend 现文；`dsh-doc` 的 `compositions.md`、`plugin-development.md`；`dsh-agent-team` / `dsh-subagent` / `dsh-tool-subagent` / `dsh-skill-filesystem` README；本机 profile patch；实验安装返回。
- 输出：3 个 backend 文件（2 改 1 新增）+ `SKILL.md` + `flow.md` + `TEST.md` + `README.md` + `CHANGELOG.md` + 本 Spec 索引行。

## 7 判定

1. `Get-ChildItem skills/role-factory/references/backends` 含 `dsh-bot.md` / `dsh-presets.md` / `dsh-agent-teams-plugin.md`，不含 `dsh.md` / `dsh-agent-teams.md`。
2. 全仓 `grep -rn "backends/dsh\.md\|backends/dsh-agent-teams\.md"` = 0（历史 CHANGELOG 与历史 notes 不计，只查 `SKILL.md` / `flow.md` / `TEST.md` / `README.md` / 三份 backend）。
3. `SKILL.md` 三处与 `flow.md` 五处都指向新名；`dsh-presets` 可从路由与细节索引到达。
4. `validate.py --strict` = 0 error 0 warning；README 索引校验通过（references 存在性）。
5. `pytest tests -q` 与基线一致（70 passed / 3 skipped 或当前基线）。
6. 预设实测（用户执行或后续会话）：Agent presets 设置页三张卡无失败诊断（已通过）；新会话选 Leader → `subagent` 工具带 `agent_preset`（已通过，枚举 devops / qa、默认 devops）；起 devops 子 agent 能自述 DevOps 身份（已通过）；`agent_preset: qa` 起 QA 能跑只读审查（待验）；Team mode 下 `team_task_create` 可用（待验）。
7. `CHANGELOG.md` 有新条目，写清安装结果与未核对项。

## 8 失败模式与回滚

- **最坏**：名字换了但路由没换全 → 第 2 条 grep 直接抓；`validate.py` 的 references 存在性校验也会报。
- **第二坏**：把「官方预设」写成「legacy Bot 的替代」→ 角色落点、工具名、委派方式全错，按 §5 第 2、3、4 条逐条核来源。
- **第三坏**：profile 里的预设坏了 → `plugin_manager remove_bundle` 目标 `@local/dsh-team-presets`，源目录留作复盘；不影响仓库。
- **回滚**：仓库侧 `git checkout -- skills/role-factory README.md CHANGELOG.md`；实验侧 `remove_bundle`。

## 9 六问

1. 真需要吗：是。三份 DSH backend 里两份名字撞官方、一份缺失，照现文施工会卡在不存在工具上。
2. 边界：只改 backend 文档、路由与索引；不动角色正文、不动生成物、不动 profile 其他配置。
3. 能否更小：不能。只改名不补原生 backend，读者仍会照 legacy Bot 施工；只补 backend 不改名，三份文件继续互相混。
4. 失败会怎样：路由断链（validate 抓）、读者按错 backend 施工（自检清单抓）、预设装坏（remove_bundle 回滚）。
5. 有无现成做法：官方文档 `compositions.md` / `plugin-development.md` + 本机安装实测；不新造机制。
6. 谁验收、用什么判：用户按 §7 第 6 条做新会话实测；仓库侧跑第 1–5 条。

## 10 待决

1. 三个预设是否长期保留在 profile（等新会话验收后再定；不验收就 `remove_bundle`）。
2. 预设正文是否改为引用项目裁剪后的角色文本（本次用 core 原文，未按项目裁剪）。
3. `dsh-presets.md` 是否要再拆「建预设」与「跑团队」两份（当前合一份，等实际操作后再看长度）。
