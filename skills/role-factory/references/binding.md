# 角色绑定清单（role-factory）

角色 = 一段行为指令 + 一套可核对的环境。行为在 `roles/<Role>.md`；环境用本清单交付，缺项写「不适用＋原因」；平台字段名不同时写「本平台叫 X」，不硬套。

## 九层

| 层 | 字段 | 说明 |
| --- | --- | --- |
| 身份 | name / title / description / initialMessage / avatar / section | `name` 严格见 flow.md §0；`description` = 摘要 + 指针 + 附加行（摘要取 core 首个正文行，指针指向工作区 `AGENTS.md`）；`initialMessage` 仅 backend 要求时填；长度限制看 backend |
| 指令 | instructions | `description` + 可选 `extended/<Role>.md` + 来源行（来源行最后）；长指令落点看 backend |
| — | 字段三态 | 每项按下方「字段完整性检查表」判必填 / 有条件 / 不填 |
| 智力 | provider / model / effort / backupModels / account | 取值、可设置时机、自动回退看 backend |
| 边界 | access / permission / computerUse / notifications | 取值、默认值、谁能放宽看 backend |
| 能力包 | skills(revision) / MCP / browser profile | 安装、开关、作用域看 backend |
| 记忆与数据 | memory / tables / vault / api keys | 上限、跨 agent 能力看 backend |
| 触发 | routine / webhook / await_event | 支持的类型与限制看 backend |
| 协作 | channel / lead / channel instructions / tasks / messages | 频道、任务、消息语义看 backend |
| 交付 | artifacts / tools / self-check | 可用工具与产物落点看 backend |

## 交付模板

每份角色交付附一块：

```text
角色：<Role>
identity: name / title / description(摘要 + 指针 + 附加行, ≤2000) / initialMessage / avatar / section
instructions: description + optional extended/<Role>.md + source -> AGENTS.md / CLAUDE.md / instructions
source: role-factory v<版本> · roles/<Role>.md
intelligence: provider / model / effort / backupModels / account
boundary: access / permission / computerUse / notifications
capability: skills(revision) / MCP / browser profile
memory: essential / searchable / tables / vault / API keys
triggers: routine / webhook / await_event
collaboration: channel / lead / channel instructions / tasks / messages
delivery: artifacts / tools / self-check
preconditions: tools / credentials / grouping / model-effort / degradation
```

- **允许 / 禁止** 直接用角色硬边界填，不另写一套。
- **不适用** 写原因；空白视为没交付。
- **平台字段** 的具体取值与工具名见 `backends/<backend>.md`；未核对项不猜。

## 字段完整性检查表（三态）

逐个字段判「必填 / 有条件 / 不填」；核对不上写「未核对＋卡在哪」，不写「看起来对」。

| 层 | 字段 | 三态 | 判据 |
| --- | --- | --- | --- |
| 身份 | name | 必填 | 通用角色裸名 `<Role>`（`QA`、`总管`）——「通用」不加后缀；项目副本加 `· <project>`（如 `QA · coding-skills`）；同角色多实例 `<Role> · <后缀> · <数字>`（如 `DevOps · OP · 2`，后缀取项目 / 组 / 工作树或职责名，数字从 1 起，首个实例 1）；旧身 `<Role> · 待下线`；不合规报错并给候选，不自动改名；Multica 例外裸名，`·` 可用性见 `backends/openbot.md` |
| 身份 | title | 必填 | 极短职责，≤6 汉字，不复述 `name` |
| 身份 | description | 必填 | 摘要 + 指针 + 附加行，≤2000；判据见 `flow.md` §0 |
| 身份 | initialMessage | 有条件 | backend 必填时才有（Openbot 必填）；不回读，建时确认非空 |
| 身份 | avatar | 不填 | 有 `avatarSeed` 亦可，不因头像阻塞交付 |
| 身份 | section | 必填 | 通用角色落「通用」；团队用 backend 的分组工具绑，项目副本落 `<project>`；退休身落「待下线」 |
| 指令 | instructions | 必填 | description + 可选 extended + 来源行（末行） |
| 智力 | provider / model | 必填 | 给建议值并说明理由 |
| 智力 | effort | 有条件 | backend 支持才填，建议值要写理由 |
| 智力 | backupModels / account | 有条件 | 需要回退才填；默认值写进清单 |
| 边界 | access / permissions | 必填 | 只有用户能放宽 |
| 边界 | computerUse / notifications | 必填 | 看角色是否需要 GUI / 通知 |
| 能力包 | skills / MCP / browser profile | 有条件 | 角色要用才装；作用域与 revision 看 backend |
| 记忆 | memory / tables / vault / api keys | 必填（口径） | 每条写口径；`read_agent` 不含就写「未核对」 |
| 触发 | routines | 不填 | 默认无；要定时 / webhook 才建 |
| 协作 | channel / lead | 有条件 | 建团队不建频道；不建就写「不适用＋原因」，流转走 用户 ↔ 总管 ↔ 单角色 |
| 交付 | artifacts / tools / self-check | 不填 | 写「不适用＋原因」，不硬凑 |

## 前置条件契约

每个角色在清单里写死下面六项，缺一项就算没绑完：

1. **前置工具**：需要哪个浏览器 / computer use / MCP / CLI；缺了就报缺口，不绕路。
2. **前置凭据**：需要哪个 Vault 登录、API key 或浏览器 profile；没有就向用户要，不自造。
3. **前置分组**：属于哪个项目频道或侧栏分组；手艺不跨界用。
4. **模型与 effort**：建议值、理由、是否带自动回退。
5. **产物落点与自检**：产出放哪、用哪个脚本或命令验；脚本能判的不写进指令。
6. **降级口径**：前置不满足时是「报缺口停下」还是「降级继续」；必须写死，否则角色会自己发明流程。
