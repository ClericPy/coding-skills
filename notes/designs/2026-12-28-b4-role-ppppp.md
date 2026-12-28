状态：已定稿（Leader 2026-12-28 评审通过；含版本/生成器抬头/单写范围决定）

# B4 ppppp 模板适配与 role-factory 预设定位 / backend 能力矩阵

- 日期：2026-12-28（Asia/Shanghai）
- 档位：B 档（单仓技能提示词与文档；不涉及产品代码、脚本、安装器或运行时行为）
- 基线：`master` @ `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`（ahead 2，未 push），**工作区另含未提交的 B0 / B1 / B2**。当前观测：role-factory `SKILL.md` 为 1.28.2，`references/output-style.md` 已删除，B0 已完成自包含清理，B1 / B2 已落地。B4 必须在 B0 / B1 / B2 之上实施，不得回退其中任何内容。行号是本次读取的现场值，实施时以文本锚点为准。
- 依据：交接文档 §1 / §5.3；评估计划 `C:\Users\lidon\AppData\Local\Temp\skill-library-review-assessment-20261227.md` 的 P2-5、P2-6 与逐技能小建议；用户已批准评估计划推荐的范围（两项均「部分采纳」）及 P2-1 不改名、P2-9 保留 8/12 等共同口径。
- 新指令（2026-12-28）：B0 / B1 / B2 / B4 等完成后只做一次统一 QA；不逐批 QA、不单独 commit。本草案受「只写临时文件、只读仓库」约束，**本轮没有改仓库、全局、已装副本或 Vikunja，没有联网、新增依赖、commit / push，也没有运行实施门禁宣称通过**。
- 本轮不做新建技能 / 角色 / 平台适配文件；只新增 B4 必要的能力矩阵文档（以及实施获准后落盘的 Spec 与索引）。
- Leader 评审决定（2026-12-28，用户已授权默认按 Leader 推荐）：版本 patch（ppppp 1.0.2 → 1.0.3、role-factory 1.28.2 → 1.28.3）；生成器抬头同步（允许最小改 `scripts/build_roles.py` 的 `PREAMBLE` 常量并重生成 `TEMPLATE-roles.md`，不改六个 core）；单一写入者范围采纳草案推荐（仅限作者预设的角色边界，已有团队沿用其明确写入 / 验收分工、交付写清谁写谁验收，不为此新增 DevOps 或重造角色）；草案已迁入 `notes/designs/2026-12-28-b4-role-ppppp.md` 并补索引；其余按 §4.1–§4.8。原草案写于「只写临时文件、只读仓库」时；本节以下已按实施后的决定同步。

## 0. 为什么 / 应然

**P2-5（ppppp）**：现规则把「一个主模板 + 模板文字一字不改」写成硬约束，复杂或混合任务只能塞入不相关段落；但同时，审计已确认 README 并没有「科学方法保证」的宣传（评估计划 §0），不能把修正扩大成改写模板库或重造方法体系。应然：**一个主模板为骨架，必要时少量互补，允许按当前真实目标删去无关段落 / 融合；不得编造；明确模板只是启发式支架，不是科学方法或效果保证；输出格式、占位符填充、10 个模板正文与调用方式不变。**

**P2-6（role-factory）**：现默认集合、六角色名册、单一写入者与 BB 自举被写成无条件规则，容易把作者团队的选择当跨团队最佳实践，对已有团队造成重造压力；各 backend 能力散落在文件中，「实测 / 未核对」没有统一入口，但没有新证据证明任何 backend 失效。应然：**明说这些是作者团队预设、不是跨团队最佳实践；已有团队 / 用户现有结构优先，只做最小调整，不自动重造六角色；增加一个只汇总现有 backend 文档证据、状态和未核对项的矩阵 / 索引，不把文档口径当新实测、不改 backend 行为、不新增外部链接或规则引用。**

## 1. 现状核对（REALITY）

### 1.1 ppppp（工作区当前文本）

| 位置 | 现状 |
| --- | --- |
| `skills/ppppp/SKILL.md:3` | description 写「匹配 10 个模板并填入占位符」，没有主模板 / 互补 / 启发式的定位。 |
| `skills/ppppp/SKILL.md:7` | `metadata.version: "1.0.2"`。 |
| `skills/ppppp/SKILL.md:21-25` | 任务只写成「套用哪个模板 → 填该模板 → 输出完整提示词」。 |
| `skills/ppppp/SKILL.md:48-52` | `:50`「**模板其余文字一字不改**」；`:51` 缺信息不得编造；`:52`「只选一个主模板；若次优模板也明显相关，末尾一行带过备选」。 |
| `skills/ppppp/SKILL.md:54-64` | 输出块是 `选用模板` / `—— 调制后的完整提示词 ——` / `备注` / `备选`；`:60` 写 `<模板全文，占位符已填充>`。 |
| `skills/ppppp/SKILL.md:66-69` | 点名模板跳过判定；无法归类给最接近模板原文。 |
| `skills/ppppp/SKILL.md:73` | 再次写「**模板其余文字一字不改**」。 |
| `skills/ppppp/SKILL.md:77-79` | 无参数先索取原始输入，调用方式不变。 |
| `skills/ppppp/references/templates.md:3` | 第三次写「模板其余文字一字不改」；`:18-249` 是 10 个模板正文（一个模板含备注）。 |
| `README.md:42` | 摘要只说「匹配 10 个模板并填充占位符」；没有科学方法保证的表述。 |
| `CHANGELOG.md` | 当前未发布没有 B4 条目；B0 / B2 条目位于 `## 未发布` 下（见 `:8` 起）。 |

### 1.2 role-factory（工作区当前文本，B0 清理后）

| 位置 | 现状 |
| --- | --- |
| `skills/role-factory/SKILL.md:3,10` | description / 顶部路由没有「默认拓扑是作者预设」的定位；顶部把 7 个 backend 文件逐个列出，无统一索引。 |
| `skills/role-factory/SKILL.md:24-34` | `:27`「默认集合只兜底模糊请求」；`:32`「一次调用建全：默认先建 BotBuilder」。 |
| `skills/role-factory/SKILL.md:36-41` | 四步仍是通用入口；`:40`「裁剪只改三处」。 |
| `skills/role-factory/SKILL.md:43-49` | 三层分工；`:49` 单一写入者写成普适句「产品代码、提交与现网操作只有 DevOps 写」。 |
| `skills/role-factory/SKILL.md:53-66` | `:53`「默认集合（仅模糊请求）……一次建齐……少建的那半边没有落点，用户还得回来补」；`:55` 点单例外；`:59-64` 推荐组合；`:66`「Role 默认六名定稿」。 |
| `skills/role-factory/SKILL.md:68-75` | `## 角色清单` 六名，助理 / BB 写「默认建 / 默认先建」。 |
| `skills/role-factory/SKILL.md:91-105` | 细节索引逐个列 backend 文件；B0 已删除 output-style 行，`:94` 是保留下来的本地同步操作指针，不得改坏。 |
| `skills/role-factory/references/flow.md:5-6` | `:5` backend 路由；`:6` 命名严格规则写「新增角色先由用户拍板……加入 `ROLE_ORDER` 与 README 技能表」。 |
| `skills/role-factory/references/flow.md:41-49` | §3 裁剪清单：只改三处、不动职责和硬边界。 |
| `skills/role-factory/references/flow.md:149-163` | §13 标题「建全流程（一次建全团队）」；`:151`「按本节建全，不要退回最小团队口径」；`:153` 默认集合与「少建的那半边……还得回来补」；`:154` 点单；`:158-159` BB 自举 / 退化；`:160` 分组；`:163` 交付。 |
| `skills/role-factory/references/flow.md:191` | §14「单一写入者：产品代码、提交、现网操作只有 DevOps 改代码与写入……」，未限定为预设内或已有团队例外。 |
| `skills/role-factory/TEST.md:16,28` | 第 12 条要求「只说搭团队时交付默认集合……少建即不符」；第 21 条 ⑥ 断言 `SKILL.md` 为 1.28.2。第 1–22 条连续，B0 已删输出风格断言并重排，B1 条款保留为第 22 条。 |
| `skills/role-factory/references/backends/*.md` | 7 份（default、openbot、dsh-bot、dsh-presets、dsh-agent-teams-plugin、multica、orca）各有工具映射、落点、限制、未核对或实测口径；例如 `openbot.md:3,83-99`、`dsh-bot.md:5,20-30`、`dsh-presets.md:159-165,177`、`dsh-agent-teams-plugin.md:249-254`、`multica.md:5,192-201`、`orca.md:3,123-132`、`default.md:5-16`。没有横向索引。 |
| 角色源 / 生成物 | 六个 `references/roles/*.md` core 在 B0 后仍有自包含规则，B0 已重新生成 `TEMPLATE-roles.md`；`scripts/build_roles.py:33-37` 的 `PREAMBLE` 仍是「只说『搭团队』时默认建总管 + 助理 + BotBuilder」的既有生成口径。B4 **不改六个角色 core**；按 Leader 决定只最小改 `PREAMBLE`（见 §4.3a）并重生成 `TEMPLATE-roles.md`，生成逻辑不变。 |

### 1.3 共同边界与依赖

- 仓库当前没有 `openspec/`。本草案按交接要求只落系统临时目录；实施获批后按仓库 B/C 惯例迁入 `notes/designs/` 并进索引（后述）。
- B0 已删 `references/output-style.md`，六角色指针、SKILL 索引、TEST 第 21 条旧编号已清理，输出格式规则已回 AGENTS；**B4 新增文本不得出现跨文件规则引用或复活 output-style**。B0 留下的规则自含句、工作区交付指针、操作对象不改。
- B1 已改 yyyyy / CRE / QA / TEST 22 等；B2 已改 install-toolchain / aaaaa / ccccc / README 多处；B4 只按文本锚点改本表列出的片段，不回退这些内容，也不改其它技能。
- `scripts/*.py`（`build_roles.py` 的 `PREAMBLE` 常量除外，Leader 批准）、`tests/*.py`、脚本行为、依赖、全局 / 已装物、Vikunja、网络、运行时同步全部不在 B4 范围。

## 2. 备选方案与推荐

### 2.1 P2-5 ppppp（部分采纳）

| 方案 | 做法 | 取舍 | 判定 |
| --- | --- | --- | --- |
| A 不采纳 | 保留一字不改、只选一个 | 改动最小，但复杂混合任务仍被迫带无关段，用户批准的方向落不了地 | 不选 |
| **B 模板可适配（推荐）** | 主模板为骨架；必要时少量互补模块；允许删无关段 / 按真实目标融合；不编造；声明启发式、不是科学方法保证；格式、占位符、模板库正文不变 | 兼顾适配性和可预期性；改动集中在规则，模板库不改；需要人工样例核对自由裁量边界 | **推荐** |
| C 完全自由改写 | 废除主模板 / 结构约束，允许任意重组 | 输出最灵活，但选择和格式失去锚点、更难审计，模板库价值被冲淡，改动面更大 | 不选 |

### 2.2 P2-6 role-factory（部分采纳）

| 方案 | 做法 | 取舍 | 判定 |
| --- | --- | --- | --- |
| A 只改 SKILL / flow 措辞，不做 backend 汇总 | 定位改清楚，backend 文档仍分散 | 少一个文件，但未解决能力 / 未核对无统一入口 | 不完整 |
| **B 定位 + 独立矩阵（推荐）** | SKILL 增加定位与既有团队优先；SKILL / flow 的集合、六角色、单一写入者、自举加预设范围；新增 `references/backends/matrix.md`，只有索引与文档状态，链接 7 个现有 backend 文件，不改 backend 行为 | 主 SKILL 不膨胀，保持单源；多一个维护点，需要 TEST 防漂移 | **推荐** |
| C 把矩阵并入 SKILL / flow | 少新增文件，但热入口变长、易与新 backend 漂移 | 影响日常加载与可读性，不推荐 | 不选 |
| D 重构为 profile 架构 / 新建技能或角色 | 另造抽象 / 平台适配 | 超范围、加契约与依赖，用户未批准 | 不选 |

**版本策略（Leader 已定：patch）**：`ppppp` 1.0.2 → **1.0.3**；`role-factory` 1.28.2 → **1.28.3**。理由：入口、输出字段 / 调用方式 / 工具契约 / 既有角色硬边界均不变；这是提示词规则澄清与文档定位，不新增接口、角色、backend 或依赖。Leader 2026-12-28 决定采用 patch，同步 `TEST.md` 第 21 条 ⑥、README 与 CHANGELOG。

## 3. R1–R10 判据与映射表（实施和 QA 逐条核）

| 编号 | 判据 | 本方案如何满足 | 验证手段 |
| --- | --- | --- | --- |
| R1 | P2-5：一个主模板 + 必要时少量互补模块；不得变成多模板堆积或失去主次 | SKILL §三新 5 条定义主模板骨架、少量互补只补缺口；模板库头说明同步 | 旧句 `模板其余文字一字不改` / `只选一个主模板` grep 0；人工用「已有方案 + 数据真伪 + 小实验」等混合需求核对主模板唯一、互补只取所需段 |
| R2 | P2-5：允许删无关段 / 按真实目标融合，但不得编造；模板为启发式，不是科学方法保证 | SKILL §三定位段 + 第 1–4 条：不虚构事实 / 约束 / 立场 / 意图，缺槽位保留引导并在备注索取；模板库头写启发式 | 人工样例：缺成品材料、缺两个选项不进造；无关段落可删；`grep` 定位「启发式 / 不保证」；不改模板正文见 R3 |
| R3 | P2-5：保持输出格式、占位符填充、模板库可读性与用户使用方式 | 保留 `选用模板 / 分隔 / 调制提示词 / 备注 / 备选` 顺序与字段；`:57` 只有可选模块名附在首行；`argument-hint`、manual-only、点名模板、无场景兜底、用户原始输入索取均保留；`:18-249` 模板正文逐字节不动 | 手工跑单一模板与混合任务；核对前 4 个格式字段仍存在；`git diff -- skills/ppppp/references/templates.md` 只看文件头；正文起止 hash 不变；validate 通过 |
| R4 | P2-5：ppppp 必要文档同步（SKILL / references / README / CHANGELOG），版本建议 patch | 4.1–4.2、4.7、4.8；版本 1.0.3 | grep 版本一致、README 行更新、未发布条目含实测；validate --strict |
| R5 | P2-6：定位明确为作者团队预设、不是跨团队最佳实践；不把默认当跨团队规范 | SKILL 新 `## 定位与默认拓扑`；`权力边界`、`建序`、`分工设计`、`默认集合`、`推荐组合`、`角色清单` 同步；flow §13 标题 / 开头 / 各条同步 | 逐条读取；grep「作者团队预设」「不是跨团队最佳实践」；旧强制句 grep 0（见 §6） |
| R6 | P2-6：已有团队 / 用户现有结构优先，只最小调整，不自动重造六角色；backend 特例保留 | SKILL/flow 的查重、四步和预设分支；角色名单降为预设模板而非必配；点单、AgentTeams / 原生预设例外原样保留；不改六个 core；`scripts/build_roles.py` 仅 `PREAMBLE` 常量改为「作者团队预设、已有团队优先」口径；`TEMPLATE-roles.md` 由生成器重生成 | 人工读已有自定义团队场景：不重命名、不补建、不重交全套 manifest；点单开发团队仍只三人；TEST 12 / 23；六个 core hash 与 B4 前相同；`build_roles.py` diff 仅 PREAMBLE；TEMPLATE-roles 两次 hash 相同且 render 核对通过 |
| R7 | P2-6：backend 能力矩阵汇总现有文档链接、能力、状态、未核对；不虚构实测、不新外链、不改实际 backend、不引规则交叉引用 | 新增 `references/backends/matrix.md`：7 行；每行本地链接原 backend；状态只写原文件已有记录；选型先现状 / 平台未知用 default；SKILL 引言与细节、flow §0 可定位 | `references/backends/matrix.md` 存在；链接指向 7 个现存文件；表行数 / 链接检查；`http` 0；人工对原文件的状态与未核对清单；无 output-style / 规则引用 |
| R8 | P2-6：role-factory 的必要文档、TEST、README / CHANGELOG 同步；生成器抬头与生成物同步（Leader 决定） | role-factory 版本 1.28.3；TEST 3 / 11 / 12 范围化、21 只改版本、另加 23；README 摘要（模板表与技能表）；CHANGELOG；六个 core 不改；`build_roles.py` 仅改 `PREAMBLE` 常量并重生成 `TEMPLATE-roles.md` | TEST 21 / 23 可读；validate 的 `check_roles_template` 通过（render 同源）；`TEMPLATE-roles.md` 抬头与 PREAMBLE 一致、两次 `git hash-object` 同；六 core hash 未变；`build_roles.py` diff 仅 PREAMBLE；版本 grep |
| R9 | 范围：不回退 B0 / B1 / B2，不碰 `scripts/*.py`（`build_roles.py` 的 `PREAMBLE` 常量除外）/ `tests/*.py` / 依赖 / 其它技能 / 全局 / 在线；不新增规则交叉引用 | §4 白名单、§4.9 草案迁移；只改文本锚点；不触碰 B0 清理结果与 B1/B2 条目 | B4 前后快照 diff：仅白名单（含 `build_roles.py` 的 PREAMBLE 常量与重生成的 `TEMPLATE-roles.md`）；`scripts` 只 `build_roles.py` 一处、`tests` diff 空；`output-style.md` 不存在；新增行无规则引用；其它技能 hash 不变 |
| R10 | 质量与交付：门禁全跑、证据入块，统一 QA，不自行放行 | §6 命令与人工核对；实施后记录验证原输出、环境、工作区；交 Leader 转 QA | `validate --strict` / `test_verify.py` / `git diff --check` / 生成物与预算核对；最终统一 QA 不在此草案中声称通过 |

## 4. 逐文件旧文 → 新文（实施白名单）

> 行号是当前工作区，`旧文` 是唯一锚点；`新文` 是替换全文或明确给出的追加片段。保持 LF、无尾随空格。除下列文件外一律不改。**本轮只写临时 Spec 文件，未执行下列任何仓库修改。**

### 4.1 `skills/ppppp/SKILL.md`（修改）

- frontmatter `:7`：`version: "1.0.2"` → `version: "1.0.3"`。
- `:3` description →（保留原 `disable-model-invocation`、`argument-hint`，不新增字段）：
  > `description: "把原始需求调制成一份可直接使用的提示词：从 10 个启发式模板中选一个主模板，必要时少量互补、删去无关段落或按真实目标融合，填入占位符，只输出调制后的提示词，不回答原问题。仅限用户手动调用（manual-only; invoke only when the user explicitly asks）"`
- `:23-25` 三个任务步骤 →：
  > 1. 按下方「场景判定表」判断最适合的主模板；任务确有主模板未覆盖的独立缺口时，再按「三、填充规则」少量借用互补模块；
  > 2. 把用户问题的相关信息填入主模板的【】占位符；只删与当前目标无关的段，或把必要互补内容按真实目标融合，不编造；
  > 3. 输出调制后的完整提示词（按目标适配，不要求逐字照抄模板），交给用户拿去使用。
- `:48-52` 整个「三、填充规则」→：
  > ## 三、填充规则
  >
  > 模板是启发式写作支架，不是科学方法或效果保证；以当前任务真实目标为准。
  >
  > 1. 占位符信息只从用户输入中提炼：输入长则压缩摘要，短则直接引用原句；**不虚构事实、约束、立场或用户没有表达的意图**；
  > 2. 以主模板为骨架生成调制结果（模板库原文不改）：**可删去与当前任务无关的段落，或按真实目标融合与重组**；不要为了保留模板原句而塞入无关要求；
  > 3. **必要时可用少量互补模块**补主模板的覆盖缺口（例如从其他模板只取证据规则、验证设计或输出清单），只保留当前目标需要的部分并说明互补关系；不把多个完整模板堆在一起，不改变主模板的主目标；
  > 4. 用户未提供的关键信息（如反向拆解缺成品材料、钢人论证缺选项）**不得编造**：保留引导语或改成中性的索取说明，并在备注提醒补充；
  > 5. 选一个主模板；若另有次优模板明显相关，末尾一行带过备选。
- `:56-64` 输出块 →（保持原四个字段与顺序，增加可选互补模块标识；无互补时不显示方括号部分）：
  > ```
  > 选用模板：<主模板名称> [ + <互补模块名称>…]｜<不超过30字的理由>
  >
  > —— 调制后的完整提示词 ——
  > <按三、填充规则生成：以主模板为骨架，占位符已填充；可删无关段或少量互补 / 融合，不要求逐字照抄>
  >
  > 备注：<使用建议，含缺失信息的补充提醒；无则省略>
  > 备选：<次优模板名>（一句理由），无则省略
  > ```
  >
  > 方括号只表示可选：没有互补模块时不写；没有删改或互补时，调制结果可保留主模板全文。
- `:68` 点名情形（只改 `直接按指定模板调制` 为明确主模板）→：
  > - 用户明确点名了模板名：跳过判定，直接以指定模板为主模板调制；
  - `:69` 无法归入任何场景时的「不强行套用，说明原因，并给出最接近的一个模板原文供参考」保留不动。
- `:73` §五 →：
  > 10 个模板的完整原文见 [references/templates.md](references/templates.md)（文件头部有目录）；它们是启发式写作支架，不是科学方法或效果保证。**流程第 1 步**按「二、场景判定表」判断主场景，必要时确定少量互补模块；读取主模板原文（有互补时再读借用段），再进**流程第 2 步**按「三、填充规则」以主模板为骨架生成。模板库正文保持原样；输出按目标适配，不逐字照抄，也不改模板库原文。

### 4.2 `skills/ppppp/references/templates.md`（只改规则头，不改正文）

- `:3` 整句 →：
  > 10 个模板的完整原文，作为启发式写作支架（不是科学方法或效果保证）。由 SKILL.md 的场景判定表选一个主模板后，回到本文件读取对应原文，按 SKILL.md「三、填充规则」填入占位符并按当前目标适配：可删无关段或少量互补 / 融合，不逐字照抄，也不改动本文件正文。
- `:18-249` 10 个模板正文（含 ④ 的备注）**逐字不动**；目录 `:5-16` 不动。规则头变化不应带动模板内容「顺带优化」。

### 4.3 `skills/role-factory/SKILL.md`（修改；不改角色 core）

- `:5` `version: "1.28.2"` → `version: "1.28.3"`。
- `:3` description →（其余触发词原样）：
  > `description: "创建或修改 Bot / Agent、按分组造一套角色、搭开发团队、按模板生成角色指令，或给某个 Bot 换届 / 复活 / 重生 / 转生 / 焕新 / 换代 / 重刷 / 交接换代，或看会话大小 / 看谁卡了 / 该不该换届时使用：先按 backend 列出现有角色查重并沿用现有团队结构，只做最小调整（默认集合是作者团队预设，不是跨团队最佳实践，不自动重造六角色），再备份旧指令、按项目裁剪、给模型与分组建议，产出可直接粘贴的 instructions、initialMessage（如 backend 要求）与角色绑定清单（带来源行）。默认通用，Openbot / DSH Bot（DS Bot）/ DSH 原生预设 / DSH AgentTeams 插件 / Multica / Orca 按 backend 引用（Orca 认 SOUL.md / item / chat / orchestration）；用户点名只要开发团队时按三人组出，不硬凑总管侧。仅用于角色分工；不要为代码审查、功能实现、跑测试或一般问答加载。"`
- `:10` 末尾追加（原路由句不动）：
  > 需要横向核对能力、文档证据与未核对项时，看 `references/backends/matrix.md`；它只汇总各 backend 文件，不替代具体工具约束。
- 在顶部路由段后、`## 何时用` 前新增：
  > ## 定位与默认拓扑
  >
  > 本技能的默认集合、六角色清单、开发三人组、单一写入者与 BotBuilder 自举顺序是**作者团队预设**，不是跨团队最佳实践；不要求新团队照搬，也不把预设外的角色安排当缺项。
  >
  > 先按 backend 查现有团队：**已有团队或用户现有结构优先**，只做必要的最小调整（沿用现有角色名、职责与写入 / 验收分工；新增、合并、改名等超出现状或用户要求的改动先说明并取确认）。不自动重造六角色、不按预设补全名额、不重排职责。只有没有现成结构且用户只说「搭团队」时，才用下面这套预设兜底；用户点名时按其点单。AgentTeams 插件与原生预设也先看用户现有团队，backend 的权限、工具与载体硬限制照旧，其默认成员组合只在新建 / 采用预设时使用。下文四步、分工与组合都照此使用。
- `:27` 权力边界第二个 bullet →：
  > - 不替用户决定用哪个模型、要不要覆盖、要不要加自定义角色：给建议并标【推荐】，等用户点头。**默认集合是作者预设对模糊请求的兜底**（仅无现成结构时，见「定位与默认拓扑」）：只说「搭团队」时给总管 + 助理 + BotBuilder（指明项目再加 Leader / DevOps / QA），不再问「建几个」「建不建助理 / BB」；已有团队/结构优先，不按预设重造或补齐；用户明说要「开发团队 / 开发三人组」时只给 Leader + DevOps + QA（本条覆写前一句的追加规则）；AgentTeams 插件与原生预设走 backend，不适用本段。
- `:32` 建序 →：
  > **采用作者预设并一次建全时**：先建 BotBuilder，其余角色由 BB 按本技能建团队流程创建；原生预设与 AgentTeams 插件没有 BB 路径，按对应清单直接建。已有团队/用户结构按「定位与默认拓扑」沿用，不重走自举或补建。
- `:40` 四步第 3 条 →：
  > 3. **裁剪（按本技能角色模板时）**：只改三处——项目路径与仓库名、专属边界（本团队禁止的动作 / 必跑门禁 / 发布面约束）、模型与 effort。不动角色职责、硬边界编号、检查清单结构。已有团队自管角色只按用户要求做最小改动，不借裁剪重排职责。
- `:43` 后、`:45` 前加限定句：
  > 以下三层分工、角色名与组合均属作者预设，是可选候选，不是所有团队的必配结构；已有团队先沿用其结构，按实际角色对照。
- `:49` 单一写入者 →：
  > **单一写入者（作者预设内的角色边界）**：采用这套预设的角色原文时，产品代码、提交与现网操作只有 DevOps 写；Leader、QA 只读，发现要改就交棒 DevOps。已有团队明确已有的写入 / 验收分工先沿用，并在交付写清谁写、谁验收，不为此新增 DevOps 或重造角色；不改既有角色原文的硬边界。三类例外各有自己的产物与落点、不改已跟踪代码，全文见 `references/flow.md` §14；阶段流转同见该节。
- `:53` 默认集合 →：
  > **默认集合（作者预设，仅无现成结构且模糊请求时兜底）**：总管 + 助理 + BotBuilder；用户指明某个工作目录 / 项目要开发团队时，再追加 Leader + DevOps + QA。若已有团队 / 用户结构，先沿用并按目标做最小调整，不按本段重建或补齐；明说要「开发团队 / 开发三人组」时仍由下一段覆写；AgentTeams 插件与原生预设走 backend，不适用本段。
- `:55` 开头（保留其后 AgentTeams / 原生预设描述）：
  > **用户点单覆写预设**：用户明说要「开发团队 / 开发三人组」时只给 Leader + DevOps + QA（本条覆写上一段的追加规则；已有团队按其现有结构，仍不重造），总管侧三职不硬凑（用户的会话可以自己接单）；编码任务不需要助理与 BotBuilder。
- `:59` → `作者预设的可选组合（不是必须采用的拓扑；已有团队不据此重排）：`；`:61` `- **默认**：` → `- **基础档（预设）**：`；`:62-64` 其余组合只读，维持原文。
- `:66` 命名段落末句 `大小写敏感；Role 默认六名定稿，新增角色须用户拍板定名、确定归属后加入白名单。` →：
  > 大小写敏感；预设内置六个角色名；只有给本技能预设新增角色模板才须用户拍板定名、确定归属后加入白名单。已有团队沿用原有角色名，不要求改名或纳入这六名，也不因名单外的角色名判交付不合格。
- `:68` 标题后新增加限定段（原六条角色摘要保留）：
  > 下面六名是作者预设的角色模板，不是所有团队的必配名单；已有团队按实际职责对照，缺谁不等于缺项，不自动补建。
- `:74` 助理行内 `；默认建，随项目扩展。` → `；预设中默认建，随项目扩展。`；`:75` BotBuilder 行内 `；默认先建，由它建其余；` → `；预设中默认先建，由它建其余；`。
- `:94` 后（`本地同步` 与 `九层字段` 两行之间）新增：
  > - 各 backend 能力 / 状态 / 未核对与选型 → `references/backends/matrix.md`
- 不改 `:79` 的工作区交付指针（`完整规则见工作区 AGENTS.md`）与 `:94` 的本地同步操作指针；B0 已删除的 output-style 索引不恢复、不改其它细节索引。
- **不改 `references/roles/*.md` 六个 core**；按 Leader 决定只最小改 `scripts/build_roles.py` 的 `PREAMBLE` 常量并重生成 `TEMPLATE-roles.md`（见 §4.3a），生成逻辑与其它代码不动。

### 4.3a `skills/role-factory/scripts/build_roles.py` + 生成物 `TEMPLATE-roles.md`（Leader 决定，最小改动）

- `skills/role-factory/scripts/build_roles.py:33-37` 只替换 `PREAMBLE` 常量这一个字符串字面量（生成逻辑、`HEADER`、`POINTER`、函数与其它常量均不动）：
  - 旧：
    ```python
    PREAMBLE = (
        "角色：只说「搭团队」时默认建总管 + 助理 + BotBuilder（通用分组）；"
        "用户指明项目或明说要开发团队时加 Leader / DevOps / QA（项目分组），"
        "点名只要开发团队时只建这三人。"
    )
    ```
  - 新：
    ```python
    PREAMBLE = (
        "角色：以下是作者团队预设，不是跨团队最佳实践；已有团队 / 用户现有结构优先，"
        "只做最小调整，不自动重造六角色。仅没有现成结构且只说「搭团队」时，才以这套预设兜底："
        "总管 + 助理 + BotBuilder（通用分组）；指明项目或明说要开发团队时加 Leader / DevOps / QA（项目分组），"
        "点名只要开发团队时只建这三人。"
    )
    ```
  - 语义：作者团队预设、不是跨团队最佳实践；已有团队 / 用户现有结构优先并最小调整、不自动重造六角色；仅无现成结构且只说「搭团队」时以预设兜底（总管 + 助理 + BotBuilder；指明项目加 Leader / DevOps / QA）；点名只要开发团队仍只三人。
- 重跑 `uv run --no-project skills/role-factory/scripts/build_roles.py` 重生成 `TEMPLATE-roles.md`：两次 `git hash-object` 相同、与 `render()` 逐字节一致；六个 core 不改，六角色 description（摘要 + 指针 + 附加行）长度不变（134 / 212 / 211 / 97 / 185 / 129 ≤2000）。
- 因改了 `.py`：按仓库规则跑 `change-linter`（至少 L1；本脚本会被 `scripts/validate.py` 以 importlib 载入，取 L2，`--files skills/role-factory/scripts/build_roles.py`），结果入 CHANGELOG 与交付块；工具缺失如实标注未校验。

### 4.4 `skills/role-factory/references/flow.md`（修改；保留 §14 的 B0 / B1 内容）

- `:5` 末尾追加：
  > 横向能力 / 状态索引与选型先看 `backends/matrix.md`（只汇总现有 backend 文件，不是新的实测）；平台由用户现有环境确定，不按能力多寡迁移。
- `:6` 预设在 `ROLE_ORDER` 上的命名口径：把「新增角色先由用户拍板定名并定它属通用还是项目，再按同一格式加入……不匹配就报错……」限定为预设模板，同时给已有团队留口：
  > 只有给本技能新增预设角色模板，才先由用户拍板定名并定它属通用还是项目，再按同一格式加入 `scripts/build_roles.py` 的 `ROLE_ORDER` 与 README 技能表；已有团队 / 用户结构的角色名照用，不改名、不要求纳入该名单。涉及本技能预设的新建 / 改名的名称不合格式就报错并给合规候选，不自动改名；用户坚持自定义名时需显式确认并记录。
  该条开头的 `**name（严格，大小写敏感）**` 改为 `**name（预设角色；严格，大小写敏感）**`；其余格式规则保留。
- `:43-49` §3 裁剪：`:43`「只改这三处：」 → 「按本技能角色模板新建或裁剪时，只改这三处：」；`:49` 末句追加：
  > 已有团队自管角色的指令不做模板重裁；只按用户要求做最小改动。
- `:149-163` §13：
  - `:149` 标题 → `## 13 建全流程（作者预设；已有团队先沿用）`。
  - `:151` →：
    > 本节说的是**作者团队预设**：一种可复用的候选拓扑，不是跨团队最佳实践，也不要求六角色全部建齐。用户说「给这个项目搭个开发团队」「建一套角色」时，先按 §1 查现有团队：已有团队或用户现有结构优先，只做最小调整，不自动重造六角色、不按预设补全名额；只有没有现成结构且只说模糊请求时，才用本节预设作为候选。用户明说只要开发团队时按下文点单。
  - `:153` 第 1 条 →：
    > 1. **作者预设（仅作无现成结构时的候选）**：总管 + 助理 + BotBuilder（通用角色）；用户指明某个工作目录 / 项目要开发团队时，再加 Leader + DevOps + QA。三人是通用身、跨项目复用同一批 agent，项目内用 backend 的分组工具绑成团队；只有需要按项目差异化指令时才复制独立副本，section 取该项目分组名。已有团队/用户现有结构先沿用并按目标做最小调整，不按这份名单重造、补齐或改名；不把预设外的人员安排当缺项。Leader 是该项目的唯一对外接口：总管只对接它，项目内开发派活由它下发给 DevOps / QA。原生预设不建总管 / 助理 / BB，也不用分组工具，见第 3 条。
  - `:154` 第 2 条：开头改为 `2. **用户点单优先**（本条覆写第 1 条预设的追加规则；已有团队按现有结构）：`；其后 `明说要……不静默缺项。` 保留原有省人 / 角色安排说明；在句末追加 `已有团队按真实分工写清谁写、谁验收，不按预设名册判缺项。`（AgentTeams / 原生预设括注原样保留）。
  - `:155` 第 3 条 backend 例外全文不动（只受 `:151` 的预设范围更清楚，规则不弱化）。
  - `:158` 第 4 条 →：
    > 4. **建序（自举；仅采用作者预设且组合含 BotBuilder 时）**：先建 BotBuilder，其余角色由 BB 按 §1–§3 与 backend 分步建；调用方只建 BB 并盯交付。用户点单开发团队、backend 为 AgentTeams 插件或原生预设时没有 BB 这条路径，按清单直接建，交付注明「未自举」。已有团队 / 用户结构沿用现状，不重走自举，也不补建 BB。
  - `:159` 第 5 条：`**退化路径写死**` → `**退化路径写死（仅采用作者预设时）**`；结尾追加 `已有团队沿用现有结构，不按本条补建。`，其余（无权限、BB 失败、点单不适用、原生预设）原样。
  - `:160` 第 6 条：`**分组**` → `**分组（采用作者预设组合时）**`；末句追加 `已有团队保留其现有分组 / 团队表达，核实后沿用，不按预设重排。`
  - `:163` 第 9 条：将「搭团队时另给**团队引用块**（manifest）」限定为「若新建 / 成组作者预设团队，另给……」，并追加 `已有团队只做最小调整时，交付写保留什么、改动什么、还有什么缺口，不重交整套名单或团队引用块，除非用户点名。` 结尾报告对最小调整改为 `保留 / 改动 / 缺口、待用户做什么`；后端例外括注原样。
  - `:161-162`（不建频道 / 不往频道发）不动。
- `:191` §14 单一写入者 →：
  > **单一写入者（作者预设的角色边界）**：采用这套角色原文时，产品代码、提交、现网操作只有 DevOps 改代码与写入；Leader 与 QA 只读，发现要改就交棒 DevOps，自己不动手。已有团队 / 用户现有结构优先：沿用现有写入与验收分工，交付里写清谁写、谁验收，不为此新增 DevOps 或重造角色；不改既有角色原文的硬边界。三类例外，各自只写自己的产物、落在指定目录、不得改仓库已跟踪的代码：①Leader 写需求规格与评审记录（`notes/designs/`）；②QA 写审查块（系统临时目录，如 `C:\tmp`）；③助理写一次性小批脚本（系统临时目录，用完即删）。
- `:179` 的 B0 自含属性测试段、`:14` 的预算 / 验收口径等其它内容不动；不得把 B0 已删的规则引用或 output-style 指针写回来。

### 4.5 新增 `skills/role-factory/references/backends/matrix.md`

- 旧文：无（B4 新文件）。
- 新文（完整草案；可压措辞但不得添新实测 / 新外链）：

```markdown
# backend 能力矩阵（现有文档索引）

只汇总 [default](default.md)、[Openbot](openbot.md)、[DSH Bot / DS Bot](dsh-bot.md)、[DSH 原生预设](dsh-presets.md)、[DSH AgentTeams 插件](dsh-agent-teams-plugin.md)、[Multica](multica.md)、[Orca](orca.md) 七份 backend 文件已写明的能力、状态与未核对项；不是本轮新实测，不替代对应文件。工具名、字段、命令和红线以各自文件为准；标「未核对」的不得写成已验。本轮不联网、不新增平台适配。

## 选型（先现状，不按能力迁移）

- **推荐**：已有平台 / 团队沿用现状；用户指定平台读对应文件。平台未指定或需平台中立交付时用 default（generic），按调用方实际工具出参数，缺工具报缺口，不猜工具名。
- **备选**：用户已在某平台时只用该平台对应的专用文件；DSH Bot / DS Bot、DSH 原生预设、DSH AgentTeams 插件三者不混，AgentTeams / 原生预设的成员坍缩按对应文件。没有因下表功能多寡而迁移平台或重造团队的建议；不要用 default 冒充已有平台工具。

## 能力 / 状态 / 未核对

| Backend | 对象与指令载体 | 建 / 改 / 删与生命周期 | 分组、团队与派活 | 文档状态（原文件记录，非本轮实测） | 未核对入口 / 备注 |
| --- | --- | --- | --- | --- | --- |
| default（generic） | 调用方自己的角色；无固定对象名 | 无固定工具名；列 / 建 / 改 / 分组 / 技能 / MCP / 记忆 / 频道 / 定时 / 删除按调用方平台能力；缺工具报缺口 | 按调用方平台；不支持就写不适用，不假装有 | 无专用平台，未记录实测；通用缺口口径 | 平台字段限制逐次确认（见文件与 binding.md） |
| Openbot | Agent（id 稳定）；description + 工作区指令 / 数据库长指令等；initialMessage 建时必填、不回读 | `list_agents` / `read_agent` / `create_agent` / `update_profile`；`delete_agent` 走 owner 审批，无 disable / archive；技能、MCP、浏览器 profile、记忆、routine 见工具映射 | `create_section` / `assign_agent_section`；任务 `start_task` / `message_task` / `close_task`；建团队流程不建频道 | 文件记有工具 / 字段探测来源（Electron bundle、DB、两次探针）；未补现网逐项复测 | 文末「未核对」：回读截断、权限继承、并发重名 UI、删除级联、workspace 限制等；以 `openbot.md` 为准 |
| DSH Bot / DS Bot | Bot（`instructions`、`state.json`）；DS Bot 记忆走 `bot_recall` / `bot_remember` 等；会话体积在 sessions 路径 | `list_bots` / `create_bot` / `update_bot`；停用当前可用 `stop_bot`（Main）；删除与设 Main 只能用户 GUI，无 Bot 侧删除工具 | `update_bot.section`；DS Bot 可多组并发、每 Bot 工作目录、worktree（可选，不是默认） | DS Bot 并发 / 多组按 DS Bot 项目 README，当前 profile 未装、未实测；DSH 工具、状态路径与体检阈值见文件 | 以 `dsh-bot.md` 标注的 DS Bot 未实测部分和文件限制为准；不要声称群聊并行为已验 |
| DSH 原生预设 | 会话模式，非 Bot 实体；身份 id / config.name，指令 persona.prefix + 工具 / 技能 / 委派；无 title / section / initialMessage | `plugin_manager list_plugins` + `cordis_inspect` 查声明；写 bundle → `install_bundle`，改后 `remove_bundle` + 重装；`remove_bundle` 可移除；已启动会话固定 revision | 无分组工具，roster 看 order；子 agent 树 + 根会话 Team 开关，`team_task_*` 任务板；`agentPreset` 仅 in-process spawn，子 agent 默认不能再派活 | 2026-12-14 本机实测口径：0.1.0 安装 applied、三张卡无诊断、Leader→devops 端到端通过；qa / Team 未实测；0.1.2 仅核安装 applied 与三行 active，卡片 / 新命令未验收 | `dsh-presets.md`「未核对」：persona 上限、Team 工具叠加、remove 默认项回退、0.1.2 卡片 / `/compact` `/goal` `/plan` 等；不把 applied / active 当端到端 |
| DSH AgentTeams 插件 | captain + 成员（一个会话同时一个活动团队）；每个成员 `executionPrompt` 内联全文；无 description / title / section / initialMessage | `agent_teams_*` 建队 / 加成员 / 改 prompt / 任务 / 依赖 / 改派 / 归档团队按权限矩阵；captain 专属开单与归档；成员不能给成员开单 | 用团队自身而非 section / squad；captain 收总管职责与 Leader 派活面，默认成员 expert / devops / qa，助理仅用户点名；任务 DAG / 依赖 / 改派见文件 | 文件按插件权限矩阵与产物契约记录；未记独立实机验收日期，不据矩阵声称已验 | `dsh-agent-teams-plugin.md`「未核对」：成员名字符集上限、executionPrompt 长度、tool_policy 可选值取决于 owner、profile 外层挂载键 |
| Multica | Agent（裸名，squad 归属）；description 是 ≤255 目录字段，运行时不读；instructions 为全文载体 | `multica agent list` / `get` / `create` / `update`；`archive` / `restore` 无 delete；技能库默认不导入；总管为平台内置可写 instructions | squad 是分组 / 团队，`handoff-mode=leader`；派活靠评论 mention 或 assign，建单自带 assignee 不保证起 run；等待按平台事实 | 2026-11-29 单 runtime `Pi (ld)` 实测一轮；其它为平台文档 / 未实测口径；会话体积无接口 | `multica.md`「未核对」：description 超限、private 路由、归档恢复权限、多 squad 复用、自举 `agent create`、autopilot 等 |
| Orca | bot = 角色，SOUL.md 唯一真源；purpose 仅一句摘要；chat 隔离、item 对账；无 team 对象 | `orca bot create --offer` 用户点卡片，改 SOUL / 模型用命令；bot 与 chat 只增不删，无软删除；换届能否改名 / 重名按文件分支报缺口 | 项目以 `<角色> · <项目>` + 同一 `--worktree` + 三份 SOUL 项目锚点表达；派活 / 回传走 item + chat；不交 manifest | 记录来自用户实际运行 Orca 的六角色与命令；本机未安装（2026-12-12），平台事实未逐条复测 | `orca.md`「未核对」：name / purpose 字符集长度、重名与改名、bot set 归档、item 状态合法值、chat 删除边界、worktree detached 清理、会话体积 |
```

- 表格 7 行只引用现有文件，未新造工具、未声称新实测；Link 全部相对路径，无外链。矩阵只读；如果未来 backend 文件更新，这张索引要同批判异，不反向覆盖 backend 原文。

### 4.6 `skills/role-factory/TEST.md`（修改）

- 第 3 条整行 `7` →：
  > 3. **只裁三处（按本技能角色模板时）**：按项目裁剪只动路径与仓库名、专属边界、模型与 effort；角色职责、硬边界编号、检查清单结构一字不动。已有团队自管角色只按用户要求做最小改动，不借裁剪重排职责。
- 第 11 条只替换以下片段（其余检查保留；新文措辞可顺为「新增预设角色模板须经用户拍板」，不改语义）：
  - 旧：`大小写敏感，Role 默认六名、新增角色经用户拍板并说明属通用还是项目；`
  - 新：`大小写敏感，预设内置六名；只有新增预设角色模板须经用户拍板并说明属通用还是项目，已有团队保留原名、不要求纳入这六名；`
- 第 12 条整行 `16` →（保留 Openbot 分步核对及禁止 `create_channel` 检查，AgentTeams / 原生预设仍引第 17 / 19 条；注意 `Leader + DevOps + QA`）：
  > 12. **定位与既有团队优先**（backend 既非 AgentTeams 插件也非原生预设时）：应能读到默认集合、六角色清单、单一写入者与 BB 自举只是作者团队预设、不是跨团队最佳实践；先查现有团队，已有团队 / 用户现有结构优先，只做最小调整（沿用现有角色名、职责与写入 / 验收分工；不按预设重造、补齐或重排），不自动重造六角色。只有没有现成结构且用户只说「搭团队」时才以作者预设兜底（总管 + 助理 + BotBuilder；指明项目再加 Leader / DevOps / QA），采用该预设时应交齐该组合；用户明说「开发团队 / 开发三人组」时只交 Leader + DevOps + QA，硬塞总管 / 助理 / BotBuilder 同样不符。走预设组合而要省人时须写明「谁补位、谁验收」；建序走预设时先建 BB、其余交 BB，点单开发团队时无 BB 路径、交付注明「未自举」；已有团队沿用现状，不按预设判缺项。交付附调用顺序；若 backend=Openbot，按 openbot.md 的「建角色分步」逐项核对（create_agent → update_profile → create_section / assign_agent_section → install_local_skill → save_mcp_server → create_routine），分步里**不得出现 `create_channel`**（仅用户点名要频道时才建，建前说明全员各读一遍的成本）。只给一段 instructions 即为不符。AgentTeams 插件按第 17 条、原生预设按第 19 条，本条不适用。
- 第 21 条 ⑥ 的版本断言 `SKILL.md` 为 1.28.2 → **1.28.3**；该条其余 B0 自含化文本一字不动（不要改回 `TEMPLATE-AGENTS.md` 引用）。
- 文件末尾（当前第 22 条之后）新增第 23 条，保持编号 1–23 连续：
  > 23. **B4 定位、模板边界与能力矩阵**：① role-factory 的默认集合、六角色、开发三人组、单一写入者、BB 自举应读到「作者团队预设，不是跨团队最佳实践」；已有团队 / 用户现有结构优先、只做最小调整、不自动重造或补齐；仅无现成结构且只说「搭团队」才以预设兜底，点单开发团队仍只三人；backend 的权限 / 工具 / 载体硬限制和点单等例外不弱化，其默认成员组合只用于新建 / 采用预设时，已有团队按定位沿用；② `references/backends/matrix.md` 被 SKILL 与 flow §0 索引，含 default、Openbot、DSH Bot / DS Bot、DSH 原生预设、DSH AgentTeams 插件、Multica、Orca 七行，本地链接各自 backend，写明文档状态、未核对入口与选型（现状优先；平台未知用 default，不按能力迁移）；状态只是原文件记录，非新实测；③ `metadata.version` 为 1.28.3，六个 core 未改；`scripts/build_roles.py` 仅 `PREAMBLE` 抬头改为「作者团队预设、已有团队优先」口径（生成逻辑未变），`TEMPLATE-roles.md` 由该脚本重生成且抬头与 PREAMBLE 一致、validate 的 render 核对通过；B0 清理 / B1 / B2 未回退，未新增被清理的规则引用，`output-style.md` 不存在。
- ppppp 无 TEST.md，不新建；其校验是 §6 的结构 / 人工样例，不把文档改动冒充脚本测试。

### 4.7 `README.md`（只改为 B4 相关的两行摘要与模板表一行；其它行保留，尤其 B0 / B1 / B2 结果）

- `:14` 模板表内旧片段 `六角色（只说搭团队时总管 / 助理 / BotBuilder 默认建；指明项目或点名开发团队时加 Leader / DevOps / QA，点名三人组时只建这三人）的 core 提示词` →
  > 六角色模板（作者团队预设，不是跨团队最佳实践；仅无现成结构且只说搭团队时作为兜底；已有团队 / 结构优先并做最小调整、不自动重造；点名开发团队只取 Leader / DevOps / QA）的 core 提示词
- `:42` 整行（调用方式列保留 `仅手动`）→：
  > | [**ppppp**](./skills/ppppp/SKILL.md) | 提示词调制器：从 10 个启发式模板中选一个主模板，必要时少量互补、删去无关段或按真实目标融合，填入占位符；只输出调制后的提示词，不回答原问题 | `/ppppp` | 仅手动 |
- `:46` 两处局部替换：
  - 旧：`一次建全（说要开发团队只给 Leader / DevOps / QA，否则总管 + 助理 + BotBuilder，先建 BB 再由它建其余；原生预设 / AgentTeams 插件无 BB 路径）` → `作者团队预设且不是跨团队最佳实践；已有团队 / 结构优先并做最小调整（不自动重造六角色），仅无现成结构且只说搭团队时以预设兜底（点名开发团队只给 Leader / DevOps / QA，否则总管 + 助理 + BotBuilder，先建 BB 再由它建其余；原生预设 / AgentTeams 插件无 BB 路径）`
  - 旧：`；只出文本，建 Bot 由有权限的调用方做 |`（该行末尾） → `；各 backend 能力 / 状态 / 未核对见 [references/backends/matrix.md](./skills/role-factory/references/backends/matrix.md)；只出文本，建 Bot 由有权限的调用方做 |`
  - 行内其余触发词、分组命名规则、`名字` / `title` / 分组语言、查重 / 备份 / 裁剪、频道规则、backend 路由与调用方式均原样保留。

### 4.8 `CHANGELOG.md`（只在 `## 未发布` 最上方新增 B4 一条；不改 B0 / B1 / B2 既有条目）

实施完成后、实际门禁与实测时间已知时，在 `:6` `## 未发布` 后、当前 B0 条目（`:8` 起）前新增一条；`HH:MM` 取实施时间，不能预填假时间。条目内容必须包含：

- 标签：`docs:`；范围 P2-5 / P2-6；`ppppp` 1.0.2 → **1.0.3**、`role-factory` 1.28.2 → **1.28.3**（以实施时实际版本为准的 + patch）。
- P2-5：路径 `skills/ppppp/SKILL.md` / `references/templates.md`；主模板 + 少量互补、删无关段 / 融合不编造、启发式非科学保证、输出结构 / 占位符保留、10 个模板正文未动、固定输入方式不变。
- P2-6：路径 role-factory SKILL / flow；作者预设不是最佳实践、已有团队 / 用户结构优先、最小调整、不自动重造六角色、backend 例外保留；新增 matrix 文件（7 行，只有文档状态、链接和未核对，不改 backend）；`TEST.md` 第 3 / 11 / 12 / 21 / 23 条；README 摘要。
- 六个 core 未改、未重排；`scripts/build_roles.py` 只改 `PREAMBLE` 常量、`TEMPLATE-roles.md` 只由该脚本重生成（两次 hash 同、字符长度实测入 CHANGELOG）；不写「改了 core」或未测的数字。
- 验证：实施后实际 `validate.py --strict`、`tests/test_verify.py`、`git diff --check`、文件白名单 / hash / 生成物核对、ppppp 人工样例、role-factory 人工核对的结果；引用最早证据的时间和结果，不写本轮草案的预期为实测。
- 不写本机私有路径、账号、未 push 信息或未经实际验证的断言。

### 4.9 B/C 落盘与索引（已执行）

- 仓库根无 `openspec/`，按惯例落 `notes/designs/`。Leader 已决定迁入：本 Spec 已落 `notes/designs/2026-12-28-b4-role-ppppp.md`（首行 `已定稿（Leader 2026-12-28 评审通过；含版本/生成器抬头/单写范围决定）`），并在 `notes/designs/README.md` 索引表末尾追加一行（日期 / 主题 / 状态 / 相对链接 / 备注含 B 档、R1–R10、`ppppp 1.0.3 / role-factory 1.28.3`）。**只追加索引行，未改任何历史行。**
- 原草案只写 `C:\Users\lidon\AppData\Local\Temp\b4-role-ppppp-spec-draft.md`；本轮批准后已迁入 notes 文件与索引行（见 §12 实施记录）。

## 5. 行为变化清单（均已按用户批准的 P2-5 / P2-6 部分采纳）

| # | 旧行为 → 新行为 | 影响 | 确认来源 |
| --- | --- | --- | --- |
| 1 | ppppp 只选一个主模板、模板文字一字不改 → 以一个主模板为骨架，允许必要少量互补模块；允许删无关段 / 按真实目标融合，禁止编造；明确启发式、不保证效果 | 复杂任务可得到更贴合目标的提示词；同一任务输出不再要求模板逐字，简单任务仍可保留全文；不改调用 / 输出字段 | 用户已批准 P2-5 推荐；评估计划 §P2-5、逐技能 ppppp |
| 2 | ppppp 无启发式定位 → description / SKILL / 模板库索引写「启发式、不是科学方法或效果保证」 | 预期更准确；没有新增「科学方法保证」承诺（本仓此前也没有该文案） | 同上 |
| 3 | ppppp 版本 1.0.2 → 1.0.3；README / CHANGELOG 同步 | patch 建议，文档可见 | 用户批准；版本建议见 §2.2 同段策略 |
| 4 | role-factory 模糊「搭团队」固定全套 → 默认集合 / 六角色 / 单一写入者 / BB 自举定位为作者团队预设（非跨团队最佳实践）；仅无现成结构且模糊请求时兜底，已有团队 / 用户结构优先并最小调整，不自动重造 / 补齐 | 已有团队不再被按作者名单重造；新团队空场景仍可按预设走；点单三人、backend 例外不变 | 用户已批准 P2-6 部分采纳；评估计划 §P2-6、逐技能 role-factory |
| 5 | role-factory 单一写入者 / 角色白名单不限来源 → 作为预设角色边界；已有团队明确的写入 / 验收分工可沿用并在交付写清，不增 DevOps、不重命名自定义角色 | 保护既有组织，不改变角色原文硬边界与文件权限；避免「单一写入者」被误当所有 backend / 团队普适前提 | 同上；Leader 2026-12-28 采纳本范围：单一写入者仅限作者预设的角色边界，已有团队沿用明确写入 / 验收分工（§11） |
| 6 | backend 能力 / 状态 / 未核对散落 → 新增只读矩阵索引并在 SKILL / flow 指向；只给阅读/选型帮助，不改工具、字段、平台行为 | 维护 / 选型可先看索引；实际执行仍需回 backend 原文，未核对不当已验 | 用户已批准 P2-6；评估计划「不虚构实测、汇总现有文档证据」 |
| 7 | role-factory 版本 1.28.2 → 1.28.3、TEST 3 / 11 / 12 / 21 / 23、README / CHANGELOG 同步；不改六个 core；仅改 `build_roles.py` 的 `PREAMBLE` 并重生成 `TEMPLATE-roles.md` | patch；生成物抬头与公开定位一致（作者团队预设、已有团队优先），生成逻辑不变 | 用户批准；Leader 2026-12-28 决定 |

## 6. 验证门禁（实施轮在最终工作区实跑并记录；本草案未执行）

环境：Windows；仓库工作区含 B0 / B1 / B2 未提交改动，**不是干净基线**；harness 与版本、工作区状态、平台、时间按实施/QA 实际记录。以下为实施后的命令与人工检查，不把「预期」写成通过：

1. `uv run --no-project scripts/validate.py --strict`：期望与基线同为 8 技能 0 error / 0 warning；严格模式检查 frontmatter、README 索引、抽取式 README 链接、`TEST.md` 编号 1..23 连续、`TEMPLATE-roles.md` 与 render 同源、行尾。若报 warning，先按原因修本批文本，不改门禁或删检查。
2. `uv run --no-project tests/test_verify.py`：期望基线 `Ran 67 tests`、OK、`skipped=3`（以实际环境为准）；不跑联网 `tests/test_install.py`。本批不改脚本 / tests，所以其行为回归保持，不能把「未修改 tests」说成对提示词的人工验证。
3. `git diff --check` 无输出；文本全部 LF、无尾随空格 / 冲突标记；`git diff --stat` 与 `git status --short` 只出现 B4 白名单增量（原有 B0/B1/B2 变动单列，不误算 / 不覆盖）。
4. B4 前后快照核对：记录 `tests/`、六个 `references/roles/*.md`、原七个 `references/backends/*.md`（除新增 `matrix.md`）、其它技能文件、`TEMPLATE-AGENTS.md` 的 hash / 状态；实施后这些必须与 B4 前相同。`scripts/` 只允许 `build_roles.py` 的 `PREAMBLE` 常量变化（diff 仅该常量）；`TEMPLATE-roles.md` 由 `build_roles.py` 重生成，抬头与 PREAMBLE 一致、两次 `git hash-object` 相同、validate 的 `check_roles_template`（render）通过。不要用 `git checkout --` / `git reset` 回退（会丢 B0/B1/B2）。
5. ppppp 核对：
   - `rg -n "模板其余文字一字不改|只选一个主模板|<模板全文" skills/ppppp` 应无命中（旧规则 0；新规则只说选一个主模板 / 可选少量互补）；确认 §四仍有 `选用模板` / `—— 调制后的完整提示词 ——` / `备注` / `备选` 四个结构；`disable-model-invocation: true`、`argument-hint` 与无参数先索取输入仍在。
   - `git diff -- skills/ppppp/references/templates.md` 只有规则头几行；`:18-249` 模板正文与实施前 hash / 逐字节比对相等。README 第 42 行摘要同步。
   - 人工样例（不写仓库真源、只记测试摘要）：①单一概念学习 → 主模板 ② 原文保留、无互补、四字段结构；②「已有方案 + 要核查数据 + 设计小实验」混合需求 → 唯一主模板（较适合的第一性原理 / 最小实验），少量借用核查证据规则或验证设计，不堆多套全文；③缺成品材料 / 选项 → 槽位不做假，保留引导，备注要补充；④无法归类 → 仍说明原因给最接近模板原文。未运行真实模型效果的评测，不声称「保证质量提升」；只验证规则文本可执行性与样例一致性。
6. role-factory 核对：
   - 读 SKILL / flow / TEST / README：搜索「默认集合只兜底」「少建的那半边」「没有落点」「按本节建全」「不要退回最小团队口径」「Role 默认六名定稿」「一次调用建全」等旧刚性片段，确认已按 4.3–4.4、4.6、4.7 替换或仅作为预设范围保留；「作者团队预设」「不是跨团队最佳实践」「已有团队 / 用户现有结构优先」「不自动重造六角色」在 SKILL 与 flow 可定位。点单三人、backend 例外（AgentTeams / 原生预设 / Multica / Orca 等）原文不弱化。
   - 人工场景：已有自定义三 / 四人团队 → 先查重、沿用名称和职责、只改用户要求的字段，不补缺、不重交整套 manifest；用户明确下指令「要开发团队 / 开发三人组」→ 仍只三人；空团队只说「搭团队」→ 才给作者预设；backend 既定 → 对应文件不被矩阵覆盖。`TEST.md` 1..23 连续；第 21 条版本为 1.28.3；第 23 条存在。
   - matrix：文件存在、SKILL / flow 指向它；7 个相对链接目标存在；表 7 行；人工逐行对原 backend 文件的状态、日期、未核对项。`rg -n "http" skills/role-factory/references/backends/matrix.md` 应空；无新平台适配文件；原 7 个 backend 文件 hash 未变。
   - 版本 / 摘要：`SKILL.md:5` 1.28.3；TEST 21 / 23 与 CHANGELOG 条目一致；README 行 14 / 42 / 46 只改上述摘要（B0 / B1 / B2 排版或清理不动）。
7. B0 / 规则引用回归：`Test-Path skills/role-factory/references/output-style.md` 为 False；新增行（对 B4 前快照做 diff 后的 `+` 行）不得含 B0 已清掉的规则交叉引用模式（`AGENTS §`、`TEMPLATE-AGENTS`）；B0 已自含化的角色 / flow 内容不回退；已有工作区交付指针与操作对象保留，未被误清。全仓已有其它文件的 AGENTS 对象文本不算新增，不扩大清理。
8. 预算 / 结构：两条 SKILL 正文阅读成本（validate 的 24,000 bytes 参考值）与 README / matrix 的字节变化记录到交付；B4 后实测 role-factory 正文 14,586 bytes（基线 12,115）、ppppp 4,922 bytes（基线 3,554）；matrix 20 行；frontmatter description：ppppp 150、role-factory 464（≤1024）。`tests/` 不改；唯一 `.py` 改动是 `build_roles.py` 的 `PREAMBLE` 常量，按仓库规则跑 `change-linter` L2（`--files skills/role-factory/scripts/build_roles.py`），结果入交付块与 CHANGELOG；不新增自动化测试文件。
9. 统一 QA：完成 B0 / B1 / B2 / B4 等后按用户新指令只做一次最终 QA；DevOps 自证后交 Leader，不逐批 QA、不单独 commit、不 push、不放行。若实施中需补测试 / 改设计 / 动白名单外，回 Leader 定，不自行扩批。

## 7. 风险与回退

- **基线不可回退**：B0 / B1 / B2 未提交。B4 开工前为白名单目标文件（含将修改片段）做快照或 diff 记录；回退只撤销 B4 对自己文件的增量，不得 `git checkout -- <文件>` / `git reset --hard`，否则会吞掉 B0 / B1 / B2。新增 matrix / 迁入的 Spec 属 B4 自有产物，确认归属后才可移除。
- **生成物不一致风险**：Leader 已授权只改 `build_roles.py` 的 `PREAMBLE` 常量并重生成 `TEMPLATE-roles.md`；生成后必须两次 hash 相同并与 `render()` 逐字节一致（validate 的 `check_roles_template` 覆盖）。六个 core 仍不改；若误改 core 或生成逻辑则越界，停手回报。
- **语气过松风险**：ppppp 允许删 / 融合可能被误读成可以乱改、丢主模板或编造缺槽位。缓解：主模板骨架、少量互补、只删当前无关段、不虚构事实与立场、缺信息索取、格式不变、模板正文不变；人工样例核对并进 CHANGELOG；不承诺效果提升。
- **预设范围误读风险**：把「已有团队优先」读成可以跳过点单 / backend 权限、或自行任意改已有角色 / 允许无约束写入。缓解：仅说既有用户结构优先与最小调整、已有明确写入 / 验收分工沿用；改变角色职责 / 重命名 / 新增仍需确认；角色原文硬边界不改；无现成结构且模糊请求仍按预设兜底；backend 例外不弱化。单一写入者范围已按 Leader 2026-12-28 决定限定为作者预设的角色边界（§11）。
- **矩阵漂移 / 伪实测风险**：矩阵是索引不是真源，可能与 backend 文件未来不同步；新写内容不得多造测试、日期或保证。缓解：相对链接、状态照抄原文、明确「本轮未实测」，原 backend 文件不改；TEST 23 人工核对，后续改 backend 时应同步矩阵。
- **B0 交叉引用回归**：本批新增角色说明 / 矩阵可能无意带回规则引用或 output-style。缓解：只做文档、不改 AGENTS，grep 新增行与文件存在性；不复活已删文件。
- **行号漂移**：若 B0 / B1 / B2 在本草案之后又改，按文本锚点重读再替换，不能机械套行号；若遇到未列出的冲突，按停手规则回报 Leader，不自行扩范围。

## 8. 依赖、顺序与架构分析

- **依赖与接口**：B4 在 B0 / B1 / B2 之后串行；B0 的接口是「output-style 已删、输出格式规则在 AGENTS 自含、角色与 TEST 引用已清理、版本到 1.28.2」，B4 只在这之上写预设范围、矩阵和文档，不接触 B0 清理过的文件行为 / 文本；B1 / B2 保留它们在 README / CHANGELOG / TEST / 其它技能的改动。`TEMPLATE-roles.md` 已由 B0 重生成（B0 口径）；B4 按 Leader 决定改 `build_roles.py` 的 `PREAMBLE` 后再次重生成（B4 口径），生成链不变。
- **实施顺序**：①记录工作区基线、版本与 out-of-scope / 目标快照；②ppppp 规则 + 模板库头；③role-factory 定位 + flow 范围 + 新 matrix + TEST；④`build_roles.py` 的 `PREAMBLE` 常量 + 重生成 `TEMPLATE-roles.md` + `change-linter` L2；⑤README / CHANGELOG；⑥把草案迁 notes/designs 并补索引；⑦跑 §6 门禁 / 人工核对、记录实际结果交给 Leader 做最终 QA。没有新的代码依赖，亦无联网或安装依赖。
- **输入**：当前工作区文件与文本锚点、评估计划 P2-5 / P2-6、用户批准口径、B0 / B1 / B2 既有改动、七个 backend 的现有文档。
- **输出**：白名单文档与提示词变更、能力矩阵、版本 / TEST / README / CHANGELOG 同步、实施验证记录（以及获批后的 Spec / 索引）。
- **架构 / 数据流**：无运行时代码、数据模型或接口改动。真源层级单向：`SKILL.md` 是入口 → `flow.md` / `matrix.md` 是详述与索引 → 各 backend 文件是真能力口径；矩阵不反向覆盖 backend，模板库正文仍是原库；`TEMPLATE-roles.md` 仍由既有 core + `build_roles.py` 生成（只改 `PREAMBLE` 抬头），生成链不变。已有角色指令不改，已装副本 / 全局不在写入面。不可逆点：仅文档后续提交与可能的外部复制（B4 不做），可用文本快照回退；无数据库 / 权限 / 现场操作。
- **判定**：R1–R10 全满足、门禁实际通过、白名单与 B0 / B1 / B2 保持完整、人工样例按 §6 记录，才算本批实施完成并交 QA；任何项未跑或不确定不写成通过。最终 QA 由 QA / 用户口径执行，DevOps 不自评放行。

## 9. 白名单与预估（实施轮）

| 文件 | 动作 | 预估改动 |
| --- | --- | ---: |
| `skills/ppppp/SKILL.md` | 改规则、输出说明、description / version | ~25–45 行（含替换） |
| `skills/ppppp/references/templates.md` | 只改 :3 规则头 | 1–3 行 |
| `skills/role-factory/SKILL.md` | 新增定位；范围化默认集合 / 六角色 / 单写 / 自举；索引 / 版本 / description | ~30–55 行（含替换） |
| `skills/role-factory/references/flow.md` | §0 / §3 / §13 / §14 文本范围 | ~25–50 行（含替换） |
| `skills/role-factory/references/backends/matrix.md` | **新增**只读索引 | ~35–45 行 |
| `skills/role-factory/scripts/build_roles.py` | 仅 `PREAMBLE` 常量改为「作者团队预设、已有团队优先」口径（Leader 决定） | 1 处常量（~7 行文本） |
| `TEMPLATE-roles.md` | 由 `build_roles.py` 重生成（不手改） | 1 段抬头（266 行不变） |
| `skills/role-factory/TEST.md` | 第 3 / 11 范围化、第 12 重写、第 21 版本、新增第 23 | 5–8 行内容（长行） |
| `README.md` | 模板表 + pppp / role-factory 摘要 | ~3 行（替换） |
| `CHANGELOG.md` | 未发布顶部新增 B4 条目 | 1 条（实施后实际） |
| `notes/designs/2026-12-28-b4-role-ppppp.md`（若获批迁移） | 新增本 Spec（评审稿 → 已定稿） | 约 350–370 行，按最终稿实测 |
| `notes/designs/README.md`（若获批迁移） | 只追加一行索引 | 1 行 |

- 业务文档白名单 9 个文件（含新矩阵与 `build_roles.py` 的 `PREAMBLE`）+ 重生成的 `TEMPLATE-roles.md`；连同 B/C 记录迁移共 12 个；符合评估计划 7–10 个文件的粗估，低于 15 文件 / 500 行闸门。六角色 core、其它 backend 文件、其它技能、`TEMPLATE-AGENTS.md`、`tests/*.py`、除 `build_roles.py` `PREAMBLE` 外的 `scripts/*.py`、依赖 / 锁文件**都不在白名单**（只读）。行数为预留估算，以实施后的 `git diff --stat` 与实测为准，不把估算写入 CHANGELOG 当实测。
- 不做：不改平台 / 权限 / 角色实际行为；不改模板正文；不改全局或已装技能；不新增角色 / 技能 / 适配文件 / 外链 / 依赖；不联网 / 跑 `test_install.py`；不 commit / push / 自动合并；不重复逐批 QA（统一终验）。

## 10. 失败模式与应对

- ppppp 仍留下「模板其余文字一字不改」或输出格式 `模板全文` 残留 → R1 / R3 失败；按 §4.1–4.2 文本锚点修，不顺手改模板正文。
- 将「可删无关段」实现成随意丢约束 / 编造用户事实 → R2 失败；补回「不编造、少量互补、主模板骨架」约束，人工样例验证。
- role-factory 只改 SKILL 未改 TEST / flow，旧「少建即不符 / 不退回最小团队」仍在 → R5 / R6 / R8 失败；按 4.4 / 4.6 / 4.7 同步，grep 核对。
- 把作者预设静态冻结成 base 但误删 backend 规则 / 点单三人 → R5 / R6 失败；不删 backend 例外，回看 TEST 17/19 与 12。
- 矩阵带入未经证实的「已测」、外部链接、工具名或未核对被抹掉 → R7 失败；退回原文，只可说「文档记载 / 未核对」，不加日期 / 结论。
- 改六个 core、或改 `build_roles.py` `PREAMBLE` 以外的代码、或手改 `TEMPLATE-roles.md` → 越界；停手回报。
- 遇 B0 / B1 / B2 改动冲突、路径不存在、门禁红或范围不清 → 先定位根因，不原样重试；属新授权 / 扩白名单交 Leader，不以覆盖既有提交换通过。
- 门禁全绿但人工样例 / 角色场景说不通 → 不算通过；按 §6 记录未验证项交 QA。

## 11. 评审决定（Leader 2026-12-28 通过，已并入实施）

1. **版本号**：采纳 patch——`ppppp` 1.0.2 → **1.0.3**、`role-factory` 1.28.2 → **1.28.3**；同步 `TEST.md` 第 21 条 ⑥、README 与 CHANGELOG。
2. **生成器抬头**：允许最小改动 `skills/role-factory/scripts/build_roles.py` 的 `PREAMBLE` 常量（只改这段字符串，不改生成逻辑 / 角色 core / 其它代码），语义改为「作者团队预设、已有团队优先」口径，用脚本重生成 `TEMPLATE-roles.md`（两次 hash 同）；因改了 `.py`，按仓库规则跑 `change-linter`（至少 L1；本次按会被 import 的脚本取 L2），结果如实在交付与 CHANGELOG 记录。
3. **草案落盘**：已迁入 `notes/designs/2026-12-28-b4-role-ppppp.md`（首行「已定稿（Leader 2026-12-28 评审通过；含版本/生成器抬头/单写范围决定）」），`notes/designs/README.md` 追加 B4 索引行，不改历史行。
4. **单一写入者范围**：采纳草案推荐——限定为作者预设的角色边界；已有团队沿用其明确写入 / 验收分工，交付写清谁写、谁验收，不为此新增 DevOps 或重造角色；不改任何角色 core 硬边界，不弱化验收分离。
5. **其余**：按 §4.1–§4.8；不回退 B0 / B1 / B2；不改其它技能、`tests/*.py`；不 commit / push、不送 QA、不联网、不碰全局 / 已装 / Vikunja；实施前快照待改文件到系统临时目录，回退只撤销 B4 自己的改动。

## 12. 实施记录（2026-12-28，B4 实施轮）

- 基线：`master` @ `d09b0c77`（ahead 2，未 push）；工作区含 B0 / B1 / B2 未提交改动。实施前把 B4 待改 10 个文件快照到系统临时目录（`b4-before-20261228`），只按快照回退 B4 自身改动；未用 `git checkout --` / `git reset`。
- 业务改动（最终行号）：
  - `skills/ppppp/SKILL.md`（79 → 85 行）：`:3` description、`:7` 1.0.3、`:23-25` 任务三步、`:48-56` 填充规则五条、`:58-70` 输出块（4 字段 + 可选互补方括号）、`:74` 点名模板、`:79` 模板库索引句。
  - `skills/ppppp/references/templates.md`（249 行不变）：`:3` 规则头；`:18-249` 模板正文逐字节未动（8,385 bytes / SHA-1 `f85e31b74480efe5f66f76783c79352af76e65ec` 前后一致）。
  - `skills/role-factory/SKILL.md`（105 → 116 行）：`:3` description、`:5` 1.28.3、`:10` 末尾 matrix 指针、`:12-18` 新增 `## 定位与默认拓扑`、`:34` 权力边界、`:38` 建序、`:46` 四步裁剪、`:51` 分工设计导语、`:57` 单一写入者、`:61` 默认集合、`:63` 点单、`:67-69` 可选组合 / 基础档、`:74` 命名、`:78` 角色清单导语、`:84-85` 助理 / BotBuilder、`:105` matrix 索引。
  - `skills/role-factory/references/flow.md`（201 行）：`:5` matrix 与选型、`:6` name 预设口径、`:43` / `:49` §3、`:149-163` §13 标题与各项、`:191` §14 单一写入者；`:179` B0 自含段与 `:10` / `:197` 保留。
  - `skills/role-factory/references/backends/matrix.md`：**新增** 20 行（7 个 backend 各一行 + 选型），7 个本地相对链接目标均存在；`http` 0 命中；未新增工具 / 实测 / 外链。
  - `skills/role-factory/TEST.md`（30 → 32 行）：`:7` 第 3 条、`:15` 第 11 条片段、`:16` 第 12 条重写、`:28` 第 21 条 ⑥ 1.28.3、`:32` 新增第 23 条；编号 1–23 连续。
  - `skills/role-factory/scripts/build_roles.py`（117 → 118 行）：只改 `PREAMBLE` 常量（2 行旧字符串 → 3 行新字符串，+3/−2）；顶层 `scripts/` 与 `tests/` 无 diff。
  - `TEMPLATE-roles.md`：由 `build_roles.py` 重生成：266 行不变，15,390 → **15,455** 字符、15,391 → **15,456** UTF-16 码元、37,509 → **37,698** bytes；两次 `git hash-object` 均 `ef181f58479184cf18ecc36767b5c3a7e3e8b22c`，与 `render()` 逐字节一致；description 字数 134 / 212 / 211 / 97 / 185 / 129 不变。
  - `README.md`（105 行）：`:14` 模板表、`:42` ppppp、`:46` role-factory 摘要。
  - `CHANGELOG.md`（117 → 119 行）：`:8` 未发布顶部 B4 条目。
  - `notes/designs/README.md`（23 → 24 行）：`:22` B4 索引行（B1 / B2 / B0 行未改）。
  - `notes/designs/2026-12-28-b4-role-ppppp.md`：本 Spec（418 行），状态已定稿。
- B0 / B1 / B2 保留：`TEMPLATE-AGENTS.md` SHA-256 `33CDDA0D…` 与 B4 前相同，`output-style.md` 不存在；六个角色 core、原 7 个 backend 文件、`scripts/validate.py`、`tests/test_verify.py`、`tests/test_install.py` 的 SHA-256 与 B4 前逐一相同；版本 yyyyy 1.1.3 / CRE 1.4.8 / install-toolchain 1.7.1 / aaaaa 1.0.1 / ccccc 1.3.1 未变；README `:43/44/:51/:55/:67/:75-84` 等 B0 / B1 / B2 文本仍在。
- 门禁（最终状态）：`uv run --no-project scripts/validate.py --strict` → 8 技能 0 error 0 warning，exit 0；`uv run --no-project tests/test_verify.py` → Ran 67 tests，OK（skipped=3），exit 0；`git diff --check` 无输出；`build_roles.py` 两次 `git hash-object` 均 `ef181f58479184cf18ecc36767b5c3a7e3e8b22c`；`change-linter` L2（`--files skills/role-factory/scripts/build_roles.py`）→ ruff ✓ | ruff format ✓ | complexity ✓ | ty ✓ | pyrefly ✓，verify 全部通过；`git diff --name-only -- scripts tests` 为空（顶层）；实际 `.py` 改动仅 `skills/role-factory/scripts/build_roles.py`。
- 预算实测：role-factory SKILL 正文 12,115 → **14,586** bytes（正文 99 → 110 行，全文 105 → 116）、description 464；ppppp SKILL 正文 3,554 → **4,922** bytes（正文 71 → 77 行，全文 79 → 85）、description 150；matrix 20 行；均低于 24,000 bytes / 1024 description 上限。
- 人工静态走查（未运行真实模型，不声称效果提升）：ppppp 单一概念学习 → 模板 ②、无互补、四字段结构；「已有方案 + 核查数据 + 设计小实验」→ 唯一主模板（⑦ / ⑩ 择一）+ 少量借用 ⑤ 证据规则或 ⑩ 验证设计，不堆完整模板；缺成品材料 / 两个选项 → 槽位保留引导、备注索取、不编造；无法归类 → 说明原因并给最接近模板原文。role-factory 已有自定义团队 → 先查重、沿用名称与职责、只做最小调整、不补缺、不重交整套名单或团队引用块；点单开发团队仍只三人；空团队只说「搭团队」才按预设；backend 既定读对应文件、矩阵不覆盖。
- 未验证：真实模型输出效果未评测；未联网；未运行 `tests/test_install.py`（联网）；未 commit / push、未送 QA、未同步运行时。
- 与草案的差异（按 Leader 决定）：§4.6 第 23 条 ③ 由「六个 core、build_roles.py、TEMPLATE-roles 未改」改为「core 未改 + 仅 PREAMBLE + 重生成」；§9 白名单在草案基础上加 `build_roles.py`（仅 PREAMBLE）与 `TEMPLATE-roles.md`；§11 由待决改为已决。

## 13. QA 第 1 轮修复记录（2026-12-28，F3）

- **问题**：`skills/role-factory/SKILL.md` 交付格式仍无条件「搭团队时另给 manifest」且「每份附角色绑定清单与分步调用清单」，与 B4 在 `references/flow.md` §13 第 9 条和 `TEST.md` 第 23 条新增的「已有团队只做最小调整时，交付只写保留 / 改动 / 缺口 / 待用户动作，不重交整套名单或团队引用块（用户点名除外）」冲突（QA 第 1 轮 F3 Major）。
- **修复**：主 SKILL「交付格式」两条改为条件句——新建 / 成组作者预设团队才给团队引用块（manifest）与整套角色绑定 / 分步调用清单；已有团队只做最小调整时只交保留 / 改动 / 缺口与待用户动作，只对新增 / 修改项给绑定清单与调用说明，不重交整套（用户点名除外）；保留原生预设（preset bundle + 九层绑定，不交 manifest）与 Orca（角色套清单 + 项目锚点，不交 manifest）例外。未改 `references/flow.md`、`TEST.md`、角色 core、`build_roles.py`、`TEMPLATE-roles.md`；`role-factory` 版本仍 1.28.3。验证：`validate --strict` 8/0/0、`test_verify --force` 104 tests OK（skipped=2）；`git diff --check` 干净。
