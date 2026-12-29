状态：已定稿（Leader 2026-12-28 评审通过；裁定与实施记录见 §13/§15）

# Task #7 AGENTS 模板去 Python 专用化与并行需求建议

- 日期：2026-12-28（Asia/Shanghai）
- 档位：B 档（单仓模板 / 文档；不改产品代码、脚本、测试、安装器或依赖）
- 起草 / 实施：DevOps（独立子代理；第 1 轮出 Spec 与索引，第 2 轮按 8 项裁定实施并自证）
- 评审：Leader（2026-12-28 通过，0 必须修 / 3 建议并入）；验收：待交 QA（R1–R7 与校验命令复核）；最终用户确认
- 基线：worktree `C:\ld\github\coding-skills-wt-7`，分支 `feat/task-7-agents-python-neutral`，HEAD `dcf7346`（B0–B6 全量工作树快照，工作区干净）；`TEMPLATE-AGENTS.md` 93 行 / 22,984 bytes / 9,116 UTF-16 码元 / 9,093 Unicode 字符 / SHA-256 `33CDDA0DC544FB10534049F52152B03DC7671ABFFF3ABFB070E8C7E8BA5E8F52`；UTF-8 无 BOM、LF、末尾换行；无 `openspec/`，按规则落 `notes/designs/`
- 依据：Vikunja task #7（id 12，2026-12-28）需求原文 1–5；Leader 派单 R1–R7、六问已答与范围；`scripts/validate.py:581-615` 的模板自包含检查；`tests/test_verify.py:1896-1934` 对应回归；`notes/designs/` 现行 Spec 风格
- 已实施白名单：`TEMPLATE-AGENTS.md`、`CHANGELOG.md`（未发布顶部一条）、本 Spec、`notes/designs/README.md`（索引行与状态）；未改白名单外任何文件（实际见 §15）

## 1. 为什么（背景）

**需求原文（Vikunja task #7 / id 12，2026-12-28，五项）**

1. Python 专用的只放到 Python 章节里面，不要影响其他语言的项目。
2. 尤其是开头自称擅长 Python 的那部分。
3. httpx2 并不好用，还是别推荐他了。
4. 另外就是如果同时并行开发多个需求的时候，要么建议用户用 worktree，要么就是 QA 可以考虑把同类 QA 合并起来一起审查，免得：改一次 QA 一次浪费时间、或者 QA 完了又被同类关联修改弄坏上一轮 QA 导致白白验收。
5. 全罗列出来让用户筛选哪些留下哪些优化吧。

**为什么**：`TEMPLATE-AGENTS.md` 是跨项目个人全局基线；现文开头写「主语言 Python」，§3 / §4 / §5 / §7 又混入 `.py`、`site-packages`、`-I`、`ruff S324`、`requires-python`、`py -3`、`newline="\n"` 等 Python 专属内容，非 Python 项目会被这些默认口径带偏；`httpx2` 是用户明确不想保留的推荐；并行需求缺少 worktree 隔离或同类变更合并审查的建议，导致重复 QA，或前一轮验收被同类修改推翻；用户还要求把 Python 专属项全量列出供筛选。

**Leader 六问（已答，沿用）**

| 问 | 已答 |
| --- | --- |
| 1 真需要 | 是 |
| 2 边界 | 只改模板与文档白名单 |
| 3 能否更小 | 可以只做 R1–R3，但 R4 是任务原文明确要求的一条，仍保留；候选项全列给用户筛选 |
| 4 失败 | 规则被误删 / 漏迁或自包含被破坏；由 validate --strict、tests、QA 复审与 git diff 发现，可按快照回退 |
| 5 现成做法 | 沿用 B0 v2 结构与 validate.py 的 `check_template_self_contained`，不加脚本 |
| 6 验收 | QA 终验按 R1–R7 与校验命令复核，最终用户确认 |

## 2. 现状（REALITY）

基线复读（本轮，wt-7，工作区干净，HEAD `dcf7346`）：

| 事实 | 证据 |
| --- | --- |
| 模板基线：93 行、22,984 bytes、9,116 UTF-16 码元、9,093 Unicode 字符、SHA-256 `33CDDA0D…5E8F52`；UTF-8 无 BOM、LF、末尾换行 | 读取 `TEMPLATE-AGENTS.md`、`Get-FileHash`；与 Leader 派单一致 |
| 基线门禁通过 | `uv run --no-project scripts/validate.py --strict` → 8 技能、0 error、0 warning、exit 0；`uv run --no-project tests/test_verify.py --force` → Ran 105 tests，OK（skipped=2 慢测，环境跳过 0），exit 0；环境 Windows NT 10.0.26100.0、PowerShell 5.1.26100.9711、uv 0.11.3、git 2.56.1.windows.2；工作区干净 |
| Python 专属项分布：L3；L34（`.py`/`.sh`、`# noqa`）；L50（`site-packages`）；L55（`Python 用 -I`）；L57（`ruff S324`）；L85（`requires-python`）；L86（Python 规则）；L87（Python 默认选型含 `httpx2`）；L89（`py -3`、`newline="\n"`） | 逐行全文复读 + grep；逐项见 §7 全量清单 |
| `httpx2` 在 `TEMPLATE-AGENTS.md` 只出现于 L87；仓库历史 notes / CHANGELOG 里的旧提及不改 | grep 记录；R3 的 0 次针对本模板，历史记录不在 R7 白名单 |
| 自包含检查已有机械兜底，但不检查 Python 专属项 | `scripts/validate.py:581-615` 的 `check_template_self_contained` 只拦活跃技能名（8 个）、`按需读 Skill`、`output-style`；`tests/test_verify.py:1896-1934` 覆盖模板自包含用例；内容正确性须逐项清单 + QA 人工复核 |
| 根 `scripts/` 只有 `validate.py`；本批不动角色、生成物与脚本 | 目录实读；R7 白名单 |

**复读中与 Leader 初扫的差异**

- **漏项（新增）**：L89「写仓库文本显式 `newline="\n"`」是 Python `open` / `Path.write_text` 的参数语法，位于 §7 平台细则而不在 Python 条，应按 Python 专属项处理（P18）。Leader 初扫未列。
- **归类差异**：L34 的 `.sh` 属 Shell 而非 Python，但它与 `.py` 同在门禁句。建议把整句泛化为「所有改动按仓库配置…」，Shell 规则不削弱；若 Leader 要保留 `.sh` 明示例，用 P02 的备选。
- **行号确认**：L3、L34、L50、L55、L57、L85、L86–L87、L89 与初扫一致，无偏移；除 L89 `newline` 外未发现其它漏项；`httpx2` 只在 L87。

## 3. 应然（TARGET）

- 文首导语不再自称主语言 / 擅长 Python，改为语言中立（所有语言遵循仓库约定与官方文档）。
- 非 Python 章节（§1–§6、§7 的非 Python 条、§8）不出现 Python 专属规则、工具、字段或语法：`.py`、`site-packages`、`-I`、`ruff S324`、`requires-python`、`py -3`、`newline="\n"`、`# noqa` 等按 §7 清单逐项中立化、迁入 §7 Python 条或删除；规则语义不丢，JS / TS / Go 与 PowerShell / Linux 平台内容保留。
- §7 Python 条（`Python`、`Python 默认选型`、拟新增 `Python 平台与工具`）保留其余 Python 默认选型与规则；`httpx2` 全模板 0 次，且不换成推荐其他 HTTP 库。
- §2 末尾（推荐）新增语言中立建议条：并行开发多个需求时优先建议用户用独立 worktree 隔离；验证 / 验收方可把同类变更合并一次审查；语义是建议 / 可选，不是强制。
- 模板仍自包含：不含活跃技能名、`output-style`、`按需读 Skill`；`validate --strict` 8 技能 0 error 0 warning，`tests/test_verify.py --force` 全过（skipped 慢测如实记）。
- 文档同步：本 Spec + `notes/designs/README.md` 索引行；实现阶段在 `CHANGELOG.md` `## 未发布` 顶部追加一条含验证的 `docs:` 记录；README / CONTRIBUTING 非必要不改。

## 4. 范围（做 / 不做）与文件白名单

**已落盘文档（Spec + 索引）**

| 文件 | 动作 | 状态 |
| --- | --- | --- |
| `notes/designs/2026-12-28-task-7-agents-language-neutral.md` | 新建本 Spec，首行 `已定稿` | 第 1 轮新建 / 第 2 轮更新 |
| `notes/designs/README.md` | 追加 1 行索引并更新状态为 `已定稿` | 第 1 轮追加 / 第 2 轮改同一行 |

**已实施（Leader 2026-12-28 评审通过后执行；最终状态见 §15）**

| 文件 | 动作 | 要点 |
| --- | --- | --- |
| `TEMPLATE-AGENTS.md` | 已修改 | 按 §7 全量清单与 §8 最终文本（含 3 处微调）修改；实测 93 → 95 行 |
| `CHANGELOG.md` | 已修改 | `## 未发布` 顶部追加 `- **23:24**` 开头的 `docs:` 记录，含改动、验证命令与结果、未 commit 状态 |
| `notes/designs/2026-12-28-task-7-agents-language-neutral.md` | 已更新状态 | 首行 `待评审` → `已定稿`（Leader 裁定与实施记录见 §13 / §15） |
| `notes/designs/README.md` | 已更新同一行状态 | `待评审` → `已定稿（Leader 2026-12-28 评审通过；含 8 项裁定）`；不另起文件 |

**不做**

- 不改 `skills/**`、`scripts/**`、`tests/**`、`TEMPLATE-roles.md`、`TEMPLATE-SKILL.md`、`.gitattributes`、其它模板 / 角色 / 技能文件、`README.md` / `CONTRIBUTING.md`（非必要；若 Leader 认为必要，先点名行号与文案再纳入白名单）。
- 不改主工作区 `C:\ld\github\coding-skills`、`coding-skills-wt-2`、`coding-skills-wt-4`、全局 `~/.dsh/**`、已装副本、系统配置；不同步运行时全局 AGENTS。
- 不 commit / push / 强推 / rebase；不新增依赖、CI、门禁、阈值、超时或脚本；不联网。
- 不换成推荐其它 HTTP 库；不改历史 Spec / CHANGELOG 条目；不把技能名写进模板。
- 按 Leader 裁定（§13）实施，不越过裁定临时改文案；未获 QA / 用户确认前不写「已验证」。

## 5. 输入 / 输出 / 判定

- **输入**：Vikunja task #7 需求原文 1–5；Leader R1–R7 与六问答案；wt-7 基线 `TEMPLATE-AGENTS.md`（93 行 / SHA-256 `33CDDA0D…`）；`scripts/validate.py` 与 `tests/test_verify.py` 基线输出；`notes/designs/` 既有风格；用户后续对全量清单的筛选意见。
- **输出（第 1 轮）**：本 Spec（首行 `待评审`，含全量清单、备选、R1–R7 映射、验证计划、失败模式 / 回滚、依赖、待决）+ `notes/designs/README.md` 一行索引；不输出任何产品改动。
- **输出（第 2 轮，已实施）**：`TEMPLATE-AGENTS.md` 按裁定后的清单改动；`CHANGELOG.md` 未发布顶部记录；Spec / 索引状态更新；门禁与人工核对证据；六字段交付块交 Leader。
- **判定**：第 1 轮完成 = Spec 落盘、首行待评审、索引行追加、除这两处外 wt-7 无改动、未 commit / push（已完成）。第 2 轮完成 = 8 项裁定已落地、R1–R7 满足、门禁与人工核对通过（已完成，见 §15）；验收完成 = QA 终验通过 + 用户确认（**未完成，待 Leader 转 QA**），中间态不写「已验证」。若存在无法满足项，写「无法满足 + 原因 + 建议改哪条判据」，判据增删由 Leader 定。

## 6. 备选方案、取舍与架构分析

### 6.1 方案备选

| 方案 | 做法 | 取舍 / 代价 | 结论 |
| --- | --- | --- | --- |
| **A 语言中立化 + 迁入 §7 + 删 httpx2 + R4 建议条** | 按 §7 全量清单逐项：跨节 Python 专属中立化或迁入 §7 Python 条；保留 Python 章节其余规则与默认选型；删 `httpx2`；§2 新增并行需求建议条 | 改动 8 个基线行、新增 2 条（预计 93→95 行）；模板略长；需用户筛选保留项；不改技能 / 脚本 / 测试 / 生成物 | **推荐** |
| B 只改导语与 httpx2 | 只改 L3 与 L87 | 改动最小，但不满足 R2 / R4；非 Python 项目仍看到 Python 规则 / 工具 | 不推荐 |
| C 所有 Python 专属项整体搬入 §7 Python | 连 `.py`/`.sh` 门禁、`site-packages` 例、`requires-python` 例也搬进 §7 | 非 Python 章节最干净，但门禁 / 只读副本例子脱离原节语境，§7 Python 条膨胀，用户筛选更难 | 不推荐（用「通用句 + 迁入 Python 细节」的中和做法） |
| D 同步改角色 / 全局 AGENTS / 脚本 | 改 role-factory、全局配置，或加机械检查 | 超出 R7 白名单，触碰 `skills/**` 与全局；需另行授权 | 不做 |

**推荐理由（A）**：在 R7 最小白名单内满足 R1–R4；非 Python 章节不再被 Python 默认口径影响；Python 细节集中一处可维护；不新增脚本、依赖或生成物；代价是模板多 2 行且 §7 Python 条变长，运行时已装 / 全局 AGENTS 不会自动更新（本任务不授权同步）。

### 6.2 架构分析 / 依赖方向

- **真源与生成物**：`TEMPLATE-AGENTS.md` 是独立单文件模板，无生成器；`TEMPLATE-roles.md` 由角色源生成，不由它生成，本批不重生成。
- **自包含机械边界**：`validate.py` 的 `check_template_self_contained` 只检查活跃技能名（8 个）、`按需读 Skill`、`output-style`；它不检查 Python 词项或规则语义。R2 / R3 / R4 的内容正确性靠逐项清单 + QA 人工复核 + diff，不以 validate 通过代替内容正确。
- **依赖方向**：模板是给项目全局 AGENTS 的模板，不是技能 / 角色的上游真源；不新增对技能、脚本、角色的引用或生成关系。只改模板，不要求改角色文件或 `TEMPLATE-roles.md`。
- **单一规则单处**：迁移的 Python 细节放 §7 Python 条；§5 保留通用安全 / 弱哈希规则，去掉 Python 工具名 / 语法；避免同一规则双写。
- **模板自维护**：R4 新条并入现有 §2（不新增顶层章节）；Python 细节并入现有 §7。

## 7. 全量清单（基线 `TEMPLATE-AGENTS.md` 93 行；18 项）

统计：保留 8（P08–P13、P15、P16）；中立化 5（P01–P04、P07）；迁入 4（P05、P06、P17、P18；P18 同时把 §7 平台句中立化）；删除 1（P14）。共 18 项。**本表供用户筛选「哪些留下、哪些优化」；标「保留」也可被用户要求调整，但会牵动 R3 等判据，须 Leader 裁定后再实施。**

| 编号 | 基线行号 | 原文摘要（基线） | 所在位置 | 处置 | 理由 | 备选做法 |
| --- | --- | --- | --- | --- | --- | --- |
| P01 | L3 | 「主语言 Python，其他语言遵循仓库约定与官方文档。」 | 文首导语 | 中立化 | R1：不再自称主语言；改为各语言一律遵循仓库约定与官方文档 | 直接删整句；或改「语言以项目为准」 |
| P02 | L34 | 「`.py`/`.sh` 改动按仓库配置…」 | §3 门禁与配置 | 中立化 | 取消语言限定，所有改动按仓库配置 / 工具链；避免非 Python 被默认按 Python / Shell 口径 | 保留 `.py`/`.sh` 并另补各语言；或把 `.py` 限定迁入 §7 Python（`.sh` 非 Python） |
| P03 | L34 | 「新增 `# noqa` 等抑制须说明理由」 | §3 门禁与配置 | 中立化 | `# noqa` 是 Python 注释语法；改「新增 lint / 静态检查抑制须说明理由」 | 保留 `# noqa` 作例子；或迁入 §7 Python 作示例（与通用规则双写，不推荐） |
| P04 | L50 | 只读副本例子 `site-packages` | §4 只读副本 | 中立化 | 保留只读副本原则；改「各语言包管理 / 依赖安装目录」，不以 Python 目录为唯一例 | 删该例，只留 `~/.agents/skills/**`、`node_modules`；或迁入 Python 章节（不推荐） |
| P05 | L55 | 「（Python 用 `-I`）」 | §5 不可信下载 / 执行 | 迁入 §7 Python | §5 留「语言级机制只降低注入风险、不是沙箱」；Python 具体用法移入 §7 Python 新条，工具细节不丢 | 删除括号（丢工具细节）；保留原位仅作例子（若接受例子例外，但不符合 R2 严格口径） |
| P06 | L57 | 「（ruff S324）」 | §5 弱哈希 | 迁入 §7 Python | 通用弱哈希规则留 §5；Python 检查项移入 §7 Python，规则语义不丢 | 删括号；或中立化为「按仓库 lint 配置」 |
| P07 | L85 | 时效示例 `requires-python` | §7 时效 | 中立化 | 保留「按项目声明的最低版本，无声明按 CI」；删除 Python 字段名，保留 `engines` / `go.mod` 等非 Python 例 | 迁入 §7 Python 保留 `requires-python`；或全去例子只留通用句 |
| P08 | L86 | 强制项以仓库 `ruff` / `mypy` 等配置为准；无配置按工具官方默认并说明缺口 | §7 Python 小节 | 保留 | Python 专属且已在 Python 章节；R2 / R3 不动 | 精简为「以仓库配置为准」；或删整节（不推荐） |
| P09 | L86 | 禁裸 `except:`；优先捕获具体异常；边界层 / best-effort 清理可捕获 `Exception`，不得静默吞错并注释理由 | §7 Python 小节 | 保留 | 同上 | 拆分或精简；不在非 Python 章节出现 |
| P10 | L86 | 函数内导入只用于打破循环依赖、延迟 / 可选依赖或导入成本，并说明原因 | §7 Python 小节 | 保留 | 同上 | 同上 |
| P11 | L87 | 无既有选型且项目最低版本支持下优先 `pathlib` | §7 Python 默认选型 | 保留 | R3 要求保留；已在 Python 章节 | 删该项；或精简为「pathlib 优先」 |
| P12 | L87 | `dataclass(slots=True)` / `TypedDict` 仅在项目支持时用（不支持 slots 用普通 `dataclass` 兼容） | §7 Python 默认选型 | 保留 | R3 要求保留 | 删除；或拆两条 |
| P13 | L87 | 复杂边界校验再用 Pydantic | §7 Python 默认选型 | 保留 | R3 要求保留 | 删除；或加「仅限项目已选型时」 |
| P14 | L87 | HTTP 客户端在项目 Python ≥3.11 且无既有选型时优先 `httpx2`（采用前核实包名与可用版本） | §7 Python 默认选型 | 删除 | 用户明确不推荐；R3 要求 `httpx2` 0 次；不换推荐别的 HTTP 库 | 换成中性句「HTTP 客户端按项目既有选型或仓库约定，不设默认推荐」；或删库名保留版本前提（不建议，仍暗示 HTTP 默认） |
| P15 | L87 | 环境与依赖管理优先 `uv` | §7 Python 默认选型 | 保留 | R3 要求保留 | 删除 |
| P16 | L87 | 「这些是默认偏好，不构成新增依赖授权；新增依赖仍按 §4」 | §7 Python 默认选型 | 保留 | R3 要求保留；授权边界 | 无合理备选（必要句） |
| P17 | L89 | 「Windows 下 Python 用 `py -3`」 | §7 平台细则 | 迁入 §7 Python | 平台细则不再放 Python 专属启动方式；具体命令移入 §7 Python | 删除（丢细节）；改成「Windows 下用对应语言启动器」 |
| P18 | L89 | 「写仓库文本显式 `newline="\n"`」（Python `open` / `write_text` 参数） | §7 平台细则 | 中立化 + 迁入 §7 Python | §7 平台改「写仓库文本统一 LF」；Python 写法移入 §7 Python；规则语义不丢 | 只删 Python 写法保留通用 LF（丢工具细节）；或保留原文（不满足 R2）；或只迁入不改平台句（平台缺通用 LF 句） |

**说明与未列入项**

- **Leader 裁定落地（3 处微调，见 §13 裁6）**：P02 门禁句采用「改动按仓库配置、项目既有检查命令与所用语言的原生工具链做静态校验（仓库未配置时按项目工具链做可用检查）。」（保留原生工具链语义）；P04 只读副本例用「各语言的依赖安装目录」；P07 时效句用「按项目声明的最低版本写（如 `engines`、`go.mod` 等，无声明按 CI）」（避免「项目声明…等项目声明」重复）。其余按推荐处置。
- L86 的「外部输入须在信任边界显式校验，不靠隐式容错」是语言无关规则，不是 Python 专属项，随 L86 原处保留。
- 非 Python 保留项（确认不误伤）：`.sh` 与「其他语言跑仓库原生工具链」（L34 同句，随 P02 泛化后 Shell / 非 Python 覆盖不丢）；`~/.agents/skills/**`、`node_modules`、`npx skills add/update`、`install_local_skill`、包管理器（L50）；`engines` / `go.mod`（L85）；§7 JS / TS / Go 条（L88，逐字保留）；平台细则的 PowerShell 5.1 `-Encoding UTF8`、非交互后台子进程隐藏窗口、交互式 CLI / TUI 保留控制台、Linux `ssh host '...'` / 引号 / `$?` / `pipefail`（L89，逐字保留）；§1–§6、§8 其余规则原样保留。
- 标「保留」项按 §13 裁7 保留并交用户后续筛选；若要删 / 优化，先由 Leader 调 R3 / R2，不由实施者自行改判据。

## 8. 最终采用文本（已按 Leader 裁定实施，见 §15）

以下为按 Leader 2026-12-28 裁定（含 3 处微调）落地的精确文本，与 `TEMPLATE-AGENTS.md` 当前内容一致（diff 见 §15）。

**导语（L3 末句）**

```text
各语言遵循仓库约定与官方文档。
```

**§3 门禁与配置（L34 全行）**

```text
- **门禁与配置**：改动按仓库配置、项目既有检查命令与所用语言的原生工具链做静态校验（仓库未配置时按项目工具链做可用检查）。格式和静态检查以仓库配置为唯一真源，无配置按官方工具默认值，外部风格指南不覆盖仓库配置。工具缺失或检查未执行时用可用检查自校验并标注强度不足；未跑成或未通过不得计为通过；只修本次引入的违规、存量只报告；新增 lint / 静态检查抑制须说明理由；不得为过门禁删改或削弱测试。
```

**§4 只读副本（L50 全行）**

```text
- **只读副本**：vendored、`@generated`/`DO NOT EDIT`、构建产物只读，改动走上游或生成器。安装器生成、管理且可经正规渠道重建的副本（如 `~/.agents/skills/**`、`node_modules`、各语言的依赖安装目录）同理：**即使获得 §4 授权也不得就地修改**；只改仓库真源，再经正规安装（如 `npx skills add/update`、`install_local_skill`、包管理器）同步；副本与真源不一致时只报差异与同步命令。
```

**§5 不可信下载 / 执行（L55 全行）**

```text
- **不可信下载/执行**：下载/解压内容放独立空目录、脚本分开；先审查再执行，语言级机制只降低注入风险、不是沙箱；执行不可信代码用容器或虚拟机，无隔离环境先问，不在宿主机直接跑。
```

**§5 弱哈希（L57 全行）**

```text
- **弱哈希**：MD5/SHA-1 不用于安全用途；非安全用途须在仓库配置显式放开并注释理由。
```

**§7 时效（L85 全行）**

```text
- **时效**：按项目声明的最低版本写（如 `engines`、`go.mod` 等，无声明按 CI）；不照抄旧写法、不用已弃用 API、不顺手改旧码。
```

**§7 Python 默认选型（L87 全行；删除 HTTP 客户端子句）**

```text
- **Python 默认选型**：无既有选型且在项目声明的最低版本支持下，优先 `pathlib`；`dataclass(slots=True)`/`TypedDict` 仅在项目支持时用（不支持 slots 参数时用普通 `dataclass` 等兼容写法），复杂边界校验再用 Pydantic；环境与依赖管理优先 `uv`。这些是默认偏好，不构成新增依赖授权；新增依赖仍按 §4。
```

**§7 平台细则（L89 全行）**

```text
- **平台细则**：PowerShell 5.1 读写无 BOM 的 UTF-8 时显式 `-Encoding UTF8`；写仓库文本统一 LF；非交互后台子进程默认隐藏窗口，交互式 CLI/TUI 保留控制台。远程 Linux 下 `ssh host '...'` 有本地与远端两层解析；命令含复杂引号、`$`、反引号、`;`、`|` 或重定向时写远端脚本（LF、无 CR）再传输执行；取 `$?` 时按实际 `pipefail` 设置判断，不一律视为假失败。
```

**新增 §2 末尾（并行需求建议条）**

```text
- **并行需求**：并行开发多个需求时，优先建议用户用独立 worktree 隔离各需求的工作区；验证 / 验收方可将同类变更合并一次审查，避免改一次验一次，或验收后被同类关联修改推翻上一轮结论。此为建议，可选，不强制。
```

**新增 §7 末（置于 `Python 默认选型` 之后、JS / TS / Go 之前；Python 平台与工具）**

```text
- **Python 平台与工具**：Windows 下用 `py -3`；写仓库文本显式 `newline="\n"`；不可信 Python 代码用 `-I`（仅降低注入风险，不是沙箱）；弱哈希检查对应 `ruff` S324。
```

## 9. R1–R7 判据映射

| 判据 | 本方案如何满足 | 验证手段 |
| --- | --- | --- |
| R1 开头不再自称主语言 / 擅长 Python：导语语言中立，「主语言 Python」等消失 | P01：L3 末句改「各语言遵循仓库约定与官方文档」，删除「主语言 Python」；全文不再自称主语言 / 擅长 Python | grep `主语言` 与 `擅长` 均 0 命中；人工读首段与 diff；QA 抽读 |
| R2 非 Python 章节不出现 Python 专属规则 / 工具 / 语法：L34 / L50 / L55 / L57 / L85 / L89 等逐项中立化或迁入 §7 Python 小节，规则语义不丢；不误伤 JS / TS / Go、PowerShell / Linux 平台等非 Python 内容；Spec 含全量清单（基线行号｜原文摘要｜位置｜处置｜理由｜备选）供用户筛选 | P02–P07、P17、P18 中立化 / 迁入；P08–P13、P15、P16 留在 §7 Python 条；P14 删除；新增 `Python 平台与工具` 收容 `-I` / `ruff S324` / `py -3` / `newline`；非 Python 章节只留通用规则，JS / TS / Go 与 PowerShell / Linux 原样；§7 清单 18 项 + 非 Python 保留核对 | 按 §7 P01–P18 逐项对照最终 diff（人工）；Python 词项 / 语法只出现在 §7 Python 条（最终 L87–L89）；`git diff` 确认 JS / TS / Go 条（L90）、平台细则非 Python 段（L91）与 §1–§6、§8 其余行不变；`validate --strict` + `tests` 自包含回归；QA 复审全量清单与落点 |
| R3 去掉 httpx2 推荐：全文 `httpx2` 0 次；其余 Python 默认选型（pathlib / slots / TypedDict / Pydantic / uv 等）与「默认偏好不构成新增依赖授权」保留；不换成推荐别的 HTTP 库（是否加中性句由提案 + 备选） | P14 删除 HTTP 客户端子句；P11–P13、P15、P16 原样保留；草案不加其他 HTTP 客户端推荐；中性句备选见 §13 裁3 | `git grep -n 'httpx2' -- TEMPLATE-AGENTS.md` 0 命中；diff 新增行不含其他 HTTP 库推荐；P11–P13、P15、P16 diff 无改动；QA 读 §7 Python 默认选型 |
| R4 并行需求规则入模板：语言中立规则——并行多需求时优先建议用户用独立 worktree 隔离；QA / 验收方可将同类变更合并一次审查，避免改一次验一次，或验收后被同类关联修改推翻上一轮结论；语义是建议 / 可选项；落点由提案论证；只入 `TEMPLATE-AGENTS.md`，角色文件不在范围 | §2 末尾新增 `并行需求` 条（最终 L24；裁定见 §13 裁4）；措辞含「优先建议」「可将」「此为建议，可选，不强制」；无 Python 专属词、无技能名；仅模板改动 | grep `worktree`、`合并一次审查`、`并行需求` 命中新条；人工读语义为建议 / 可选；`git diff --name-only` 无角色 / 技能路径；QA 审 |
| R5 自包含与校验：修改后仍满足 validate 的模板自包含（不含活跃技能名 / `output-style` / `按需读 Skill`）；`uv run --no-project scripts/validate.py --strict` → 8 技能 0 error 0 warning；`uv run --no-project tests/test_verify.py --force` 全过（skipped 慢测如实记）；不把技能名写进模板 | 本次改动文本（含 R4、Python 新条）不含 8 个活跃技能名、`按需读 Skill`、`output-style`；保留现有自包含；不改 `validate.py` / `tests` | 实施后两项命令：validate 实际输出 `合计: 8 个技能，0 个 error，0 个 warning`、exit 0；tests 实际 `Ran N tests`、OK / 通过 / 失败 / skipped 数与原因如实记；grep `按需读 Skill`、`output-style` 0 命中；慢测未跑不计通过 |
| R6 文档同步：Spec 落 `notes/designs/2026-12-28-task-7-agents-language-neutral.md`（首行状态，主写）；`notes/designs/README.md` 追加索引行；实现阶段在 `CHANGELOG.md` `## 未发布` 顶部追加一条（格式照现有条目：`- **HH:MM**` 开头、`docs:` 类型，含验证）；README / CONTRIBUTING 非必要不改，必要先写进 Spec 等 Leader 定 | 已落本 Spec（首行 `已定稿`）+ 索引行（`已定稿`）；已新增 CHANGELOG 顶部 `docs:` 条（23:24，含实际验证）；README / CONTRIBUTING 评估无对应内容，不改（§13 裁8） | 核对 Spec 首行 `已定稿`、索引行主题 / 状态 `已定稿` / 指针存在；`git diff -- CHANGELOG.md` 顶部新条含验证结果；`git diff -- README.md CONTRIBUTING.md` 为空；历史 CHANGELOG / 其它 Spec 不改 |
| R7 范围：仅 `TEMPLATE-AGENTS.md` + 上述文档；不动 `skills/**`、`scripts/**`、`tests/**`、`TEMPLATE-roles.md`、`TEMPLATE-SKILL.md`、`.gitattributes`；不改主工作区 / 全局；不 commit / push | 最终白名单：`TEMPLATE-AGENTS.md`、`CHANGELOG.md`（tracked diff）+ 本 Spec、`notes/designs/README.md`（索引行与状态）；无脚本 / 依赖 / 生成物 / 角色改动；不 commit / push | 实施前后受保护路径哈希对比不变；`git status --short`、`git diff --name-only` 仅白名单；`git log -1 --oneline` 仍 `dcf7346`；核对未写主工作区 / wt-2 / wt-4 / 全局；不 push |

**说明**：未新增、未删除任何 R 编号；R1–R7 在实施后均满足，无「无法满足」项（实际核对见 §15；QA 终验待进行）。若用户在筛选全量清单后要求调整保留项，由 Leader 先改判据再另行实施。

## 10. 验证计划与命令

**基线实测（第 1 轮改前；wt-7 干净，HEAD `dcf7346`）**

- `uv run --no-project scripts/validate.py --strict` → `合计: 8 个技能，0 个 error，0 个 warning`、`verify: 通过`、exit 0。
- `uv run --no-project tests/test_verify.py --force` → `Ran 105 tests in 21.765s`、`OK (skipped=2)`、exit 0（skipped=2 慢测；环境跳过 0；未跑 `tests/test_install.py`、未开 `CS_SLOW=1`）。
- 环境：Windows NT 10.0.26100.0（Asia/Shanghai）、PowerShell 5.1.26100.9711、uv 0.11.3、git 2.56.1.windows.2；工作区干净（`git status --short --branch` 仅分支行）。

**实施阶段门禁（已执行；第 2 轮最终实测见 §15）**

1. `uv run --no-project scripts/validate.py --strict`：期望 8 技能、0 error、0 warning、exit 0；记录实际输出。
2. `uv run --no-project tests/test_verify.py --force`：期望全过；记录 `Ran N tests`、失败数、跳过数与原因。`--force` 防早退；慢测默认 skipped，如实记，不写为通过；不跑联网 `tests/test_install.py`。
3. `git diff --check`：无输出（exit 0）；另对 `TEMPLATE-AGENTS.md` 做原始字节核对：UTF-8 无 BOM、仅 LF、末尾换行、无尾随空白、无冲突标记。
4. 自包含：`git grep -nE '按需读[[:space:]]*Skill|output-style' -- TEMPLATE-AGENTS.md` 0 命中；8 个活跃技能名由 `validate --strict` 机械验证，并在 diff 人工复核不新增技能名。
5. R1 / R3 / R4 词项：`git grep -n 'httpx2' -- TEMPLATE-AGENTS.md` 0 命中；`git grep -nE '主语言|擅长' -- TEMPLATE-AGENTS.md` 0 命中；`git grep -nE 'Python|site-packages|noqa|ruff|requires-python|py -3|newline=' -- TEMPLATE-AGENTS.md` 命中仅限 §7 Python 条（逐行核对）；`git grep -nE 'worktree|合并一次审查|并行需求' -- TEMPLATE-AGENTS.md` 命中新条且语义为建议 / 可选。
6. 逐项清单核对：按 §7 P01–P18 对照最终 diff；确认 §7 JS / TS / Go 条、L89 非 Python 段与 §1–§6、§8 其余文本未变；确认删 `httpx2` 后未新增其他 HTTP 客户端推荐。
7. 范围 / 保留：对 `skills/**`、`scripts/**`、`tests/**`、`TEMPLATE-roles.md`、`TEMPLATE-SKILL.md`、`.gitattributes`、`README.md`、`CONTRIBUTING.md` 做实施前后快照哈希对比不变；`git status --short` 与 `git diff --name-only` 仅白名单；`git log -1 --oneline` 仍 `dcf7346`；主工作区 / wt-2 / wt-4 / 全局未写。
8. 文档同步：核对本 Spec 首行与 `notes/designs/README.md` 索引行；实现阶段核对 `CHANGELOG.md` 未发布顶部新条含改动与验证结果；README / CONTRIBUTING 无 diff。
9. 失败处理：红项归因后写入交付块 Failed or skipped；环境 / 权限 / 网络失败单列，不算通过也不写成缺陷；同因连败 3 次停手质疑前提；未运行 / 未验证不得写成通过。

## 11. 失败模式、风险与回滚

**失败模式与检测**

| 失败模式 | 检测 | 缓解 |
| --- | --- | --- |
| 规则漏删 / 漏迁 / 语义丢失（validate 只管自包含） | 逐项 diff 对照 §7 清单；QA 文本复审 | 以清单为验收面，每项有处置与理由；发现漏项先补清单再改；不把 validate 绿当 R2 通过 |
| 模板自包含被破坏：新文案带入技能名 / `按需读 Skill` / `output-style` | `validate --strict` + `tests/test_verify.py` 模板用例 | 不写技能名；复用现有通用词；实施后复跑两项门禁 |
| `httpx2` 残留 / 换成别的 HTTP 库推荐 | `git grep -n 'httpx2' -- TEMPLATE-AGENTS.md`；diff 人工看 | 整句删除；不新增 HTTP 客户端推荐（如选中性句须批准） |
| 新条偏强制 / 落点冲突 | QA 读「建议 / 可选」措辞；diff 检查只改模板 | 保留「优先建议」「可将」「此为建议，可选，不强制」；落点按 §13 裁定 |
| 平台 / 格式回归：BOM、CRLF、末尾无换行、尾随空白 | 原始字节核对 + validate 行尾门禁 + `git diff --check` | 写回 UTF-8 LF、末尾换行；保留 baseline 快照 |
| 误改白名单外（skills / scripts / tests / TEMPLATE-roles / .gitattributes 等）或污染其它 worktree / 全局 | 起点 / 终点哈希对比、`git status` / `git diff` 路径、HEAD 核对 | 只写白名单；越界立即停手报告；按快照恢复自己引入的文件；禁止 `git checkout --` 整树 / `git reset --hard` |
| 基线已变 / 并发批次撞车 | 开工前 HEAD、status、哈希；若不等 `dcf7346` 或出现并发写入 | 停下报告，不自行 rebase / 合并；请 Leader 确认新基线后重读 |

**风险**

- 模板预计从 93 行增至 95 行，§7 Python 条变长；新增条若裁定为追加进现有 `Python` 条，需避免重复与超长。实际行数 / 字节以实施实测为准。
- 全局 AGENTS、已装副本、角色文件不在本任务范围，模板改动不会自动改变正在使用旧副本的项目 / agent；如需同步另授权（不在本 Spec）。
- `httpx2` 直接删除，不联网核实包版本；其余迁移文本全部来自原文，不新增外部事实或新默认库。
- 用户筛选若要求删除保留项，会改变 R3 的「其余默认选型保留」，需 Leader 调整判据；当前默认按 R3 保留。
- 本任务无产品代码 / 运行时行为变化；不改依赖、门禁、测试、CI。

**回滚**

- 实施前快照：`C:\Users\lidon\AppData\Local\Temp\task7-before-20261228-2321\`（含 `TEMPLATE-AGENTS.md`、`CHANGELOG.md`、`notes/designs/README.md`、本 Spec 前版副本及 `tracked-manifest-before.tsv`、`protected-manifest-before.tsv`、`status-before.txt`、`head-before.txt`）。
- 回滚：按快照恢复可回到实施前（第 1 轮落盘、索引 `待评审`）状态；如需回到基线 `dcf7346`，另删除本 Spec 并恢复 README 为基线内容。禁止 `git checkout -- .` / `git reset --hard` / `git clean -fd`；保留 B0–B6 基线；未 commit / push 前无数据迁移或线上回滚。若之后获授权提交，回退另行按授权，不改写历史。
- 运行时无副作用（只有测试在临时目录的夹具 / 缓存，结束清理）。

## 12. 依赖与顺序

- **前置**：Leader 评审本 Spec 并裁定 §13（已完成：2026-12-28 通过）；用户对 §7 全量清单的筛选意见留待后续（默认按 R1–R7 推荐处置）；基线 `dcf7346` 与白名单已确认。
- **依赖**：无其它批次 / 服务 / 网络 / 新依赖；wt-7 已含 B0–B6 快照；若 `TEMPLATE-AGENTS.md` 哈希、HEAD 或工作区出现并发改动，先停下重读，不带旧行号硬改。`TEMPLATE-AGENTS.md` 与 `TEMPLATE-roles.md` 无生成依赖，无需重生成；不改 `scripts/`、`tests/`、`skills/`。
- **顺序**：
  1. 第 1 轮（已完成）：DevOps 出 Spec + 索引 → Leader 评审 / 裁定（8 项全部按推荐，含 3 处微调）。
  2. 实施轮（已完成，见 §15）：快照白名单文件 → 按裁定修改 `TEMPLATE-AGENTS.md` → 更新 `CHANGELOG.md` 未发布顶部 → 复跑门禁 + 逐项人工核对 → 更新 Spec / 索引状态。
  3. QA（待 Leader 转）：按 R1–R7 与 §10 命令终验 → 用户最终确认；commit / push 另行逐次授权（push 前贴推送前状态）。
- **停手条件**：需改门禁 / 加依赖 / 不可逆；计划未批准；同因连败 3 次；同一目标 5 个修复轮未收敛；需 rebase / 冲突 → 停下报告，指名分支，不自行 rebase / 强推。

## 13. Leader 裁定（2026-12-28 评审通过，8 项）

评审结论：**通过**；必须修 0 条；建议改 3 条已并入实施（见裁6）；风险清单已知悉（模板 93→95 行、全局 / 已装副本不同步、用户筛选保留项可能调 R3）。

1. **裁1 导语（P01）**：接受推荐——L3 收尾改「各语言遵循仓库约定与官方文档。」（删「主语言 Python，其他语言」）。
2. **裁2 迁移落点（P05 / P06 / P17 / P18）**：接受推荐——§7 在 `Python 默认选型` 后、`JS / TS / Go` 前新增 `Python 平台与工具` 条，收 `py -3`、`newline="\n"`、`-I`、`ruff S324`；§5 与 §7 平台细则只留通用规则。
3. **裁3 `httpx2`（P14）**：接受推荐——删除整个 HTTP 客户端子句，不补中性句；不换推荐其他 HTTP 库。
4. **裁4 并行需求（R4）**：接受推荐——§2 末尾新增 `并行需求` 条（优先建议用户用独立 worktree 隔离；验证 / 验收方可把同类变更合并一次审查；措辞保留「建议，可选，不强制」）；只入 `TEMPLATE-AGENTS.md`，不改角色文件。
5. **裁5 平台 LF（P18）**：接受推荐——§7 平台细则改「写仓库文本统一 LF」；Python 新条保留 `newline="\n"`。
6. **裁6 措辞级（P02 / P03 / P04 / P07）**：接受推荐并按 3 条建议微调——P02 L34 用「改动按仓库配置、项目既有检查命令与所用语言的原生工具链做静态校验（仓库未配置时按项目工具链做可用检查）。」（保留原生工具链语义）；P04 用「各语言的依赖安装目录」；P07 用「按项目声明的最低版本写（如 `engines`、`go.mod` 等，无声明按 CI）；…」（避免「项目声明…等项目声明」重复）；P03 用「新增 lint / 静态检查抑制须说明理由」。
7. **裁7 保留项与用户筛选（P08–P13、P15、P16）**：接受推荐——按 R3 全部保留；全量清单交用户后续筛选；用户若要删 / 优化保留项，先由 Leader 调整 R3 / R2 再另行实施。
8. **裁8 文档同步（README / CONTRIBUTING）**：接受推荐——README / CONTRIBUTING 不改。

## 14. 未验证 / 未做（实施后）

- 未送 QA 终验、未获用户最终确认（由 Leader 转 QA；R1–R7 最终验收结论待 QA）。
- 未 commit / push；未运行联网 `tests/test_install.py`、未开 `CS_SLOW=1` 跑慢测（2 条慢测 skipped 如实记）。
- 未联网、未装依赖、未做外部核实；未同步全局 `~/.dsh/**`、已装副本、角色文件或其它 worktree。
- 未做真实模型 / 行为演练；未改 CI / 门禁 / 阈值 / 依赖；模板的运行时效果仅以文本 diff 与门禁自证，后续由 QA 审查。
- 实施记录见 §15。

## 15. 实施记录（2026-12-28 实施轮）

- **起点 / 快照**：wt-7 HEAD `dcf7346895a110d3141b01a4c745364cadfaaa7b`；实施前工作区只有第 1 轮两处文档（`M notes/designs/README.md`、`?? notes/designs/2026-12-28-task-7-agents-language-neutral.md`）。快照目录 `C:\Users\lidon\AppData\Local\Temp\task7-before-20261228-2321\`：`TEMPLATE-AGENTS.md`、`CHANGELOG.md`、`notes/designs/README.md`、本 Spec 前版副本 + `tracked-manifest-before.tsv`（85 个已跟踪文件）+ `protected-manifest-before.tsv`（82 个）+ `status-before.txt`、`head-before.txt`。
- **实际改动（白名单，均为最终状态）**：

  | 文件 | 动作 / 实测 |
  | --- | --- |
  | `TEMPLATE-AGENTS.md` | 93 → **95 行**；22,984 → **23,263 bytes**；9,116 → **9,179 UTF-16 码元**；9,093 → **9,156 Unicode 字符**；SHA-256 `33CDDA0D…5E8F52` → `0264C651C0E487CA90DFEEFA68FA0952E05FD34EA906DF2C28B2A6864CA43324`；UTF-8 无 BOM、LF、末尾换行。8 个基线行改动 + 2 条新增（§2 `并行需求` L24；§7 `Python 平台与工具` L89）；`httpx2` 已删；其余 Python 默认选型保留；JS / TS / Go（L90）与平台细则非 Python 段（L91）保留。 |
  | `CHANGELOG.md` | `## 未发布` 顶部 +1 行（23:24 `docs:` 条目，含改动 / 验证 / 未 commit 状态）；123 行 / 152,642 bytes / SHA-256 `2859C48821F7C2DD7A42EB3AAA6D43C6819D72FB6368D4F20CF6AA5C877A5B85`；UTF-8 无 BOM、LF、末尾换行。 |
  | `notes/designs/2026-12-28-task-7-agents-language-neutral.md` | 首行 `待评审` → `已定稿`；§8 同步最终文本；§13 收口 8 项裁定；补 §15 本记录；UTF-8 无 BOM、LF、末尾换行。 |
  | `notes/designs/README.md` | 同一索引行状态 `待评审` → `已定稿（Leader 2026-12-28 评审通过；含 8 项裁定）`；相对 HEAD 仍为 +1 行；28 行 / 9,664 bytes / SHA-256 `E90A7D61B310613D23FAFB01F02A6BE21CC102D9FA1BA7786B6B49170F56C8BF`。 |

- **实际 diff 统计（vs HEAD `dcf7346`）**：`git diff --stat` → `CHANGELOG.md | 1 +`、`TEMPLATE-AGENTS.md | 18 ++++++++++--------`（+10 / −8）、`notes/designs/README.md | 1 +`；合计 **3 个已跟踪文件改动、12 insertions(+)、8 deletions(-)**；另新增未跟踪 Spec 1 个。`git status --short` → `M CHANGELOG.md`、`M TEMPLATE-AGENTS.md`、`M notes/designs/README.md`、`?? notes/designs/2026-12-28-task-7-agents-language-neutral.md`；`git diff --name-only` 仅前三个；HEAD 仍 `dcf7346…`（未 commit）。
- **验证（最终状态，改动之后取得）**：
  - `uv run --no-project scripts/validate.py --strict` → `合计: 8 个技能，0 个 error，0 个 warning`、`verify: 通过`、exit 0。
  - `uv run --no-project tests/test_verify.py --force` → `Ran 105 tests`、`OK (skipped=2)`、exit 0（skipped=2 为慢测；环境跳过 0；未跑 `tests/test_install.py`，未开 `CS_SLOW=1`）。
  - `git diff --check` → 无输出、exit 0；`TEMPLATE-AGENTS.md` / `CHANGELOG.md` / `notes/designs/README.md` / 本 Spec 均 UTF-8 无 BOM、仅 LF、末尾换行。
  - R1 grep `主语言|擅长` → 0 命中（exit 1 = 无匹配）；R3 grep `httpx2` → 0 命中；R4 grep `worktree|合并一次审查|并行需求` → 命中 `TEMPLATE-AGENTS.md:24`；Python 专属词项 grep（`Python|site-packages|noqa|ruff|requires-python|py -3|newline=`）仅命中 §7 Python 条 L87–L89；`按需读 Skill|output-style` grep → 0 命中。
  - 受保护路径对比：`skills/**`、`scripts/**`、`tests/**`、`TEMPLATE-roles.md`、`TEMPLATE-SKILL.md`、`.gitattributes`、`README.md`、`CONTRIBUTING.md` 等 82 个受保护已跟踪条目与实施前快照 **82/82 一致、diffCount=0**；聚合哈希 before = after = `BEDD7183D715C0948CE20D18362018947DB8CD246E168461F50D9D11617C3619`；B0–B6 其它文件与 Spec 未改。
  - `git log -1 --oneline` 仍 `dcf7346`；无 commit / push；未改主工作区 / wt-2 / wt-4 / 全局；未联网。
- **未验证 / 未做**：见 §14（QA 终验与用户确认待做；未 commit / push；未同步全局 / 已装副本；未跑慢测 / 联网测试）。
