---
name: install-toolchain
description: "按清单批量安装 / 更新 AI 技能、MCP server 与 CLI 工具链：先问绑定哪些 agent，再逐项检查已装项、按类型安装并汇报结果。仅限用户手动调用（manual-only; invoke only when the user explicitly asks）"
disable-model-invocation: true
compatibility: "需要 npx（Node.js）与网络；部分条目需要包管理器、系统权限或 API key"
metadata:
  version: "1.7.0"
---

# 批量安装 AI 技能 / 插件（Skills + MCP）

> 用法：调用 `/install-toolchain` 后按下面步骤逐项执行。首次使用先按 README 安装本技能：`npx skills add ClericPy/coding-skills --skill install-toolchain -g -a <agent> -y`。
> 所有命令里出现的 `<AGENTS>` 都来自你第 0 步选出来的智能体列表，多 agent 时展开成多个 `--agent` 参数。
> **动手前先查一遍已装清单**（`npx skills list -g`、各 harness 的 `mcp list` / `--dump-config`、`<工具> --version`）：**已经装好且能用的条目直接跳过**，别重装、别覆盖我本地的配置。

## 分类总览（先分清类型，别装错地方）

| 条目                     | 类型         | 安装方式                        |
| ---------------------- | ---------- | --------------------------- |
| 更新 skills CLI          | 基础工具       | npx                         |
| Mattpocock Skills      | skill      | `npx skills add`（绑定 agent）  |
| repomix --mcp          | MCP server | npx 启动，写 MCP 配置             |
| chrome-devtools-mcp    | MCP server | npx 启动，写 MCP 配置             |
| anysearch              | HTTP MCP   | 写 MCP 配置（需 API key）         |
| codegraph              | 工具 + MCP   | 安装脚本 / npm 全局，`serve --mcp` |
| agent-browser          | CLI + skill | npm 全局 / brew / cargo + `npx skills add` |
| ClericPy/coding-skills | skill      | `npx skills add`（绑定 agent）  |
| skill-creator          | skill      | `npx skills add`（绑定 agent）  |
| find-skills            | skill      | `npx skills add`（绑定 agent）  |

> 规则：**skill 类一律用 `npx skills add` 安装并绑定 agent，不要写进 MCP 配置，也不要走包管理器**；只有上面标了 MCP 的条目才写 MCP 配置。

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

## 第 1 步：先更新 skills CLI 到最新

**简介**：`skills` 是统一的多智能体 skill 安装器（npx skills）。先自检版本、再全局更新一次已装的 skills，避免后面装到旧版。

```bash
npx -y skills@latest --version
npx skills update -g
```

---

## 第 2 步：Mattpocock Skills（skill）

**简介**：Matt Pocock（Total TypeScript 作者）自用的工程化 skills 集合，把「开工前反复盘问需求（grill-me）、TDD、Bug 诊断、架构重构、code review」等资深工程师习惯固化成可复用命令，主打 TypeScript / 全栈。仓库：<https://github.com/mattpocock/skills>。属于 skill，用 npx skills 安装并绑定 agent。

```bash
npx skills@latest add mattpocock/skills --skill grilling,grill-me,grill-with-docs,writing-for-agents,domain-modeling,codebase-design,diagnosing-bugs,research,tdd,resolving-merge-conflicts,pr,handoff,to-questionnaire,prototype,wizard,retro,teach,improve-codebase-architecture --agent <AGENTS> -g -y
```

> 只装上面点名的 18 个：其余子技能（`ask-matt`、`to-spec`、`to-tickets`、`triage`、`wayfinder`、`loop-me`、`implement`、`implement-spec`、`code-review`、`wait-what` 等）要么能力在本机不可用（依赖 `gh` CLI 与 `docs/agents/issue-tracker.md`），要么与本仓角色流程冲突，按用户决定不再安装。
> 注意：Claude Code 若已用 `claude plugins install mattpocock-skills` 装过，就不要再用 npx skills 装，避免重复。

---

## 第 3 步：Repomix（MCP server）

**简介**：把整个代码仓库打包成单个 XML 文件喂给 LLM 做分析；`--mcp` 让它以 MCP server 常驻运行，AI 可直接调用工具打包本地目录或远程 GitHub 仓库、并在打包结果里检索。仓库：<https://github.com/yamadashy/repomix>。这是 MCP 条目，启动方式如下。

**Windows / macOS / Linux 通用**（推荐 npx 免安装）：

```bash
npx -y repomix --mcp
```

跨平台安装方式（按需二选一）：

```bash
# npm 全局（跨平台）
npm install -g repomix

# macOS 额外可选 brew
brew install repomix
```

写进 MCP 配置（stdio）：

```json
{
  "mcpServers": {
    "repomix": { "command": "npx", "args": ["-y", "repomix", "--mcp"] }
  }
}
```

---

## 第 4 步：chrome-devtools-mcp（MCP server）

**简介**：Google 官方 MCP server（仓库 <https://github.com/ChromeDevTools/chrome-devtools-mcp>），让 AI 驱动真实 Chrome：点击/填表/键盘、DOM 检查、性能 trace、Lighthouse 审计。`--autoConnect` 表示自动连接**已经在运行的** Chrome（144+），复用我当前的登录态、Cookie 和已打开标签页（需先在 Chrome 打开 `chrome://inspect/#remote-debugging` 启用远程调试）。这是 MCP 条目。

**Windows / macOS / Linux 通用**（npx 即可，前置 Node.js LTS + Chrome 144+）：

```bash
npx -y chrome-devtools-mcp@latest --autoConnect
```

写进 MCP 配置：

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest", "--autoConnect"]
    }
  }
}
```

> ⚠️ **装好但默认不要启用。** 它的工具 schema 很占上下文（同类先例：agent-browser 的 29 个 schema 约 16k tokens/请求），本轮只把命令与配置**准备好**，不要写进当前生效的 MCP 配置：
> - **DSH**：给 entry 加 `disabled: true`（也接受 `!!js` 条件表达式），要用的那天再打开；
> - **没有「装了不启用」开关的 harness**：把配置片段写到备用位置（注释块或 `<name>.example.json`）并告诉我放在哪，不要写进生效配置、更不要顺手替我启用；
> - 真要启用时优先带 `--slim`（只暴露导航 / 脚本执行 / 截图 3 个工具），别一上来就全量。

---

## 第 5 步：AnySearch MCP（HTTP MCP，需要 API Key）

**简介**：面向 AI Agent 的实时联网搜索 MCP（Web / 金融 / 学术 / 安全 / 法律 / 代码等垂直域 + 网页正文提取）。无 key 也能匿名用、仅速率更低；有 key 走 `Authorization: Bearer`。控制台申请 key：<https://anysearch.com/console/api-keys>。这是 HTTP 远程 MCP，需要弹窗问 key。

**做法**：

1. **弹窗问我要 AnySearch API Key**（形如 `as_sk_...`）。
2. **优先写环境变量引用，不要一上来就写明文**。先在系统里把 key 导出成变量（Windows：`setx ANYSEARCH_TOKEN <key>` 后**新开终端**；macOS / Linux：写 shell profile），再按目标 agent 的语法引用它：
   - **Claude Code**：`.mcp.json` 里 `"Authorization": "Bearer ${ANYSEARCH_TOKEN}"`。支持 `${VAR}` 与 `${VAR:-默认值}`，在 `command` / `args` / `env` / `url` / `headers` 中都会展开；变量没导出又没写默认值时配置会直接解析失败，别把裸 `${VAR}` 留在配置里。
   - **Codex CLI**：`~/.codex/config.toml` 里 `bearer_token_env_var = "ANYSEARCH_TOKEN"`。Codex 没有 `${}` 占位符，靠这个键指定「token 存在哪个变量」；固定值的头走 `http_headers`，值取自环境变量的头走 `env_http_headers`。CLI 只提供 `codex mcp add <名字> --url <url> --bearer-token-env-var ANYSEARCH_TOKEN`，自定义头需手改 config.toml。
   - **OpenCode**：`opencode.json` 里 `"Authorization": "Bearer {env:ANYSEARCH_TOKEN}"`。用 `{env:VAR}` 占位符；注意字段是 `mcp` 段 + `"type": "remote"`，不是 `mcpServers`。
   - **DSH**：`~/.dsh/cordis.patch.yml` 里那行写成 ``Authorization: !!js "`Bearer ${process.env.ANYSEARCH_TOKEN}`"``。**外侧那对双引号必须保留**：`!!js` 只接受标量，值以反引号开头又不加引号时整个 patch 文件解析失败（报 `cannot resolve a node with !<tag:yaml.org,2002:js>`），重启后**这一层所有 MCP 行一起消失**，不是只坏一行；写成 `!!js Bearer ${process.env.ANYSEARCH_TOKEN}`（无引号无反引号）YAML 能过但不展开。
   - 不确定就按 agent 名去查它自己的 MCP 文档，别把一个 agent 的语法套到另一个上。

   DSH 上另有两个实测坑：①**先设变量、再重启 dsh**——`!!js` 在条目装载时求值，运行中热重载只会算出 `Bearer undefined`（anysearch 回 `invalid_api_key`），也别从已经开着的旧终端启动；②**别用 shell 里的 `echo %ANYSEARCH_TOKEN%` 验收**——名称含 `KEY` / `PASSWORD` / `SECRET` / `TOKEN` 的变量会被 DSH 从所有子进程（shell、stdio MCP、子任务）里擦掉，那里永远是空的，属正常现象。正确验收见第 5 条。要回滚就把那行换回 `Authorization: 'Bearer <token>'`。

   顺带一提：`X-Anysearch-Client: mcp/1.0.0` 是固定值、不是密钥，写死即可。

3. **目标 agent 不支持变量引用时退回明文**：有些 harness 的 HTTP MCP 只收静态 headers（不提供占位符展开），此时把真实 key 写进配置，并同时告诉我三件事——这份配置文件从此含密钥、不要提交到 git、权限收紧到本人可读；作用域能选 user 级就别选项目级。我若明确不接受明文，就别写 `Authorization` 头，走匿名模式（无 key 也能用，只是速率更低）。
4. 通用明文写法（仅在上一步回退时使用，`<ANYSEARCH_TOKEN>` 处填真实 key）：

```json
{
  "mcpServers": {
    "anysearch": {
      "type": "http",
      "url": "https://api.anysearch.com/mcp",
      "headers": {
        "Authorization": "Bearer <ANYSEARCH_TOKEN>",
        "X-Anysearch-Client": "mcp/1.0.0"
      }
    }
  }
}
```

Claude Code 等价命令行（想用变量引用就把 header 写成 `Authorization: Bearer ${ANYSEARCH_TOKEN}`，写入后按上面 Claude Code 的展开规则解析）：

```bash
claude mcp add --transport http anysearch https://api.anysearch.com/mcp --scope user --header "Authorization: Bearer <ANYSEARCH_TOKEN>" --header "X-Anysearch-Client: mcp/1.0.0"
```

5. **验证**：装完用 `claude mcp list` / `codex mcp list` / `opencode mcp list` 看 anysearch 是否连上；DSH 用 `dsh --profile web --dump-config`，输出里搜不到 `as_sk_` 才算没留明文（该 dump 不求值 `!!js`），再实际搜一次、能出结果才算通；patch 文件被改坏时用 `dsh --profile web --dump-default-config` 诊断（这个模式不解析用户层）。连不上先确认变量在当前进程里可见（改完环境变量要新开终端或重启 agent，DSH 必须重启），仍不行再退回明文。写出配置不等于装成功。

---

## 第 6 步：codegraph（工具 + MCP）

**简介**：本地优先的代码智能工具，Rust 内核 + Tree-sitter + SQLite 把代码库建成语义知识图谱，让 Claude Code / Cursor / Codex 等 agent「零扫描」理解代码，带文件监听自动增量同步。仓库：<https://github.com/colbymchenry/codegraph>。`serve --mcp` 是以 stdio MCP server 方式把图谱查询能力暴露给 agent。先装工具，再起 MCP。

**安装**：

```powershell
# Windows（PowerShell 脚本，优先）
irm https://raw.githubusercontent.com/colbymchenry/codegraph/main/install.ps1 | iex
```

```bash
# macOS / Linux（官方安装脚本，优先）
curl -fsSL https://raw.githubusercontent.com/colbymchenry/codegraph/main/install.sh | sh
```

```bash
# 跨平台备选（有 Node.js 时）
npm i -g @colbymchenry/codegraph
```

装完初始化 + 起 MCP：

```bash
codegraph install        # 自动往各 agent 写 MCP 配置（在项目里再 codegraph init 建图谱）
codegraph serve --mcp    # 以 stdio MCP server 运行
```

---

## 第 7 步：agent-browser（CLI + skill）

**简介**：Vercel Labs 出品的 AI 浏览器自动化 CLI（Rust 内核，token 高效），后台常驻 Node daemon 驱动 Chrome for Testing，提供 accessibility tree 快照、点击/填表/截图/网络拦截/cookie 管理。仓库：<https://github.com/vercel-labs/agent-browser>。装 CLI，再装配套 skill 教 agent 怎么用它；**不写 MCP 配置**（它自带 `agent-browser mcp` 子命令，本清单不启用）。

**安装 CLI**：

```bash
# 跨平台推荐（npm 全局）
npm install -g agent-browser
agent-browser install        # 首次运行：下载 Chrome for Testing
```

```bash
# macOS 额外可选
brew install agent-browser
```

```bash
# 或 Rust 源码安装
cargo install agent-browser
```

```bash
# Linux 额外系统依赖
agent-browser install --with-deps
```

**安装 skill**（薄发现层，只教 agent 认识 agent-browser 并转去 CLI 取运行时说明）：

```bash
npx skills add vercel-labs/agent-browser --agent <AGENTS> -g -y
```

> 详细用法由 CLI 自己提供：`agent-browser skills get core`（`--full` 带完整命令参考），另有 electron / slack / dogfood 等专项。

---

## 第 8 步：ClericPy/coding-skills（skill）

**简介**：中文 Python 开发者 ClericPy 个人维护的一组编码 skills 集合，含 7 个技能：`ccccc`（规范化提交，点名唤醒）、`ppppp`（提示词调制）、`yyyyy`（变更验收，点名唤醒）、`code-review-expert`（代码审查，点名唤醒）、`change-linter`（L1–L4 分级后置校验，点名唤醒）、`role-factory`（建/改 Bot 角色与换届，可自动触发）、`install-toolchain`（本安装流程，仅手动）。属于 skill，用 npx skills 安装并绑定 agent。

> ⚠️ 两个坑：①`npx skills update` 是**更新**命令，只对已装过的技能生效，**不会首次安装**，没装过要先 `add`；②`update` 只认**技能名**，不认仓库 slug——写 `npx skills update ClericPy/coding-skills -g` 会输出 `No installed skills found matching:` 并**静默无操作**（实测退出码 0）。
> ③个别技能 update 可能报失败，重跑一次 `add` 幂等覆盖即可，不会产生重复。

```bash
# 首次安装（按第 0 步选的 agents 绑定）
npx skills add ClericPy/coding-skills --agent <AGENTS> -g -y

# 之后升级：整表升级，或按技能名单独升级
npx skills update -g -y
npx skills update ccccc change-linter -g -y
```

> 装完用 `npx skills list` 核对清单；技能用途与调用方式见仓库 README 的技能表。

#### 本地同步（只有用户说「本地同步 / 同步技能」时才做）

1. **触发只认用户明说**，不自动同步；不把「装好了」当「同步完了」。
2. 先 `npx skills list -g` 记下已装条目与版本，作为改前状态。
3. 按渠道二选一（分不清就先跑 `git -C <仓库> status -sb` 与 `git log origin/<branch>..HEAD --oneline`）：
   - 已 push 到远端：`npx skills update <技能名> -g -y`（只认技能名，不认仓库 slug）。
   - 未 push：停手报「远端还没有这批改动，`npx skills` 拉不到」，给两条候选——先 push 再 update，或由用户明确授权后从本地仓安装；**未经授权不得手工复制文件到副本**。
4. 每条装完核对：`diff -r <仓库>/skills/<名> <已装副本>/<名>` 必须零差异（`__pycache__` 除外），并记 mtime；有差异就是没同步成功。
5. 只碰已装副本本身，不动仓库、不改角色指令；角色指令重建另走 role-factory。
6. 副本无需本地备份：仓库与远端即备份，出问题重装即可（`npx skills add/update`），不留 `.bak`。
7. `diff -r` 判等先看内容：原始差异非 0 时用 `diff -r --strip-trailing-cr` 复判，行尾差异与内容差异**分开报**，不得用行尾掩盖内容差异。
8. 仓库里**已删除**的技能，同步时一并删本地副本：`~/.agents/skills/<name>/` 与其它 harness 的 skills 目录（如 `~/.zcode/skills/<name>/`），并清掉 `npx skills` 台账里的对应条目；同步后做「台账 / 目录 / 仓库 skills 目录」三方对账，孤儿目录与孤儿条目都算未完成。
9. **全局 AGENTS.md 同理**（用户同时提到 AGENTS.md / 全局指令时才做）：真源是用户同步盘里的 `<同步盘>/claude/AGENTS.md`。本机挂载点**先探测形态再动手**，三种都见过：硬链接 `~/.agents/AGENTS.md`、`~/.pi/agent/AGENTS.md`（`fsutil hardlink list <路径>` 列得到真源即硬链，`cp` 覆盖写同一 inode）；软链 `~/.dsh/AGENTS.md`、`~/.zcode/AGENTS.md`（`readlink` 指向真源，同样改真源即生效）；不存在则新建。不写死一种——形态取决于当初谁建过、用什么工具保存过。仓库 `TEMPLATE-AGENTS.md` 是模板，不是真源，不拿它覆盖同步盘那份。写法：`cp <同步盘>/claude/AGENTS.md ~/.pi/agent/AGENTS.md`——`cp` 覆盖写同一 inode，链接不断；编辑器「整文件替换式保存」会断链成两份独立文件，发现 link count 变成 1 或 `fsutil hardlink list <已装路径>` 列不到真源时，**先按第 11 条比对，内容不同先报不重建**；确认副本与真源内容一致后再删除副本、`mklink /H` 重建。文档里一律用 `<同步盘>` 占位，不写用户绝对路径。
10. 同步后校验：`(Get-Content <文件> -Raw -Encoding UTF8).Length` 与真源字节数一致，且全文逐字相同（windows 下写 CRLF 会导致内容看似相同实则不同）；只报「装好了」不算完成。
11. **两侧内容不一致时不自动覆盖任何一方**（断链后副本与真源分叉，或 `<同步盘>/claude/AGENTS.md` 与仓库 `TEMPLATE-AGENTS.md` 不同）：先按第 7 条归一化行尾再比，报差异规模——行数、字节数、`diff` 摘要（最多 10 行）——交用户选方向。方向写死：真源是同步盘那份，只允许 同步盘 → `~/.pi/agent/AGENTS.md` / `~/.agents/AGENTS.md`；仓库 `TEMPLATE-AGENTS.md` 只是给工具链使用者的模板，**不得反向覆盖同步盘**。

技能版本只是三件事之一；全局 AGENTS 指令同步见上面第 9–11 条（真源在同步盘，不在仓库）；角色指令重建见 role-factory 的 flow.md §15。

---

## 第 9 步：skill-creator（skill）

**简介**：Anthropic 官方 skills 仓库（<https://github.com/anthropics/skills>）里的 `skill-creator`，引导你走完「明确意图 → 写草稿 → 建测试 → 并行评测 → 按反馈迭代」的完整 skill 开发生命周期，用来创建和改进新 skill。属于 skill，用 npx skills 安装并绑定 agent。

```bash
npx skills add anthropics/skills --skill skill-creator --agent <AGENTS> -g -y
```

---

## 第 10 步：find-skills（skill，生态发现层）

**简介**：Agent Skills 生态的**发现层**，Vercel Labs 官方出品——仓库就是 CLI 本体的 <https://github.com/vercel-labs/skills>，技能放在 `skills/find-skills/`。装上后你平时问「有没有能做 X 的技能」，agent 才会自己去 skills.sh 榜单与 `npx skills find` 找候选、按安装量 / 来源 / star 三道门槛筛一遍、列清单给你确认；前面各步装的都是某个具体东西，只有这条让 agent 会「自己找」。**仓库别写错**：它不在 `vercel-labs/agent-skills`（实测那个仓库的 9 个技能全是 React / Next.js / Vercel / web 向，没有它）。属于 skill，用 npx skills 安装并绑定 agent。

```bash
npx skills add vercel-labs/skills --skill find-skills --agent <AGENTS> -g -y
```

> 该仓库目前只有这一个技能，`--skill find-skills` 可以省；保留它是为了这个仓库以后加别的技能时语义不变。
> ⚠️ 它 SKILL.md 里的两条写法**不要照抄**：①Step 6 给的是 `npx skills add <owner/repo@skill> -g -y`，`-y` 会跳过确认——照它的建议办事不等于可以不问，**装任何第三方技能前都要先把仓库、技能名、来源与安装量列给我确认，我说装才装**；②它示例里的 `vercel-labs/agent-skills@react-best-practices` 与实测技能名对不上（该仓库里这个技能叫 `vercel-react-best-practices`）。

---

## 执行要求

1. **第 0 步没确认 agent 列表之前，不要执行任何带 `--agent` 的命令。**
2. **类型别搞混**：标为 skill 的条目（Mattpocock、ClericPy/coding-skills、skill-creator、agent-browser、find-skills）一律 `npx skills add`，**不要**写成 MCP 配置或包管理器命令（agent-browser 另有 CLI，用 npm / brew / cargo 装，同样**不要**写 MCP 配置）；标为 MCP 的条目（repomix、chrome-devtools-mcp、anysearch、codegraph serve --mcp）才写 MCP 配置。
3. 需要 key 的只有第 5 步 anysearch：**停下来弹窗问我要 key**，拿到后**先按目标 agent 的语法写环境变量引用**，该 agent 不支持（HTTP MCP 只收静态 headers 时）才退回明文并告知我「配置文件已含密钥」；任何情况下都不要留着 `<ANYSEARCH_API_KEY>` 占位符就当完成。
4. 每个条目装完用一行输出告诉我结果（成功 / 失败 / 已存在），失败的把报错贴出来，不要静默跳过。
5. 命令以本技能给出的为准，不要自行换成别的工具或参数。
6. **先查再装**：每条动手前先确认是否已经装过（`npx skills list -g` / `npx skills list`、`claude mcp list`、`dsh --profile web --dump-config`、`<工具> --version`）；已装且能用的**直接跳过**，只在结果里标一句「已存在」，不要重装、不要覆盖我的本地配置。
7. **chrome-devtools-mcp 只装不启用**：命令与配置准备好即可，别写进生效配置、别替我启用（见第 4 步）。
