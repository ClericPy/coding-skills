---
name: install-toolchain
description: "按清单批量安装 / 更新 AI 技能、MCP server 与 CLI 工具链：先问绑定哪些 agent，再逐项检查已装项、按类型安装并汇报结果。仅限用户手动调用（manual-only; invoke only when the user explicitly asks）"
disable-model-invocation: true
compatibility: "需要 npx（Node.js）与网络；部分条目需要包管理器、系统权限或 API key"
metadata:
  version: "1.8.1"
---

# 批量安装 AI 技能 / 插件（Skills + MCP）

> 用法：调用 `/install-toolchain` 后按下面步骤逐项执行。首次使用先按 README 安装本技能：`npx skills add ClericPy/coding-skills --skill install-toolchain -g -a <agent> -y`。
> 所有命令里出现的 `<AGENTS>` 都来自你第 0 步选出来的智能体列表，多 agent 时展开成多个 `--agent` 参数。
> **动手前先查已装清单**：见「执行要求」第 6 条；已装且能用直接跳过。

## 分类总览（先分清类型，别装错地方）

| 条目 | 类型 | 安装方式 | 步骤 | 操作入口（动手前读） |
| --- | --- | --- | --- | --- |
| 更新 skills CLI | 基础工具 | npx | 1 | 本文第 1 步 |
| Mattpocock Skills | skill | `npx skills add`（绑定 agent） | 2 | `references/skills.md`「第 2 步：Mattpocock Skills（skill）」 |
| repomix --mcp | MCP server | npx 启动，写 MCP 配置 | 3 | `references/mcp.md`「第 3 步：Repomix（MCP server）」 |
| chrome-devtools-mcp | MCP server | npx 启动，写 MCP 配置 | 4 | `references/mcp.md`「第 4 步：chrome-devtools-mcp（MCP server）」 |
| anysearch | HTTP MCP | 写 MCP 配置（需 API key） | 5 | `references/mcp.md`「第 5 步：AnySearch MCP（HTTP MCP，需要 API Key）」 |
| codegraph | 工具 + MCP | 安装脚本 / npm 全局，`serve --mcp` | 6 | `references/cli-tools.md`「第 6 步：codegraph（工具 + MCP）」 |
| agent-browser | CLI + skill | npm 全局 / brew / cargo + `npx skills add` | 7 | `references/cli-tools.md`「第 7 步：agent-browser（CLI + skill）」 |
| ClericPy/coding-skills | skill | `npx skills add`（绑定 agent） | 8 | `references/skills.md`「第 8 步：ClericPy/coding-skills（skill）」 |
| skill-creator | skill | `npx skills add`（绑定 agent） | 9 | `references/skills.md`「第 9 步：skill-creator（skill）」 |
| find-skills | skill | `npx skills add`（绑定 agent） | 10 | `references/skills.md`「第 10 步：find-skills（skill，生态发现层）」 |

> 规则：**skill 类一律用 `npx skills add` 安装并绑定 agent，不要写进 MCP 配置，也不要走包管理器**；只有上面标了 MCP 的条目才写 MCP 配置。
> 执行顺序仍按 `0 → 1 → 2 → … → 10`：第 0 步、安装前计划卡、第 1 步先做；第 2–10 步按步骤号只读对应入口的小节，动手前先看「按类型的安全边界」，未选中的类型不读、不整份通读 references。
> 本地同步是条件分支，不在默认安装顺序内；只有用户明说「本地同步 / 同步技能」时才看下方入口。

---

## 第 0 步：先问我要绑定哪些智能体（必须先做，弹窗/多选框）

在执行任何安装命令之前，**先用弹窗或多选框问我**要把 skills 绑定到哪些智能体：

- **默认勾选**：`claude-code`、`codex`、`opencode`（三个都预选中）。
- 再给一个**自定义输入框**，允许我手填其它智能体名。
- 如果我在自定义框里输入的内容**包含空格**（例如 `cursor opencode`），就按多个 agent 处理，按空格拆开。
- 把最终确认的 agent 列表记为 `AGENTS`（例如 `claude-code codex opencode`）。

> **DSH 不要往这个列表里填。** 它不是 `--agent` 的合法取值（实测 `-a dsh` 报 `Invalid agents: dsh`，CLI 的合法列表里也没有它）。DSH 固定读 `~/.agents/skills`（项目级读 `.agents/skills`），对应 CLI 的 `universal` 键：要让它用上，就写 `--agent universal`；或者装多个 agent 时实体本身就落在 `.agents/skills`、其余目录放链接，DSH 一样能读到。**别为了 DSH 猜一个 `dsh` 参数**。

**后续所有 `--agent` 命令都按这个列表展开**：只绑一个就写 `--agent opencode`；绑多个就**重复写多个 `--agent`**，例如：

```bash
npx skills add <仓库> --skill <名> --agent opencode --agent claude-code --agent codex -g -y
```

> 不要只绑第一个、不要漏绑、不要把空格串当成一个 agent 名。

---

## 安装前计划卡（安装 / 升级 / 写配置前）

先报计划、确认后再动手：来源（包名 / 仓库 / 官方地址）；版本（锁定，`@latest` 先解析实际版本）；安装目标（agent / 全局或项目 / 落点）；会写的配置（MCP / 插件 / 环境变量 / profile、key 或权限）；网络 / 登录态 / 数据外发（Cookie / 登录态 / 已开标签页是否复用、哪些内容发给谁）；回滚。安装与配置修改分开授权：同意安装 ≠ 同意写配置或启用，也 ≠ 同意全局升级。

---

## 第 1 步：skills CLI 与已装技能（三个动作分开，各自确认）

三个动作分开报计划、不默认执行：① 刷新 skills CLI：`npx -y skills@latest --version` 联网取最新，报来源与版本后确认；② 升级指定技能：先 `npx skills list -g`，报技能名 / 版本 / 范围 / 回滚，我点名才执行 `npx skills update <技能名> -g -y`；③ 升级全部已安装：报范围与回滚，我明确要求才执行 `npx skills update -g -y`。其它步骤不做全局 update。

---

## 按类型的安全边界（读 references 前先看）

- **skill 类**（`references/skills.md`）：一律 `npx skills add` 并绑定第 0 步确认的 agent，不写 MCP 配置。Mattpocock 只装点名的 18 个；find-skills 发现的第三方先列仓库 / 名称 / 来源 / 安装量，确认后才装（`-y` 不豁免）。
- **MCP 类**（`references/mcp.md`）：先过安装前计划卡。Repomix 按忽略配置排除密钥、`.env` 等敏感与大文件并报范围确认；chrome-devtools-mcp **只装不启用**，`--autoConnect` 复用登录态 / Cookie / 已开标签页，单独确认 Chrome / profile 与可见数据；AnySearch 弹窗问 key，优先环境变量引用，回退明文须告知「配置含密钥、不提交 git、权限收紧」，拒绝则匿名。
- **CLI 工具类**（`references/cli-tools.md`）：codegraph `install` 自动写配置须先按计划卡确认目标与回滚；agent-browser 只装 CLI + skill，不写 MCP。
- **本地同步**：只有用户明说才做，见下方条件分支。

---

## 本地同步（条件分支，不在默认安装顺序内）

只有用户明说「本地同步 / 同步技能」才读 `references/sync.md`，按其中第 1–11 条做。不自动同步；不把「装好了」当「同步完了」；未 push 就停手并报，未经授权不得手工复制；差异先报、不自动覆盖，全局 AGENTS 同步只在用户同时提及时做（真源在同步盘，模板不得反向覆盖）；角色指令重建另走 role-factory。

---

## 执行要求

1. **第 0 步没确认 agent 列表之前，不要执行任何带 `--agent` 的命令。**
2. **类型别搞混**：标为 skill 的条目（Mattpocock、ClericPy/coding-skills、skill-creator、agent-browser、find-skills）一律 `npx skills add`，**不要**写成 MCP 配置或包管理器命令（agent-browser 另有 CLI，用 npm / brew / cargo 装，同样**不要**写 MCP 配置）；标为 MCP 的条目（repomix、chrome-devtools-mcp、anysearch、codegraph serve --mcp）才写 MCP 配置。
3. 需要 key 的只有第 5 步 anysearch：**停下来弹窗问我要 key**，拿到后**先按目标 agent 的语法写环境变量引用**，该 agent 不支持（HTTP MCP 只收静态 headers 时）才退回明文并告知我「配置文件已含密钥」；任何情况下都不要留着 `<ANYSEARCH_API_KEY>` 占位符就当完成。
4. 每个条目装完用一行输出告诉我结果（成功 / 失败 / 已存在），失败的把报错贴出来，不要静默跳过。
5. 命令以本技能给出的为准，不要自行换成别的工具或参数。
6. **先查再装**：每条动手前先确认是否已经装过（`npx skills list -g` / `npx skills list`、`claude mcp list`、`dsh --profile web --dump-config`、`<工具> --version`）；已装且能用的**直接跳过**，只在结果里标一句「已存在」，不要重装、不要覆盖我的本地配置。
7. **chrome-devtools-mcp 只装不启用**：命令与配置准备好即可，别写进生效配置、别替我启用（见 `references/mcp.md`「第 4 步：chrome-devtools-mcp（MCP server）」）。
8. **安装与配置修改分开授权**：见「安装前计划卡」；同意安装 ≠ 同意写配置或启用。
