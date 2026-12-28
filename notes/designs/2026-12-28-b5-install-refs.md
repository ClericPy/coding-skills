状态：已定稿（Leader 2026-12-28 评审通过；含 4 项决定与 B3 inventory 适配）

# B5：install-toolchain 按类别拆出 references（P2-7）

- 日期：2026-12-28（Asia/Shanghai）
- 档位：B 档（技能提示词与文档结构拆分；不改产品代码、脚本、安装器行为或权限语义）
- 基线：`master` @ `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`。草案评审时工作区含 B0 / B1 / B2 未提交改动；**实施时工作区已再叠加 B3（change-linter 1.3.0 / CRE 1.4.9 / validate 机械检查）与 B4（ppppp 1.0.3 / role-factory 1.28.3 等）**，B5 以前批全部改动为起点、不改不回退。B3 已把 `check_skill_inventory` 的 install 清单解析指向 `skills/install-toolchain/SKILL.md` 的 `## 第 8 步`；本批把第 8 步移到 `references/skills.md`，故对 `scripts/validate.py` 与该检查的测试做最小适配（单源改为 reference，见 §12）。
- 依据：交接文档 `C:\Users\lidon\Downloads\coding-skills-交接文档-20261227.md` §1 / §5.3；评估计划 `C:\Users\lidon\AppData\Local\Temp\skill-library-review-assessment-20261227.md` P2-7（部分采纳，后续拆）；用户已同意 P2-7 并按 B2 后的 install-toolchain 文案稳定再拆。
- 实施轮边界：Leader 接受 B3 当前工作区成果后启动 B5；只改当前工作区 B5 白名单，不 commit / push、不送 QA、不联网、不安装任何东西、不改全局配置 / 已装副本 / Vikunja、不新增依赖 / 平台。仓根无 `openspec/`，按仓库约定落 `notes/designs/`。
- Leader B5 评审决定（2026-12-28）：① 版本 `install-toolchain` 1.7.1 → **1.8.0**；② 主 `SKILL.md` 保留按类型安全门短摘要（约 1.1 KB），文案可精炼但不得删安全 / 确认约束；③ 命名用 `references/sync.md`；④ `CONTRIBUTING.md` 本轮不改（B3 已改内容保留）。其余按草案：第 2/8/9/10 步 → `references/skills.md`，第 3/4/5 步 → `references/mcp.md`，第 6/7 步 → `references/cli-tools.md`，本地同步 1–11 → `references/sync.md`；主文目标显著低于 24,000 bytes（草案样排约 8.4–9.0 KB / 78–90 行，实测记录、不强删安全内容）；4 个 refs 内容完整无损；不改安装命令 / 参数 / 警告 / 限制 / 数据边界 / three action / Chrome / anysearch / codegraph / agent-browser / skill-creator / find-skills 语义；不新增外部链接 / 依赖 / 平台 / 规则引用。

## 1. 为什么 / 应然

**为什么**：`skills/install-toolchain/SKILL.md` 是唯一一个把十条安装流程、密钥配置、MCP 配置、本地同步全部塞在主文件的安装技能。当前正文 23,980 bytes，距 `validate.py` 的 24,000-byte 参考阈值只剩 20 bytes；技能触发时整份主文件加载，长且密的正文难以单独审计，也使后续改任一安装条目的成本变高（B2 加计划卡时就已逼近阈值）。这是结构 / 可维护性问题，不是安装流程缺陷。

**应然**：主 `SKILL.md` 保留入口必须知道的内容——总流程（第 0 步、安装前计划卡、第 1 步、第 2–10 步的按顺序索引）、不可跳过的安全门与执行要求；每条安装项的操作细节（简介、命令、代码块、参数、警告、限制、回滚）按类型沉到 `references/`，在处理该条目之前才读对应小节。内容无损、命令与授权语义不变；主文件大幅低于 24,000 bytes，且引用全部能被现有自检辨认为真实文件。

## 2. 现状 REALITY（2026-12-28 实测）

- 工作区（草案时）：`git status --short` 显示 B0 / B1 / B2 的未提交改动（27 个已跟踪路径改动，另有多份未跟踪设计稿）。实施时 `git status --short` 已含 B0–B4 合计 44 条（36 已跟踪改动 + 8 未跟踪）；B5 只动本批白名单与 4 个新 refs，另对 `scripts/validate.py` / `tests/test_verify.py` 做 inventory 路径最小适配（见 §12）；前批文件哈希保持不变。
- `skills/install-toolchain/SKILL.md`：331 文件行，24,441 文件 bytes，正文（frontmatter 分隔符之后）324 行 / **23,980 UTF-8 bytes**，仅比 `BODY_MAX_BYTES = 24_000` 少 **20 bytes**；`metadata.version: "1.7.1"`、`disable-model-invocation: true`；LF、无 BOM、末尾有换行；SHA-256 `FD44BCFBBCF84BA374709B45F2BDA61D622FC90D2432CE8A296F4E5E0A84E837`；blob `fa665d578d531feaac2fd4e9f2170a759a4ebc75`。
- 当前 `skills/install-toolchain/` 内只有 `SKILL.md`（`git ls-files -- skills/install-toolchain` 也仅此一项）；没有 `references/`、没有 `scripts/`、没有 `TEST.md`。全仓现无任何指向 install-toolchain references 的链接。
- 内容体量分布（以原小节正文为锚点，去除节间空行与 `---` 分隔后的 canonical 文本）：保留主流程骨架（导语 + 分类总览 + 第 0 步 + 计划卡 + 第 1 步 + 执行要求）= 5,864 bytes / 57 行；拟下沉的 10 段（第 2–10 步与「本地同步」）= **18,036 bytes / 226 行**；原正文 23,980 bytes / 324 行，其余 80 bytes 是节间空白 / 分隔线。原文共 21 个代码围栏、12 个 URL、180 个行内代码片段（主要随小节移动）。
- 自检实现（`scripts/validate.py`，只读核对）：`BODY_MAX_LINES = 500`、`BODY_MAX_BYTES = 24_000` 只是参考值，超限在 `check_body` 报 warning，`--strict` 下 warning 也退出 1。正文口径函数 `body_byte_count` 只量 `SKILL.md` 自身（frontmatter 后），**references 不计入**。
- 引用实现：`POINTER_PATTERN` 只匹配 `SKILL.md` 里的反引号 `` `references/...` `` / `` `scripts/...` `` 与 Markdown 链接 `](references/...)`；`normalize_pointer` 会去掉 `#锚点` 与 `./` 前缀；`check_pointers` 逐目标检查 `(skill.path.parent / target).is_file()`，不存在即 ERROR；含 `<...>` 的模板占位符跳过。**它不检查 references 内部引用的目标，也不检查 SKILL.md 中某个小节标题是否真的存在**；指向不存在的小节、裸路径（无反引号 / 非链接）或 refs 内死链都不会被这条检查发现。
- 行尾 / payload 检查：`validate.py` 的 `check_line_endings` / `tracked_files` 只看 `git ls-files` 的跟踪文件；新增 references 在未跟踪（未 `git add`）时不会被它检查，默认 `git diff --check` 也不看未跟踪文件。故新文件的 LF / 无 BOM / 结尾换行必须另做原始字节核对。`check_skill_payload` 禁的是技能目录内可执行测试（`test_*.py` 等），人读 `.md` references 合法。`check_readme_index` 仍只按 `./skills/<name>/SKILL.md` 核对技能表，不因新增 references 改技能数或索引。
- 相关文档：`README.md` 的 `## 批量安装工具链（可选）` 概述该技能覆盖的条目、首装命令与调用方式；`CONTRIBUTING.md` 的 `## references/ 与 scripts/` 已规定「SKILL.md 留流程与契约、references 按需读取并写明何时读取」；`CONTRIBUTING.md` 无 install-toolchain 专属段，Leader 决定 4 本轮不改；`CHANGELOG.md` 的 `## 未发布` 在草案时顶部为 B0（00:34）/ B2 / B1，实施时已叠加 B3（20:20）/ B4（19:38），B5 在顶部再插新条目；`notes/designs/README.md` 实施时已含 B0–B4 行，B5 追加其后。B0 已把 `TEMPLATE-AGENTS.md` 改为自包含并移除了对 install-toolchain 的规则指针；install-toolchain 里对「全局 AGENTS.md」的提及仅是本地同步的操作对象（真源 / 模板），不是 AGENTS 规则引用，必须原样保留在 sync 参考文件中。
- 基线门禁（实施轮改动前实跑，Windows / PowerShell / uv 0.11.3）：`uv run --no-project scripts/validate.py --strict` → 8 个技能，0 error，0 warning，exit 0；`uv run --no-project tests/test_verify.py --force` → Ran **102** tests，OK（skipped=2，均为 CS_SLOW 慢测；环境跳过 0），exit 0（B3 后基线；草案时的旧数字 67 / skipped=3 已被 B3 取代）；`git diff --check` 无输出，exit 0。未跑 `CS_SLOW=1`、`tests/test_install.py` 或任何安装 / 联网命令。

## 3. 备选方案与推荐（含架构分析）

| 方案 | 做法 | 入口清晰度 / 按需加载 | 维护成本与代价 | 结论 |
| --- | --- | --- | --- | --- |
| **A（推荐）按类型拆 4 个 references** | `skills.md`（第 2、8、9、10 步）、`mcp.md`（第 3、4、5 步）、`cli-tools.md`（第 6、7 步）、`sync.md`（本地同步 1–11）；主 SKILL 留总流程、安全边界短摘要、分类与指针 | 主文仍可独立读懂先做什么、哪些门不能跳；按条目类型跳到一个文件的一个小节；未选条目不读 | 4 个新文件与主文索引需保持同步；主文安全摘要与 refs 有少量必要复述；主文索引列、标题搬运是一次性成本。后续加一条目：主表加一行 + 对应 ref 加一节，不复制命令 | **推荐**（最贴合条目类型，文件粒度适中） |
| B 按步骤 / 一条目一文件 | 第 2–10 步各一个 ref（可按流程组再拆） | 查找最直接（一步一文件），但 9 个小文件（第 9 步仅 467 bytes）入口碎 | 文件与链接数量最多，主文索引膨胀，类别审计仍需跨文件聚合；安装器分发文件数变多 | 不采用（过度碎片化） |
| C 只削文案 / 继续压单文件 | 留在 SKILL.md，在 23,980 bytes 内继续删改措辞或跨节合并 | 不解决主文整份加载与审计问题；当前只剩 20 bytes，后续改动没有余地；为省字节容易误删限定词 | 看似改动小，但反复逼近阈值；不满足 P2-7 的拆分目标 | 不采用（治标，且有安全文案损失风险） |
| D 按类型拆但另设 `browser-tools.md` | 把 chrome-devtools-mcp 与 agent-browser 按「浏览器工具」合在一处，共 5 个 refs | Chrome 的安装机制是 MCP 配置，agent-browser 是 CLI + skill 且不写 MCP；按实现载体拆散会破坏两条安装流程的完整性；`browser-tools.md` 若仅放 agent-browser 只有 1,190 bytes，文件开销不值 | 多一个文件、类目交叉，后续判断「某浏览器条目该放哪」不稳定 | 不采用；Chrome 留 mcp，agent-browser 留 cli-tools |

**推荐 A 的架构分析**：把技能拆成「主文：路由与门禁 / 叶子 references：条目执行细目」的星形结构——所有入口指针从主文发出，叶子不互相依赖（不新增 refs 间的交叉链接），命令只在所属小节保留一份。主文是不可省的控制面：执行顺序、先问 agent、计划卡、三个升级动作、按类型安全边界与执行要求；叶子是可独立审计的操作面。代价是主文索引与四个文件标题要随新条目同步、总文本量略增（标题、读取说明与安全摘要）；收益是主文整份加载从 24 KB 级降到约 9 KB 级、任一类的命令与风险可单独阅读。若一次执行涉及所有类别，加载的总量可能比旧单文件更大，所以本方案不以「总 token 必然下降」为验收口径。

**分类边界（实施时的唯一口径）**：

- `skills.md`：只装 / 更新技能、用 `npx skills add` 绑 agent 的条目——第 2、8、9、10 步。第 8 步后的「本地同步」是横切条件分支，不随本文件下发，归 `sync.md`。
- `mcp.md`：通过 MCP 配置接入的条目——第 3、4、5 步。chrome-devtools-mcp 虽与浏览器有关，但其操作核心是 MCP 命令 / 配置 / 默认不启用，留在 mcp。
- `cli-tools.md`：先装 CLI / 全局工具，再带配套 skill 或 MCP 的复合条目——第 6 步 codegraph（工具 + MCP）、第 7 步 agent-browser（CLI + skill，不写 MCP）。保持每条目命令、参数与其配套部分在同一文件中，不按安装机制二次拆分。
- `sync.md`：只在用户明说时触发的「本地同步」及全局 AGENTS / 角色指令边界；不是默认安装步骤。

## 4. R 判据与映射

| 判据 | 本方案如何满足 | 验证手段 |
| --- | --- | --- |
| **R1 分类拆分 + 主入口可读** | 按 §3 拆 4 个 refs；主文保留第 0 / 1 步、计划卡、执行要求与安全边界，原分类总览扩为「步骤 / 类型 / 入口」索引，第 2–10 步每步有且仅有一个明确指针；在第 0 / 1 步后写明「按步骤号推进、只读选中条目的小节；未选中不读」；本地同步有独立条件入口 | 逐行核对主文索引：第 2–10 步全部有指针、标题文本子串在对应 ref 真存在；**实测主文正文 8,396 bytes / 86 行**（总文件 94 行）；人工读路径演练：只装 Chrome 时仅需计划卡 → mcp.md「第 4 步」→ 执行要求 7 |
| **R2 内容无损** | 10 个被移动小节整节保留（文本、代码围栏、链接、警告、限定词不改写）；主文保留的导语 / 总览其余列 / 第 0 步 / 计划卡 / 第 1 步 / 执行要求原文保留；只允许增加索引、读取说明、安全摘要、指针与必要标题层级调整；逐项内容清单见 §6 | 实施前快照与 SHA-256；按文本锚点从快照 / 新 refs 取 canonical 小节并逐一比 SHA-256；代码围栏总数：refs 20 + 主文 1（原 21）；URL：12 个全在 refs；关键 token / 参数 / 警告清单（见 §6）；不把「grep 单个词在」当无损证明，哈希为准、清单为补 |
| **R3 引用能被现有 validate 识别且不误报** | 主文所有 ref 入口写成反引号 `` `references/文件名.md` ``（或等价 Markdown 链接）；不带占位符、不在路径后粘标点；四个目标为真实文件；不新增 refs 内跨文件链接；不改 scripts / validate 的门禁规则（仅 §12 的 inventory 读取路径按新位置单源适配） | `uv run --no-project scripts/validate.py --strict` → 8 技能、0 error、0 warning；另按 `POINTER_PATTERN` 归一化抽取主文目标集合 = `references/{skills,mcp,cli-tools,sync}.md` 且全部存在；逐条校验指针后面标注的小节标题确实存在（validate 不管这项） |
| **R4 主文预算与 refs 规模** | 主文目标正文 **≤ 12,000 bytes 且 ≤ 120 行**；四个 refs 每个 < 300 行（不触发 CONTRIBUTING 的单个 ref 目录约定）。**实测主文正文 8,396 bytes / 86 行；refs：`skills.md` 4,842 B/55 行、`mcp.md` 7,551 B/112 行、`cli-tools.md` 2,573 B/69 行、`sync.md` 3,904 B/20 行，合计 18,870 B / 256 行** | 读取 `body_byte_count` 同口径的 frontmatter 后字节数实测；`validate.py --strict` 无正文行数 / 字节 warning；逐 ref 计行；记录实测到 CHANGELOG / 交付块（不编造数值） |
| **R5 行为不变 + B0–B4 保留** | 不改任何命令、参数、授权语义、默认值、升级默认、检查顺序或安装 / 配置 / 同步行为；版本 1.7.1→1.8.0。B2 的第 1 步三动作、计划卡、Chrome 默认不启用、Repomix / codegraph / anysearch / agent-browser 确认门、8 个技能的清单全部随原文保留；不新增 `AGENTS §` / 规则引用，不改 `TEMPLATE-AGENTS.md` 或角色文件，不回退 B0–B4 | 以实施前快照 / 实施前 status 哈希清单为基准 compare：仅 B5 白名单文件哈希变化；refs 小节哈希与原文一致；对照脚本确认无命令或门禁语义变化；`grep` 新增内容无 `AGENTS §` / 规则引用；不跑安装命令 |
| **R6 版本与文档同步** | `install-toolchain` 版本 1.7.1→**1.8.0**（理由见 §6.5）；README 的「批量安装工具链」加主文 / 4 个 refs 的阅读指引；CHANGELOG 未发布顶部加 B5 条目（实测数字与实际验证）；新 Spec 落 notes/designs 并加索引行；CONTRIBUTING 无需改 | 读版本文本 / `metadata.version`；README 四个相对链接在实施后均存在；CHANGELOG 条目包含版本、拆分映射、主文字节实测、`validate --strict` / `test_verify --force` 结果；notes 索引链接文件存在；`git diff --name-only` 对照白名单 |
| **R7 门禁与回归证据** | 改动完后重跑本次涉及门禁；`test_verify` 仅把 4 个 inventory 用例的目标改到 `references/skills.md`（§12），其余 B3 检查 / 测试断言不动，保持全绿；新增文件补做未跟踪文件的原始字节检查 | 命令与期望见 §9；`validate --strict` 8/0/0；`test_verify --force` 保持 **Ran 102 tests，OK（skipped=2 慢测；环境跳过 0）**；`git diff --check` exit 0；新 refs 原始字节 UTF-8 无 BOM / 仅 LF / 末尾换行 / 无尾随空白；把输出、版本、环境、工作区状态写入交付块。未跑 / 失败 / 跳过的诚实列项（不联网跑慢测与 test_install） |
| **R8 回退与归属** | 只改 B5 白名单；实施前把待改文件与基线快照放系统临时目录并记录 hash；回退仅按快照恢复 B5 触及的文件，禁止 `git checkout --` / `git reset --hard`，以免卷走 B0–B4 与未提交基线 | 实施前快照存在并可读；失败或评审打回时按快照恢复白名单；恢复后核对 baseline hash 与 `git status`（B0–B4 改动仍在）；不删除未跟踪设计稿、不手工改已装副本 |

## 5. 逐文件计划：主 SKILL 与新分类入口

**唯一修改的主技能文件** `skills/install-toolchain/SKILL.md`（保留 frontmatter 其余字段；仅 `metadata.version` 改 `1.8.0`）：

1. 文件头 H1、三句用法 / 安装 / 已装清单提示保留；第 0 步的默认勾选、自定义输入、空格拆多 agent、AGENTS 记名、DSH 不得填 `dsh`（`universal` / `~/.agents/skills` 解释）、多 `--agent` 示例与警告全部保留。
2. `## 分类总览（先分清类型，别装错地方）`：保留所有条目、类型、安装方式与下方两条规则；新增 **步骤**列与 **操作入口（动手前读）**列，把 10 个条目连到步骤；第 1 行「更新 skills CLI」指向本文第 1 步；第 2–10 步的指针如下。表后加执行顺序说明：仍按 `0 → 1 → 2 → … → 10`，第 0 步 / 计划卡 / 第 1 步先行，第 2–10 步只读选中条目所属小节；动手前先读「按类型的安全边界」。分类表的指针列文字建议直接引用 ref 的小节标题（可在路径后去 Markdown 标记，不简写）。
3. `## 安装前计划卡（安装 / 升级 / 写配置前）`：整段原文保留（来源、版本、安装目标、会写配置、网络 / 登录态 / 数据外发、回滚；安装与配置修改分开授权，且不等于全局升级）。
4. `## 第 1 步：skills CLI 与已装技能（三个动作分开，各自确认）`：整段原文保留（刷新 CLI、按名升级、全部已安装三动作各自确认；不默认全局 update；`npx -y skills@latest --version`、`npx skills list -g`、`npx skills update <技能名> -g -y`、`npx skills update -g -y`）。
5. 新增 `## 按类型的安全边界（读 references 前先看）`：只作门禁短摘要、不复制命令。至少覆盖：skill 类用 `npx skills add` 绑第 0 步的 agent、不写 MCP；Mattpocock 只装点名 18 个；find-skills 发现第三方先列仓库 / 名称 / 来源 / 安装量确认；MCP 类先过计划卡、Repomix 排除敏感与大文件并报范围、chrome-devtools-mcp **只装不启用**且 `--autoConnect` 单独确认 Chrome / profile 与可见数据、anysearch 弹窗要 key 且优先环境变量引用、回退明文必须告知风险；codegraph `install` 自动写配置须先确认；agent-browser 只装 CLI + skill 不写 MCP；本地同步仅明说触发。只总结原文已有规则，不新增默认值 / 放宽任何条件。
6. 新增 `## 本地同步（条件分支，不在默认安装顺序内）`：写明仅用户明说「本地同步 / 同步技能」才读 `references/sync.md` 并按第 1–11 条做；不自动同步、不把「装好了」当「同步完了」、未 push 停手且未经授权不得手工复制、差异先报不自动覆盖、全局 AGENTS 同步只在用户同时提及时做（真源在同步盘，模板不得反向覆盖）、角色指令重建另走 role-factory。指向 ref 的指针使用 validate 可识别写法；不另写长流程。
7. `## 执行要求` 第 1–8 条全部保留：agent 未确认前不执行任何带 `--agent` 命令；类型别搞混；只有 anysearch 需 key 且不得留占位符；逐条一行结果 / 失败贴错不静默；命令以本技能为准；先查再装不重装不覆盖本地配置；chrome-devtools-mcp 只装不启用；安装与配置分开授权。仅第 7 条原句末「（见第 4 步）」改成指向 `references/mcp.md` 的「第 4 步：chrome-devtools-mcp（MCP server）」入口（导航变化，约束不变）。
8. 不在主文保留第 2–10 步的简介 / 命令 / 配置 JSON / 逐条详细警告正文；它们完整进 refs。主文删除旧第 2–10 步标题、`#### 本地同步` 小节及其正文（由新索引与 §6 refs 承接），不得留下不到位的「见 references」空指针。

**主文入口映射（表中的小节标题与原文标题一致；指针一律为反引号包裹的真实相对路径）**：

| 步骤 | 条目 | 主文操作入口（指到 ref 的小节） |
| --- | --- | --- |
| 2 | Mattpocock Skills | `references/skills.md`「第 2 步：Mattpocock Skills（skill）」 |
| 3 | Repomix | `references/mcp.md`「第 3 步：Repomix（MCP server）」 |
| 4 | chrome-devtools-mcp | `references/mcp.md`「第 4 步：chrome-devtools-mcp（MCP server）」 |
| 5 | AnySearch | `references/mcp.md`「第 5 步：AnySearch MCP（HTTP MCP，需要 API Key）」 |
| 6 | codegraph | `references/cli-tools.md`「第 6 步：codegraph（工具 + MCP）」 |
| 7 | agent-browser | `references/cli-tools.md`「第 7 步：agent-browser（CLI + skill）」 |
| 8 | ClericPy/coding-skills | `references/skills.md`「第 8 步：ClericPy/coding-skills（skill）」 |
| 9 | skill-creator | `references/skills.md`「第 9 步：skill-creator（skill）」 |
| 10 | find-skills | `references/skills.md`「第 10 步：find-skills（skill，生态发现层）」 |
| 条件分支 | 本地同步（非默认步骤） | `references/sync.md`「本地同步（只有用户说「本地同步 / 同步技能」时才做）」 |

> 写法约束：上述表格在草案中为便于阅读把路径与小节标题分开写；落地时路径必须处于反引号或 Markdown 链接内（如 `` `references/skills.md`「第 2 步……」 ``），标题文字与路径之间不能把整串放进代码围栏而带入中文；不写 `references/*.md` 通配符、`references/<...>` 占位符、裸路径或 `#` 中文锚点。目标文件必须为真实文件；validate 只认存在性，不认标题是否存在，标题由人工 / 脚本另核。

## 6. references 计划与无损清单

每个 ref 文件顶部只新增一行 H1（如 `# Skills 类条目（install-toolchain）`）与一行「何时读」，之后放原小节整节；源小节原先的 H2 标题保持文本与原编号，`本地同步` 从 H4 升为 H2（只改 Markdown 标记，正文与编号 1–11 原样）。不新写步骤、不改命令拼写、不改标题中的名称。下表字节 / 行数为原小节 canonical 实测，新增的 H1 / 何时读 / 空行不计入源值；预计文件总量见 §6.5。

### 6.1 `skills/install-toolchain/references/skills.md`（新增）

- **何时读**：本次选中第 2、8、9、10 步任一 skill 条目时，按主文该步骤指针读对应小节；未选中不读。只装 / 更新技能，不写 MCP 配置。
- **移动映射与必须保留的内容**：

| 原点文本锚点（整节，含标题） | 预计源 B / 行 | 内容核验清单（不得丢） |
| --- | ---: | --- |
| `## 第 2 步：Mattpocock Skills（skill）` | 1,213 / 10 | Mattpocock 简介与 `https://github.com/mattpocock/skills`；完整 18 个点名子技能（`grilling`、`grill-me`、`grill-with-docs`、`writing-for-agents`、`domain-modeling`、`codebase-design`、`diagnosing-bugs`、`research`、`tdd`、`resolving-merge-conflicts`、`pr`、`handoff`、`to-questionnaire`、`prototype`、`wizard`、`retro`、`teach`、`improve-codebase-architecture`）与 `npx skills@latest add ... --agent <AGENTS> -g -y`；只装 18 个、其余（`ask-matt`、`to-spec`、`to-tickets`、`triage`、`wayfinder`、`loop-me`、`implement`、`implement-spec`、`code-review`、`wait-what` 等）不装的原因；Claude Code `claude plugins install mattpocock-skills` 已装则不要重复 |
| `## 第 8 步：ClericPy/coding-skills（skill）` | 1,467 / 16 | 本仓 8 个技能及逐个用途 / 调用方式（含 `aaaaa` 仅手动、`install-toolchain` 本流程仅手动）；两条 update 坑（只对已装生效、不认 slug 且静默退出 0）与第 ③ 条失败后重跑 add 幂等；首次 `npx skills add ClericPy/coding-skills --agent <AGENTS> -g -y`、按名 `npx skills update ccccc change-linter -g -y` 与升级全部须明说（见主文第 1 步）注释；装完 `npx skills list` 核对与 README 指针。**不含**第 8 步之后的「本地同步」正文 |
| `## 第 9 步：skill-creator（skill）` | 467 / 7 | Anthropic `https://github.com/anthropics/skills` 简介、全生命周期（明确意图 → 草稿 → 测试 → 并行评测 → 按反馈迭代）、`npx skills add anthropics/skills --skill skill-creator --agent <AGENTS> -g -y` |
| `## 第 10 步：find-skills（skill，生态发现层）` | 1,456 / 10 | Vercel Labs 发现层、仓库 `https://github.com/vercel-labs/skills` 与 `skills/find-skills/`、不得误写成 `vercel-labs/agent-skills` 及原因；skills.sh 榜单 / `npx skills find` / 安装量 / 来源 / star 门槛；安装命令与 `--skill find-skills` 可省但保留的语义；两条「不要照抄它 SKILL.md」警告（`-y` 不豁免第三方确认，仓库 / 名称 / 来源 / 安装量须先说清；错误示例 `vercel-labs/agent-skills@react-best-practices` 与正确 `vercel-react-best-practices`） |

### 6.2 `skills/install-toolchain/references/mcp.md`（新增）

- **何时读**：本次选中第 3、4、5 步任一 MCP 条目时读对应小节；先过计划卡，按主文安全边界先确认再执行。未选中不读。
- **移动映射与必须保留的内容**：

| 原点文本锚点（整节，含标题） | 预计源 B / 行 | 内容核验清单（不得丢） |
| --- | ---: | --- |
| `## 第 3 步：Repomix（MCP server）` | 926 / 31 | Repomix 简介与仓库链接；打包外发风险提示（按 `.gitignore` / repomix 忽略配置排除密钥、`.env` 等敏感与大文件，报确认范围）；Windows/macOS/Linux 推荐 `npx -y repomix --mcp`；npm 全局 / macOS brew 备选；stdio `mcpServers.repomix` JSON 的命令和参数 |
| `## 第 4 步：chrome-devtools-mcp（MCP server）` | 1,739 / 29 | 官方仓库、能力与 `--autoConnect` 对象（已运行 Chrome 144+、登录态 / Cookie / 已开标签页、需 `chrome://inspect/#remote-debugging`）；B2 的数据边界单独确认说明；Node LTS + Chrome 144+ 前置；`npx -y chrome-devtools-mcp@latest --autoConnect`、对应 JSON；**装好默认不要启用**（schema 占上下文、agent-browser 29 schema ~16k tokens 先例；DSH `disabled: true` / `!!js` 说明；无开关 harness 的备用位置 `<name>.example.json`；启用时优先 `--slim` 仅 3 个工具） |
| `## 第 5 步：AnySearch MCP（HTTP MCP，需要 API Key）` | 4,674 / 43 | 简介（Web / 金融 / 学术 / 安全 / 法律 / 代码垂直域 + 提取；无 key 匿名低速率；有 key Bearer；控制台链接）；1 弹窗问 `as_sk_...` key；2 优先环境变量（Windows `setx ANYSEARCH_TOKEN <key>` 后新开终端；macOS/Linux profile）及 Claude Code `${ANYSEARCH_TOKEN}` / `${VAR:-默认值}` 展开与失败、Codex `bearer_token_env_var` / `http_headers` / `env_http_headers` / `codex mcp add` 边界、OpenCode `{env:ANYSEARCH_TOKEN}` 与 `mcp` + `"type":"remote"`、DSH `~/.dsh/cordis.patch.yml` 的 `Authorization: !!js "\`Bearer ${process.env.ANYSEARCH_TOKEN}\`"` **双引号必须保留**及失败炸掉整层 MCP 的两种错写法、重启与先设变量 / 旧终端 / 热重载 `Bearer undefined` / `invalid_api_key`、验证不得用 `echo %ANYSEARCH_TOKEN%`（DSH 擦除 KEY/PASSWORD/SECRET/TOKEN 子进程变量）、回滚写法、`X-Anysearch-Client: mcp/1.0.0` 固定非密钥；3 仅目标不支持变量引用时退回明文的三项告知（配置含密钥、不提交 git、权限收紧；优先 user；拒绝则匿名不写 header）；4 通用明文 JSON（占位 `<ANYSEARCH_TOKEN>`）与 Claude Code `claude mcp add --transport http ... --scope user --header ...`；5 验证命令（`claude mcp list` / `codex mcp list` / `opencode mcp list`、DSH `--dump-config` 搜不到 `as_sk_` / `--dump-default-config` 诊断 / 实际搜索出结果、变量可见 / 重开或重启、仍不行才明文、配置写出不等于装成功） |

### 6.3 `skills/install-toolchain/references/cli-tools.md`（新增）

- **何时读**：本次选中第 6、7 步任一工具型条目时读对应小节；未选中不读。codegraph 先工具后 MCP；agent-browser 不写 MCP。
- **移动映射与必须保留的内容**：

| 原点文本锚点（整节，含标题） | 预计源 B / 行 | 内容核验清单（不得丢） |
| --- | ---: | --- |
| `## 第 6 步：codegraph（工具 + MCP）` | 1,175 / 29 | 本地优先代码智能简介、Rust + Tree-sitter + SQLite、零扫描 / 自动增量、仓库链接；`serve --mcp` 为 stdio；Windows PowerShell 官方脚本（`irm .../install.ps1` 交给 `iex`）、macOS/Linux curl 脚本、npm 全局备选；`codegraph install` 自动写各 agent 配置须按计划卡确认、项目内 `codegraph init`、`codegraph serve --mcp` |
| `## 第 7 步：agent-browser（CLI + skill）` | 1,190 / 34 | Vercel Labs 简介与仓库、Rust 内核 / Node daemon / Chrome for Testing、accessibility tree 与操作能力；不写 MCP 配置（自带 `agent-browser mcp` 本清单不启用）；npm 全局 + `agent-browser install` 下 Chrome；brew 备选、cargo 源码、Linux `install --with-deps`；`npx skills add vercel-labs/agent-browser --agent <AGENTS> -g -y`；薄发现层与 `agent-browser skills get core` / `--full` / electron、slack、dogfood 专项 |

### 6.4 `skills/install-toolchain/references/sync.md`（新增）

- **何时读**：仅用户明说「本地同步 / 同步技能」时读；不在第 0–10 步默认流程；不自动同步。
- **移动映射与必须保留的内容**：

| 原点文本锚点（整节，含标题） | 预计源 B / 行 | 内容核验清单（不得丢） |
| --- | ---: | --- |
| `#### 本地同步（只有用户说「本地同步 / 同步技能」时才做）` | 3,729 / 17 | 标题升为 H2，正文 1–11 条及末句全部原样：只认明说、不自动同步、不把装好了当同步完了；`npx skills list -g` 记状态；已 push 走 `npx skills update <技能名> -g -y`、未 push 停手并给两条候选、未经授权不手工复制、只认技能名不认 slug；`diff -r` 零差异（`__pycache__` 除外）且记 mtime；只碰已装副本不动仓库 / 角色指令、角色重建另走 role-factory；无需本地备份 / 不留 `.bak`；原始差异用 `--strip-trailing-cr` 复判、行尾与内容分开报；删除的仓内技能同时清 `~/.agents/skills/<name>/` 与其它 harness（如 `~/.zcode/skills/<name>/`）及台账、三方对账；9–11 条全局 AGENTS.md 同步（仅同时提到 AGENTS.md / 全局指令时做）：真源 `<同步盘>/claude/AGENTS.md`、先探测硬链 / 软链 / 新建，列 `~/.agents/AGENTS.md`、`~/.pi/agent/AGENTS.md`、`~/.dsh/AGENTS.md`、`~/.zcode/AGENTS.md`，`cp` 不断链 vs 编辑器替换断链、`fsutil hardlink list`、`mklink /H`、先按第 11 条比对内容不同先报不重建、`<同步盘>` 占位不写绝对路径、仓库模板不反向覆盖；`(Get-Content <文件> -Raw -Encoding UTF8).Length` 与全文一致 / CRLF 陷阱 / 装好不算完成；两侧不一致不自动覆盖、先按第 7 条归一化行尾、报行数 / 字节数 / `diff` ≤10 行交用户选方向、只允许同步盘 → `~/.pi/agent/AGENTS.md` / `~/.agents/AGENTS.md`、模板不得反向覆盖同步盘；末句「技能版本只是三件事之一；全局 AGENTS 指令同步见上面第 9–11 条；角色指令重建见 role-factory 的 flow.md §15」保留（不新增 AGENTS 规则引用） |

### 6.5 文档、版本与规模

- **版本**：`install-toolchain` 1.7.1 → **1.8.0**。理由：这不是修错或措辞微调，而是把 18,036 bytes / 226 行搬成 4 个新分包文档并新增按类型入口，属于向后兼容的结构性增强（minor）；安装命令与授权语义不变，不属 major。若 Leader 将纯重构视为 patch，可改 1.7.2，但需改本文 R6 与 CHANGELOG 的版本并保持一致；作者推荐 1.8.0。
- **`README.md`（改）**：在 `## 批量安装工具链（可选）` 原有介绍段后加一句说明主文件负责总流程 / 安全门，条目细则按类放在四个相对链接（`./skills/install-toolchain/references/skills.md` 等），只在处理对应条目或用户明说本地同步时读，避免长文一次加载。技能表 install-toolchain 行、8 个技能的计数、首装命令与调用方式不变（不改其他 B0/B1/B2 行）。
- **`CONTRIBUTING.md`（不改）**：现有 `## references/ 与 scripts/` 已说明「流程留主文、命令 / 规则下沉 references、引用写明何时读、单 ref 超 300 行加目录」；Leader 决定 4 明确本轮不改，保留 B3 已改内容。不新增仓库约定 / 硬规则 / 门禁。
- **`CHANGELOG.md`（改）**：在 `## 未发布` 顶部按现有「`- **HH:MM**` + 反引号 `docs:` 前缀」条目格式插入 B5 条目（实际实施时刻、按实测）。须记 `install-toolchain` 1.7.1 → 1.8.0、四个新文件与三动作 / 计划卡 / 本地同步 / 安全边界保留、主文实测前后 bytes / 行数、`validate --strict` 与 `test_verify --force` 证据、README 指引、CONTRIBUTING 未改、未执行安装 / 同步。不写个人绝对路径或未实测的数字。
- **`notes/designs/`（改 + 新增）**：实施时（评审通过后）把本草案复制到仓库 `notes/designs/2026-12-28-b5-install-refs.md`，首行状态按评审结果（评审前 `待评审`，通过后 `已定稿（Leader YYYY-MM-DD 评审通过）`）；`notes/designs/README.md` 表格末尾加一行，列日期 / 主题（B5 install-toolchain 拆 references，P2-7）/ 状态 / 相对链接 / 备注（B 档；R1–R8；install-toolchain 1.8.0；以 CHANGELOG 与交付块为准）。具体 Spec 文件按仓库惯例默认不入库（不 git add 具体设计稿），索引行随仓库走。
- **规模预估（不含 B0/B1/B2 基线）**：修改 4 个现有文件（SKILL.md、README.md、CHANGELOG.md、notes/designs/README.md）+ 新增 4 个 refs + 本地新增 Spec（默认不入库）。主文预计正文约 **8.4–9.0 KB / 78–90 行**（实测样排 8,357 bytes / 78 行，未加完整小节标题）；4 refs 预计合计 **约 19.5 KB / 约 245–255 行**，各自预计 `skills.md` ~5.0 KB / ~49 行、`mcp.md` ~7.8 KB / ~108 行、`cli-tools.md` ~2.7–2.8 KB / ~67 行、`sync.md` ~4.0 KB / ~21 行；README / CHANGELOG / 索引 / Spec 约 20–50 行。净增约几十行；Git diff 因搬运预计合计约 500–650 行增删（绝大多数是搬迁，不是新指令）；若实际新增行 >500，提交时按 `ccccc` 在 Body 说明「拆文件搬迁、非功能扩张」。实际数字以实施后实测为准，不拿预估写进 CHANGELOG。

## 7. 行为变化清单

| # | 原版 → 新版 | 性质 / 影响 | 是否需要 Leader 另行确认 |
| --- | --- | --- | --- |
| 1 | 触发 install-toolchain 时整份单文件加载 → 先加载主文（总流程 / 计划卡 / 安全边界 / 索引），处理第 2–10 步条目时按类读对应 reference 小节 | **阅读 / 加载路径变化**，是 P2-7 的目标；按步骤得到同一组规则与命令，未改任何安装 / 配置 / 同步判定；若一次执行覆盖多类，实际读取的总文本可能不比原单文件少 | 属用户已同意 P2-7 的拆分；建议按本方案执行 |
| 2 | 主文分类表增步骤 / 操作入口列；新增安全边界短摘要、本地同步单独入口；主文删去已迁出的步骤正文 | 结构、导航、可读性变化；安全摘要只重述原文已有门禁，不新增或放宽规则；原文细节仍在 refs | 已按 Leader 决定 2 保留安全摘要（不删安全 / 确认约束） |
| 3 | 第 4 步任何逐字原文未改，仅执行要求 7 的括号导航从「见第 4 步」改成指向 `references/mcp.md` 对应小节 | 指针可达性修正；行为不变 | 否（P2-7 结构内） |
| 4 | 技能分发包由 1 个 SKILL.md 变为 SKILL.md + 4 个 refs；metadata.version 1.7.1→1.8.0 | 向后兼容的结构版本；安装器未运行，快照式副本日后仍需正规 update（本次不做同步） | 已按 Leader 决定 1：1.8.0；无安装行为验证 |
| 5 | README / CHANGELOG / notes 索引同步更新；CONTRIBUTING 不变；scripts / tests 仅做 B3 inventory 路径适配 | 文档维护 + 校验脚本的单源位置更新；无安装器、门禁或权限行为变化 | 否（适配见 §12） |

**不做的行为变更（须防守）**：不增加 / 删除 / 替换条目；不改 10 个步骤的安装顺序与命令参数、`-y` / `--agent` / `--slim` / `--autoConnect` 等语义；不改变「先查再装 / 跳过已存在 / 安装与配置分开授权 / Chrome 默认不启用 / 三个升级动作分开确认 / 本地同步仅明说触发 / 不自动覆盖分叉」；不引入新权限、新依赖、新平台、费用、联网验证；不把主文安全摘要当作新的第二套详细指令去扩展；不引入 AGENTS 规则引用或修改 AGENTS 本身。

## 8. 输入 / 输出 / 判定 / 失败模式

- **输入**：当前工作区 B0–B4 后的 `skills/install-toolchain/SKILL.md`（实施前 331 行 / 24,441 文件 bytes / 正文 23,980 bytes，hash 见 §2 + §12）；README / CONTRIBUTING / CHANGELOG / notes 索引现状；评估计划 P2-7、用户同意与 Leader 4 项决定；现有 `validate.py` / `test_verify` 行为（含 B3 检查）；本 Spec 的 R1–R8。
- **输出**：修改后的主 SKILL.md（版本 1.8.0，正文 8,396 bytes / 86 行）；4 个新 refs（256 行 / 18,870 bytes）；README、CHANGELOG、notes/designs 索引、本 Spec；`scripts/validate.py` 与 `tests/test_verify.py` 的 inventory 路径最小适配；自证记录（实测字节 / 行数、哈希对照、门禁原文与退出码）。
- **判定**：R1–R8 全部满足、门禁全绿且内容哈希 / 指针 / 文档证据齐 → 达标可交 QA；任一缺项或未跑 / 失败按未通过或不完整上报，不把「看起来像拆好了」写成通过。验收 / 放行由 Leader→QA，不在本角色自评。
- **失败模式**：① 搬家漏段 / 丢围栏 / 丢限定词、把「不得」「仅」「不默认」删掉 → R2 失败；按原节哈希回拷，不重写概括。② 主文有裸 `references/...` 或错字路径、标题缩写不存在 → validate error 或人工锚点核查失败；改真实指针、不改校验规则。③ 主文超 12,000 bytes / 120 行或 `--strict` 报主文字节 warning → R4；只压缩新增的重复摘要或去掉冗余说明，不删除原文命令 / 约束、不改阈值。④ 未跟踪新 refs 的 CRLF / BOM 未被 `validate` 与 `git diff --check` 覆盖 → R7；读取原始字节显式核对。⑤ 把主文安全摘要扩成另一套新规则 / 放松门禁 → R5 失败；须回到原文。⑥ 为拆文件顺手改 B2 三动作、Chrome / anysearch 细节或 B0/B1/B2 文件 → 越界，立即按快照停止并恢复自己那一批。⑦ 运行安装 / 联网测试或改全局 / 已装副本 → 越界，不执行。⑧ validate / test_verify 新增失败而原因是另一个并发批次 → 记录基线差异与归因，不凭判「修好」、不自行回退别人的改动。

## 9. 实施验证门禁（实施轮在最终状态重跑，命令原文与通过 / 失败 / 跳过入交付块）

1. `uv run --no-project scripts/validate.py --strict` → 期望 8 个技能，0 error，0 warning，exit 0；确认无 install-toolchain 正文警告。
2. `uv run --no-project tests/test_verify.py --force` → 实施时 B3 后基线 / 最终均 **Ran 102 tests，OK（skipped=2）**，exit 0；不设 `CS_SLOW=1`，不跑 `tests/test_install.py` / 安装命令（网络约束）。B5 只改 4 个 inventory 负向用例的目标路径。
3. `git diff --check` → exit 0。因新 refs 未跟踪，另用只读脚本 / 字节检查确认每个新文件：UTF-8 无 BOM、仅 LF（无 CR）、末尾换行；等价地记录 `git status` 并人工确认（不通过改 CI / 阈值代替）。`validate.py` 的 `check_line_endings` 仅在文件被 git 跟踪后覆盖它，不能用「strict 已过」替代这一步。
4. **主文预算**：以 `validate.py` 的 `body_byte_count` 口径读取 frontmatter 后正文，实测 **body_bytes = 8,396、body_lines = 86**（≤ 12,000 / ≤ 120）；四个 refs 行数 55 / 112 / 69 / 20，均 `< 300`，无单个超 300 行需目录的情形；已写入 CHANGELOG / 交付块。
5. **无损哈希核对**：实施前把原 `SKILL.md` 复制到系统临时目录作快照，记录 SHA-256；实施后用原文本锚点提取每个移动小节（canonical：去掉结尾空行 / `---` 分隔，保持节内每一字节）与快照同节比 SHA-256：9 个原 H2 小节（第 2–10 步）应逐字相同；`本地同步` 仅标题标记从 H4 改为 H2，去掉该标题行后的正文哈希必须相同。主文保留的原小节（导语、第 0 步、计划卡、第 1 步、执行要求除第 7 条指针）同样比原文 / 记录唯一变更。对 `skills.md` / `mcp.md` / `cli-tools.md` / `sync.md` 分别扫关键清单：21 个围栏：主文 1 + refs 20；12 个 URL 全在 refs；重新测量并人工抽查关键点：`--autoConnect` / `--slim` / `disabled: true` / `as_sk_` / `!!js` / `ANYSEARCH_TOKEN` / `X-Anysearch-Client: mcp/1.0.0` / `agent-browser mcp` / `agent-browser skills get core` / `codegraph install` / `codegraph serve --mcp` / `npx skills update -g -y` / `npx skills update <技能名> -g -y` / `find-skills` 的字面与上下文仍在（摘要新增的复述不计为丢失或替代；原文整节仍需在 refs）。再逐条核对 §6 内容清单中的每个命令 / 警告 / 回滚。
6. **指针核对**：抽取主文 `POINTER_PATTERN`（`check_pointers` 同口径，反引号与 Markdown 链接、去 `#` 与 `./`），确认实际目标集合 ⊆ `{references/skills.md, references/mcp.md, references/cli-tools.md, references/sync.md}` 且四个文件全部存在；再检查每个入口指针后的标题文本与 ref 实际 H2 标题一致。确认主文没有 `references/<...>` 占位符、没有无路径的「见 references」空指针、refs 内无新增跨文件链接（避免 validate 不查的内部死链）。
7. **保留 / 范围核对**：以实施前快照 / status 哈希清单对照：只改白名单文件；B0–B4 的其它文件（尤其 `TEMPLATE-AGENTS.md`、角色文件、ppppp / role-factory、B3 change-linter / CRE、B2 的 aaaaa / ccccc / 模板注释）SHA / 内容不变；除 inventory 路径适配的 `scripts/validate.py` 与 `tests/test_verify.py` 外，其它脚本 / 测试、`TEMPLATE-roles.md`、`TEMPLATE-SKILL.md`、其它技能目录无本轮 diff；新 refs / main 新增行无 `AGENTS §`、无新 skill 规则引用（保留 sync 原文对全局 AGENTS.md / `TEMPLATE-AGENTS.md` 的操作对象字样）；实施自证轮不自行 commit / push，提交与推送仍按用户逐次授权。
8. **文档核对**：README 的 4 个 refs 相对链接均存在；CHANGELOG B5 位于 `## 未发布` 顶部、格式与前缀一致、数字是实测；notes/designs 索引行链接到实际 Spec 且状态与首行一致（评审前待评审、评审后定稿）；CONTRIBUTING 未改。
9. **环境与证据记录**：Windows / uv 0.11.3 / PowerShell，工作区非干净（含 B0–B4 未提交基线，B5 变更叠加上去）、测试环境未联网；skipped=2 均为 `CS_SLOW` 慢测；任何失败 / 未跑不计通过。交付用本角色六字段，自评交 Leader 转 QA，不自行验收。

## 10. 风险与回退

| 风险 | 触发信号 | 预防 / 处置 |
| --- | --- | --- |
| **搬家丢内容**（最大风险）：长 AnySearch、Chrome、sync 上下文被改写或漏字，尤其否定 / 限定词、YAML 引号、命令参数 | 哈希不等、围栏 / URL / 关键 token 减少、清单对不上 | 用快照锚点整节搬，禁止顺手重写；主文只加索引 / 门禁摘要；失败时从快照重拷对应节，不手工补写 |
| **validate 盲区**：只查 SKILL.md 文件存在，refs 内死链 / 标题不存在不报；未跟踪 refs 的行尾不进入 `check_line_endings` / `git diff --check` | strict 绿但锚点找不到 / CRLF / BOM / 少 newline | R3 / R7 额外人工或只读脚本核对；不新增 refs 内交叉链接；把断链改成正确文件而不是放宽门禁 |
| **主文预算**：安全摘要 + 索引过宽接近 12 KB 或严格阈值 | body_bytes 实测超目标 / `--strict` warning | 先删重复摘要和说明，保持门禁；不删任何原文命令 / 警告；不调整 `BODY_MAX_BYTES` |
| **B0 / B1 / B2 未提交状态冲突**：直接 `git diff` 混入基线；补丁覆盖 B2 三动作 / Chrome 确认 / B0 AGENTS 清理 | 相对 HEAD 的 diff 超过 B5 白名单；基线文件哈希变 | 实施前快照白名单与基线 hash；按当前文本锚点重读再改；只按快照回退自己的文件，禁止 `git checkout -- <文件>` / `git reset --hard`；不碰 B0 的 TEMPLATE-AGENTS / 角色 / 删除 output-style，不碰 B1 的文档行 |
| **并发 B3 / B4**：后续批次也改 README / CONTRIBUTING / CHANGELOG / notes 索引，或改 scripts/tests | 同一文件刚被另一个批次改写 / 冲突 | B5 在 B0/B1/B2 文案稳定之后实施；如果 B3/B4 并行，串行执行或先重读最新文件再打补丁，绝不覆盖别人的更改；遇到未知修改报告 Leader，不自行 rebase / 强推 |
| **AGENTS 互引回潮**：为了解释 sync 写「按 AGENTS §X」或给主文加重规则引用 | 新增 `AGENTS §` / 规则指针 | B0 已落地自包含，B5 只保留 sync 原有对 AGENTS.md / TEMPLATE-AGENTS.md 的操作对象；不新增规则引用，不改 AGENTS |
| **总文本量反增 / 维护第二套规则** | 全类目一次读取超过旧文件；主文摘要与 refs 漂移 | 承认总量可能上升；主文只留不可跳过的短摘要与入口，命令 / 细节只在 refs；后续变更按条目只改 ref 小节，摘要只覆盖门禁，若冲突以原文节为准回到逐字一致 |
| **版本 / 文档承诺未实测** | 写进 CHANGELOG 的字节 / 版本 / skipped 与最终不符 | 实施后按实际重测填写；本草案预估不写入最终记录；不声称跑了安装或联网测试 |
| **回退失败** | 恢复后 B0/B1/B2 丢失或工作区不一致 | 只按快照恢复 B5 触及文件并核对 baseline；不重置共享工作区、不删未跟踪设计稿；无法恢复则停在报告中，不擅自扩大破坏 |

**回退方案**：实施前将白名单待改文件 + 原 `SKILL.md` 复制到仓库外临时目录（例如系统 temp 的批前快照目录，含 B5 前内容），记录 SHA-256 与 `git status`；实施后的回退只按快照恢复 `skills/install-toolchain/SKILL.md` 与 README / CHANGELOG / notes 索引，并移除本批新增的 4 个 refs 与（若已复制）本批 Spec 文件；不动 B0/B1/B2 的其余文件，不手工还原已装副本 / 全局配置（本轮从未修改）。如果只是某个 ref 内容错误，优先按原节哈希重拷该节，不整批回退。

## 11. 依赖、实施顺序与评审决定

**依赖**：

- B0 已把 AGENTS 恢复自包含并移除对 install-toolchain 的规则引用；B5 不重新引入 AGENTS 规则引用，也不改 B0 文件。原「本地同步」第 9–11 条关于全局 AGENTS.md 的**操作对象**说明按原文留在 `references/sync.md`（真源在同步盘），没有任何规则 § 引用。
- B1 / B2 已落地在当前未提交工作区；B2 的 1.7.1、计划卡 / 三升级动作、Chrome 确认门、Repomix / codegraph / anysearch 确认、8 技能清单都是输入，拆分后均原样存在（见 §12 哈希对照）。
- B3 / B4 已完成并保留。B3 机械检查与 `check_skill_inventory` 曾指向 `skills/install-toolchain/SKILL.md` 的 `## 第 8 步`；B5 将第 8 步移到 `references/skills.md`，因此对该读取路径与 4 个负向测试做最小适配（不在主 SKILL 保留第二份清单句，避免双源）。
- 实施轮前置：已读当前工作区与原文、记录 HEAD 与工作区、把待改文件快照到系统临时目录 `%TEMP%\b5-before-20261228` 并记录 hash；前批改动全部保留。

**实施顺序（已执行）**：①快照 + 测基线 hash / bytes；②从快照按锚点搬出 `skills.md`、`mcp.md`、`cli-tools.md`、`sync.md`（每文件加 H1 + 何时读），按哈希验证；③重写主文分类索引、加安全边界短摘要 / 本地同步入口、改执行要求 7 指针、删已迁正文并升 1.8.0；④改 README / CHANGELOG / notes 索引、落盘本 Spec；⑤全门禁 + 无损 / 范围 / 字节核对，写交付；未 commit / push / QA。

**评审决定（Leader 2026-12-28，已并入实施）**：

1. **版本粒度**：`install-toolchain` 1.7.1 → **1.8.0**（主 SKILL / CHANGELOG / 本 Spec 一致）。
2. **主文安全摘要**：保留按类型安全门短摘要；文案按实测精炼，但不删安全 / 确认约束（见主文「按类型的安全边界」）。
3. **文件命名**：采用 `references/sync.md`，主文、README 与索引一致，不混用别名。
4. **CONTRIBUTING**：本轮不改（保留 B3 已改内容），其 hash 与 B5 前一致。
5. **B3 inventory 接口冲突（Leader 指示的最小适配）**：`check_skill_inventory` 改为只从 `references/skills.md` 的 `## 第 8 步` 读「含 N 个技能：…」，错误标签用实际路径；`tests/test_verify.py` 的 4 个 inventory 负向用例同步改目标文件。B3 其余检查、断言、README 数量句核对均保留；不回退任何 B3 新检查，不放宽门禁规则（见 §12）。

## 12. 实施记录（2026-12-28 实施轮）

- **快照**：`%TEMP%\b5-before-20261228\` 保存了修改前 7 个目标文件（其中 6 个 B5 会触发改动的白名单文件 + 未改的 `CONTRIBUTING.md`）及 `all-status-hashes.tsv`（B5 前工作区 40 个叶子文件 hash 清单）。原 `skills/install-toolchain/SKILL.md` 为 331 行 / 24,441 文件 bytes / 正文 23,980 bytes，SHA-256 `FD44BCFBBCF84BA374709B45F2BDA61D622FC90D2432CE8A296F4E5E0A84E837`。回退按此快照恢复，不用 `git checkout --` / `reset` / `clean`。
- **实际改动白名单（共 11 个文件）**：修改 6 个既有文件 `skills/install-toolchain/SKILL.md`、`README.md`、`CHANGELOG.md`、`notes/designs/README.md`、`scripts/validate.py`、`tests/test_verify.py`（后两个仅 inventory 路径适配，见下）；新增 5 个 `skills/install-toolchain/references/{skills,mcp,cli-tools,sync}.md` 与 `notes/designs/2026-12-28-b5-install-refs.md`。`CONTRIBUTING.md`、`TEMPLATE-AGENTS.md`、角色文件、其它技能、依赖 / CI 未改。
- **主 `SKILL.md` 实测**：版本 `1.8.0`；文件 94 行 / 8,857 bytes；正文（frontmatter 后）**8,396 bytes / 86 行**（原 23,980 bytes / 324 行），SHA-256 `BCF67B00BCE5758B1825ED083BAA176D0535A62E618D311BC38311E758F98DD8`；保留 H1 与三句导语、分类总览（原 3 列 + 步骤 + 操作入口，10 个条目逐一并回原词）、原规则与执行顺序/本地同步提示、第 0 步、安装前计划卡、第 1 步、执行要求 1–8；新增「按类型的安全边界（读 references 前先看）」短摘要（实测 1,040 bytes / 6 行，约 1.1 KB）与「本地同步（条件分支，不在默认安装顺序内）」入口；执行要求第 7 条括号导航改为 `references/mcp.md` 对应小节。原第 2–10 步及 `#### 本地同步` 正文已从主文移除。
- **4 个 refs 实测（均新增 H1 + 何时读，正文为原小节逐字）**：

| 文件 | 行数 | 字节 | 来源小节（原 SKILL 锚点） |
| --- | ---: | ---: | --- |
| `references/skills.md` | 55 | 4,842 | 第 2 步 Mattpocock（原 L68–77）、第 8 步 ClericPy/coding-skills（原 L262–277，不含本地同步）、第 9 步 skill-creator（L299–305）、第 10 步 find-skills（L309–318） |
| `references/mcp.md` | 112 | 7,551 | 第 3 步 Repomix（L81–111）、第 4 步 chrome-devtools-mcp（L115–143）、第 5 步 AnySearch MCP（L147–189） |
| `references/cli-tools.md` | 69 | 2,573 | 第 6 步 codegraph（L193–221）、第 7 步 agent-browser（L225–258） |
| `references/sync.md` | 20 | 3,904 | 原 `#### 本地同步…`（L279–295）标题标记 H4→H2，正文 1–11 条与末句逐字 |

  合计 256 行 / 18,870 bytes，单个 ref 均 < 300 行。四文件均为 UTF-8 无 BOM、仅 LF、末尾换行、无尾随空白（原始字节核对）。
- **无损核对（实施后对快照）**：9 个原 H2 小节（第 2–10 步）逐字节相同，SHA-256 前 16 位分别为 `736e0b06e9c59a0b`（第 2 步）、`3a8ff9da6ba4d3fa`（第 3 步）、`38e535e5a31738ec`（第 4 步）、`bc850d29ba6b7d12`（第 5 步）、`fa45317d8616fc61`（第 6 步）、`01035d0f05dfbb0e`（第 7 步）、`bc4cadd807b1d41b`（第 8 步，不含同步）、`dd4ab33a593bd9ce`（第 9 步）、`65735a41996928b2`（第 10 步）；本地同步正文（去标题）`22a0939d0cb0d33b` 与原文一致，仅新 refs 的 H2 标记取代原 H4 标记。原 21 个代码块全部在合并后主文 + refs 中（主文 1、refs 20）；12 个 URL 全部在 refs、多重集与原文一致，主文未新增外部链接；`--autoConnect`、`--slim`、`disabled: true`、`as_sk_`、`!!js`、`ANYSEARCH_TOKEN`、`X-Anysearch-Client: mcp/1.0.0`、`agent-browser mcp`、`agent-browser skills get core`、`codegraph install`、`codegraph serve --mcp`、`npx skills update -g -y`、`npx skills update <技能名> -g -y`、`npx skills update ccccc change-linter -g -y`、`claude plugins install mattpocock-skills`、`find-skills` 等关键 token 均在合并后文本中存在。主文保留的原段（导语 / 第 0 步 / 计划卡 / 第 1 步 / 执行要求 1–6、8）逐字节未改；执行要求 7 仅括号导航变化。
- **B3 inventory 适配**：`scripts/validate.py` 新增 `INSTALL_INVENTORY_REF = "references/skills.md"`；`_install_inventory_section` / `_install_inventory_problems` / `check_skill_inventory` 改为读取 `skills/install-toolchain/<INSTALL_INVENTORY_REF>`，错误 label 也指向 `references/skills.md`（找不到小节 / 缺句 / 数字与名单不一致的判定规则、README 数量句核对不变）；`tests/test_verify.py` 4 个 `test_install_inventory_*` 用例的 target 改为 `root/skills/install-toolchain/references/skills.md`，测试方法与断言不变（测试数仍为 102）。B3 的模板自包含、规则引用、README/install 清单、change-linter 新测试全部保留且通过。
- **主文指针核对**：`validate.POINTER_PATTERN` 归一化抽取主文目标集合恰为 `references/skills.md`、`references/mcp.md`、`references/cli-tools.md`、`references/sync.md`，四目标均存在；索引 10 个步骤 + 同步入口的小节标题文本与 refs 实际 H2 标题逐条一致；无 `references/*.md` 通配、无 `<...>` 占位、无空指针、refs 内无新增跨文件链接。
- **文档 / 版本**：README 介绍段追加 4 个 refs 的阅读指引（4 个相对链接均存在）；`CHANGELOG.md` 未发布顶部新增 B5 条目（`docs:`，版本 1.7.1 → 1.8.0）；`notes/designs/README.md` 追加 B5 索引行；本 Spec 落盘、首行已定稿；CONTRIBUTING / 历史 CHANGELOG / 前批索引行未改。
- **门禁最终结果（详见交付块）**：`uv run --no-project scripts/validate.py --strict` → `合计: 8 个技能，0 个 error，0 个 warning`，exit 0；`uv run --no-project tests/test_verify.py --force` → `Ran 102 tests`、`OK (skipped=2)`（2 条 CS_SLOW 慢测；环境跳过 0），exit 0；`git diff --check` exit 0；四个新 refs 原始字节满足 UTF-8 无 BOM / LF / 末尾换行 / 无尾随空白。修改的 `.py`（`scripts/validate.py` / `tests/test_verify.py`，按 `.py` 规则判 L2：仓库脚本 / 测试被 import 调用）跑 `uv run --no-project skills/change-linter/scripts/verify.py --level L2 --files scripts/validate.py tests/test_verify.py` → `类型主检查器: ty（来源：未声明，按可用性回退）`，`执行: ruff ✓ | ruff ✓ | complexity ✓ | ty ✓`，`verify: 全部通过 (L2)`（exit 0）。
- **范围保留**：把 B5 前 `all-status-hashes.tsv` 与 B5 后工作区逐文件对照：40 个清单条目中 **34 个 hash 不变**（含 `CONTRIBUTING.md`、`TEMPLATE-AGENTS.md`、角色文件、`build_roles.py`、ppppp / role-factory、change-linter / CRE、B0–B4 其余技能与测试文件等），变化的恰为 B5 白名单的 6 个既有文件（`skills/install-toolchain/SKILL.md`、`README.md`、`CHANGELOG.md`、`notes/designs/README.md`、`scripts/validate.py`、`tests/test_verify.py`）；新增恰为 4 个 refs + 本 Spec。清单因 PowerShell 处理路径跳过 3 个非 ASCII 角色文件名（B0 改动），B5 未触碰它们。`git status --short` 由 B5 前 44 条为 46 条（新增 4 refs 所在未跟踪目录一行 + B5 Spec 一行）。
- **未验证 / 未做**：未运行 `tests/test_install.py`、`CS_SLOW=1` 完整慢测、任何安装 / 同步 / 联网命令；未在已装副本或真实 harness 上验证 version 1.8.0 的分发 / 加载（只改仓库真源）；未改全局 / 已装 / Vikunja；未 commit / push、未送 QA。
