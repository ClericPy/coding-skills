# 角色绑定清单（role-factory）

角色 = 一段行为指令 + 一套可核对的环境。行为在 `roles/<Role>.md`；环境用本清单交付，缺项写「不适用＋原因」；平台字段名不同时写「本平台叫 X」，不硬套。

## 九层

| 层 | 字段 | 说明 |
| --- | --- | --- |
| 身份 | name / title / description / initialMessage / avatar / section | `name` 严格见 flow.md §0；`description` = core + 附加行；`initialMessage` 仅 backend 要求时填；长度限制看 backend |
| 指令 | instructions | `description` + 可选 `extended/<Role>.md` + 来源行（来源行最后）；长指令落点看 backend |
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
identity: name / title / description(core + 附加行, ≤2000) / initialMessage / avatar / section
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

## 前置条件契约

每个角色在清单里写死下面六项，缺一项就算没绑完：

1. **前置工具**：需要哪个浏览器 / computer use / MCP / CLI；缺了就报缺口，不绕路。
2. **前置凭据**：需要哪个 Vault 登录、API key 或浏览器 profile；没有就向用户要，不自造。
3. **前置分组**：属于哪个项目频道或侧栏分组；手艺不跨界用。
4. **模型与 effort**：建议值、理由、是否带自动回退。
5. **产物落点与自检**：产出放哪、用哪个脚本或命令验；脚本能判的不写进指令。
6. **降级口径**：前置不满足时是「报缺口停下」还是「降级继续」；必须写死，否则角色会自己发明流程。
