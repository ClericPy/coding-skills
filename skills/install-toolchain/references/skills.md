# Skills 类条目（install-toolchain）

> 何时读：本次选中第 2、8、9、10 步任一 skill 条目时，按主文该步骤指针读对应小节；未选中不读。只装 / 更新技能，不写 MCP 配置。
## 第 2 步：Mattpocock Skills（skill）

**简介**：Matt Pocock（Total TypeScript 作者）自用的工程化 skills 集合，把「开工前反复盘问需求（grill-me）、TDD、Bug 诊断、架构重构、code review」等资深工程师习惯固化成可复用命令，主打 TypeScript / 全栈。仓库：<https://github.com/mattpocock/skills>。属于 skill，用 npx skills 安装并绑定 agent。

```bash
npx skills@latest add mattpocock/skills --skill grilling,grill-me,grill-with-docs,writing-for-agents,domain-modeling,codebase-design,diagnosing-bugs,research,tdd,resolving-merge-conflicts,pr,handoff,to-questionnaire,prototype,wizard,retro,teach,improve-codebase-architecture --agent <AGENTS> -g -y
```

> 只装上面点名的 18 个：其余子技能（`ask-matt`、`to-spec`、`to-tickets`、`triage`、`wayfinder`、`loop-me`、`implement`、`implement-spec`、`code-review`、`wait-what` 等）要么能力在本机不可用（依赖 `gh` CLI 与 `docs/agents/issue-tracker.md`），要么与本仓角色流程冲突，按用户决定不再安装。
> 注意：Claude Code 若已用 `claude plugins install mattpocock-skills` 装过，就不要再用 npx skills 装，避免重复。

---

## 第 8 步：ClericPy/coding-skills（skill）

**简介**：中文 Python 开发者 ClericPy 个人维护的一组编码 skills 集合，含 9 个技能：`aaaaa`（外部专家咨询编排，仅手动）、`ccccc`（规范化提交，点名唤醒）、`ppppp`（提示词调制）、`yyyyy`（变更验收，点名唤醒）、`code-review-expert`（代码审查，点名唤醒）、`change-linter`（L1–L4 分级后置校验，点名唤醒）、`role-factory`（建/改 Bot 角色与换届，可自动触发）、`uv-workspace-init`（初始化 CBSD 的 Python monorepo：纯 uv workspace 的 components / projects 骨架，可自动触发）、`install-toolchain`（本安装流程，仅手动）。属于 skill，用 npx skills 安装并绑定 agent。

> ⚠️ 两个坑：①`npx skills update` 是**更新**命令，只对已装过的技能生效，**不会首次安装**，没装过要先 `add`；②`update` 只认**技能名**，不认仓库 slug——写 `npx skills update ClericPy/coding-skills -g` 会输出 `No installed skills found matching:` 并**静默无操作**（实测退出码 0）。
> ③个别技能 update 可能报失败，重跑一次 `add` 幂等覆盖即可，不会产生重复。

```bash
# 首次安装（按第 0 步选的 agents 绑定）
npx skills add ClericPy/coding-skills --agent <AGENTS> -g -y

# 之后升级：按技能名单独升级（升级全部已安装见第 1 步，须我明确要求）
npx skills update ccccc change-linter -g -y
```

> 装完用 `npx skills list` 核对清单；技能用途与调用方式见仓库 README 的技能表。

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
