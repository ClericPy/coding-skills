# CLI 工具类条目（install-toolchain）

> 何时读：本次选中第 6、7 步任一工具型条目时读对应小节；未选中不读。codegraph 先工具后 MCP；agent-browser 不写 MCP。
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

> `codegraph install` 会自动写各 agent 的 MCP 配置——属配置修改，按计划卡确认目标与回滚后再运行。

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
