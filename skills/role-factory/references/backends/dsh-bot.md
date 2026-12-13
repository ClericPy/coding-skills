# DSH Bot backend（legacy）

主流程见 `../flow.md`；本文件保留 DSH Bot 的工具名、路径与旧口径。只有用户明确要求或迁移旧 Bot 时才走这里；当前官方机制是 Agent 预设（`dsh-presets.md`），第三方团队插件见 `dsh-agent-teams-plugin.md`。

## 工具映射

| 通用动作 | DSH |
| --- | --- |
| 列出现有角色 | `list_bots` |
| 建角色 | `create_bot` |
| 改指令 | `update_bot`（`bot` + 新 `instructions`） |
| 分组 | `update_bot` 的 `section` |
| 删除角色 | 没有 Bot 侧工具；只能用户在 GUI 删 |
| 设 Main | `create_bot` 没有 `main` 参数；只能用户在 GUI 给 |
| 停止 | `stop_bot`（只有 Main 能用） |
| 记忆 | `recall` / `remember`，传 `scope=<Bot 名>` |

## 状态与路径

- 旧指令：`~/.dsh/bot/state.json` 的 `bots[].instructions`。
- 会话体积：`~/.dsh/sessions/<工作目录 slug>/session-<uuid>/session*.jsonl.zstd`。
- 没有这两处路径的 harness 直接跳过并说明「本环境不支持体检」——不猜、不自造指标。

## 换届

> Openbot 记忆不可跨 agent，换届靠旧身写摘要、新身 `remember` 重建；本节的 `MEMORY.md` 搬法只适用于 DSH。

1. 旧身改名腾名字，如 `总管 · 待下线`；名字全队唯一，撞名报 `Name 总管 is not available` 或 `A Bot named 总管 already exists`。改名必须做，挪分组不释放名字。
2. `create_bot` 建同指令新身，搬 `MEMORY.md` 与主题 md 进新身记忆目录。
3. 交接摘要由旧身写：在做的、最近刚做完的、待授权项、当前仓库 HEAD 与未推提交；不另写「精华条目」。
4. 用户在 GUI 把新身设为 Main（支持 `primary` / `replace`；两个 Main 并存的过渡期正常）→ 撤旧身 Main（只有用户能做）→ 用户单独发话后，由用户在 GUI 删旧身；Bot 侧没有删除工具。

## 体检

- **会话体积**：只读，不改、不解压、不删。不要试图数轮次：node 内置 `zstdDecompressSync` 只能解第一帧，读到的是会话头；体积够用。
- **阈值**：`≥2 MB` 建议重启，`2–4 MB` 首选 GUI「新起一段」（同 Bot、记忆不动、成本低），`≥4 MB` 或用户主观觉得卡才建议换届。锚点：干净会话 0.07–0.64 MB，1.1–2.4 MB 开始有感，6.36 MB / 400+ 轮明显卡。
- **模板漂移**：读 `state.json` 的 `bots[].instructions`，比来源行版本、首行标题、末尾附加行与来源行、项目裁剪值；只报差异，一致写「无漂移」；不改指令、不重建。
- **何时跑**：用户说「看谁卡了 / 谁的会话太大 / 该不该换届 / 谁有过期指令」或被总管点名时；不设定时巡检。

## Main 权限下能做 / 不能做

1. **改名**：`update_bot` 可改他人名字，旧身腾位不必等它动；改完告知双方。
2. **删旧身**：做不到——没有 Bot 侧删除工具；能做的是把旧身挪进「待下线」，并在交付里写「旧身等用户在 GUI 删」。
3. **别人的记忆**：`recall` / `remember` 传 `scope=<Bot 名>` 可读写；搬记忆可拷主题 md 进对方记忆目录（快），或逐条写入（可控，只搬一部分）。
4. **设 Main**：做不到；Main 身份只能用户在 GUI 给。Main Bot 不能删、不能设为私人；撤 Main 也要人做。

## 命名 legacy

- 旧名 `退休·总管`、`Name 总管` 等不符合新格式的，只在 DSH 迁移期临时保留（`总管` / `助理` / `BotBuilder` 是通用角色，本身合规）；
- 退休名统一按 `../flow.md` §0：`<Role> · 待下线`（section 取「待下线」）；DSH 迁移期已存在的 `退休·<Role>` 只作 legacy 保留、不再新起；新身按所在分组起名，避免新旧混用。

## 红线

- 总管与 BotBuilder 都必须保留 Main（总管要 `stop_bot`），不能只留一个。
- 新身不是 Main 时不能建/改角色；Main 身份只能用户在 GUI 给。
