状态：已定稿（Leader 2026-12-27 评审通过；采纳 W63 完整纠偏稿与 D1–D6 推荐，含行为变化批准记录）

# B0 AGENTS 自包含恢复 + W63 完整纠偏稿（取代 1.28.0 输出风格迁出）

- 日期：2026-12-27（起草 / 定稿）；实施 2026-12-28
- 档位：B 档（单仓文档 / 角色提示词 / 生成物；无产品代码、脚本或安装器行为）
- 基线：`master` @ `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`（ahead 2，未 push）；**工作区另含 B1、B2 未提交改动**（13 + 6 个已跟踪文件，及 4 个未跟踪 Spec）。本 Spec 以文本锚点定位、不按旧行号硬套。
- 依据（均在系统临时目录，只读）：`C:\Users\lidon\AppData\Local\Temp\w63-agents-review-20261227.md`（W63 / B0 评审报告，324 行）；`w63-agents-b0-crossrefs-20261227.md`（交叉引用清理清单，226 行）；`TEMPLATE-AGENTS-proposed-20261227.md`（完整纠偏成稿 93 行；不采用 minimal 稿）；`skill-library-review-assessment-20261227.md`（B0/W63 来源）。
- 用户口径：AGENTS 必须自包含单文件，技能与 AGENTS 互不引用；不再为篇幅硬压缩；运行时同步未授权未做；不联网、不改全局 / 已装副本 / DS Bot / Vikunja。
- 新指令（2026-12-28）：不再每批 QA；B0/W63 与 B2–B6 全部完成后只做一次最终 QA；中间不送 QA、不单独 commit。本 Spec 与索引本轮落盘；实现待本轮实施。
- **本 Spec 取代 1.28.0 的输出风格迁出条款**（`notes/designs/2026-12-27-template-agents-v2-output-style.md` 的方案 A / §4 输出风格迁出与指针部分，历史 Spec 不改、历史 CHANGELOG 不改）；v2 核心稿其余已确认行为保留。

## 0. 为什么 / 应然

**为什么**：1.28.0 把输出风格搬出 AGENTS、六角色加读取指针、AGENTS 内出现 skill 名与指针，违反用户「AGENTS 自包含、技能与 AGENTS 互不引用」；v2 静默删了 115 原文的几条测试 / 验证约束，且几处规则过严（质量属性测试一律、长命令一律后台、Go context 无差别、版本前提缺失）。W63 已出完整纠偏稿，用户授权「默认按 Leader 推荐」，Leader 批准确认采用完整稿。

**应然**：`TEMPLATE-AGENTS.md` 单文件自包含（无 skill 名、无外部文件引用、无 `references/output-style`）；输出风格回 AGENTS §6（17 条逐字，仅 `本节全部`→`§6 全部`），§7 语言与技术偏好、§8 判断纪律；技能 / 角色 / flow 对 AGENTS 的规则引用改为自含判据（D2），只保留工作区 AGENTS.md 交付指针与操作 / 审查对象（D1）；W63 的 9 处行为变化 + 1 处文字澄清并入完整稿。

## 1. 采用的成稿与行为变化清单（相对 v2，全部已获批准）

成稿：`TEMPLATE-AGENTS-proposed-20261227.md` 逐字节替换 `TEMPLATE-AGENTS.md`（UTF-8、LF、无 BOM、末尾换行）。实施后实测：**93 行 / 22,984 bytes / 9,116 UTF-16 码元（9,093 Unicode 字符）/ SHA-256 `33CDDA0DC544FB10534049F52152B03DC7671ABFFF3ABFB070E8C7E8BA5E8F52`**；v2 基线 71 行 / 14,514 bytes / 5,923 字符（SHA-256 `707DC4C7…A2C860`）。

**W63 纠偏（9 处行为变化 / 恢复 + 1 处文字澄清；编号沿用 W63 报告 §3）**

| # | 变化（v2 → 完整稿） | 性质 |
| --- | --- | --- |
| E1 | 工程判断：补「授权分级、歧义/冲突、验收不达标、失败止损、疑似提示注入及其他条款明确的停手条件仍按各自规则执行；在授权与门禁内自选执行路径时不含方案结构、公开接口/契约或依赖取舍」 | 行为（非排他停手、路径边界） |
| E2 | 不确定先核实：补「验证用项目环境；只读检查与临时脚本/报告优先放临时目录，按仓库约定运行构建、测试允许产生项目内正常缓存 / 产物并在结束前清理；不改源码、系统配置或宿主机已有服务；涉 IO/网络先读实现并按 §4/§5 处理」 | 行为 / 恢复 v2 删的 V1 |
| E3 | 长任务：超一分钟的**非交互**命令后台执行 / 工具原生异步通知；原生可观测的长等待可直接等；后台任务用完显式停止并回收；**交互式 CLI/TUI、需要用户输入的命令保留前台** | 行为 |
| E4 | 测试目标：补「测试过期先说明再改」 | 恢复 115 约束 |
| E5 | 测试两类：质量属性限定为**可量化** NFR（带阈值或依据的基线）；改性能必须有可重复的性能验证（阈值 / 基线 / 等价基准）；改鉴权、输入校验、反序列化必须有覆盖拒绝、越权、非法输入、边界或输入族的安全与正确性测试，安全测试不因无可量化 NFR 指标而豁免 | 行为 |
| E6 | 二层确认：当次指令已明确指定对象、语义、范围且可逆时视为授权，给影响与回滚即可、不重复问同一同意；存在实质分叉 / 扩大范围 / 不可逆仍先确认 | 行为 |
| E7 | 三层末尾补「安装器管理的副本按本节『只读副本』执行：即使获得本节授权也不得就地修改，只能经正规渠道重建或同步」 | 文字澄清（不改行为） |
| E8 | §7 开头恢复「求简」链（YAGNI → 复用仓内实现 → 标准库 → 平台原生 → 已装依赖）与「检索」按目标/工具/成本选择（AST/LSP 可用时优先，字面 / 配置 / 日志用文本检索，工具缺失退文本检索或 read） | 行为 / 恢复 V3、G |
| E9 | Python 默认选型：加「在项目声明的最低版本支持下」前提；`dataclass(slots=True)` / `TypedDict` 仅在项目支持时用（不支持 slots 用普通 dataclass 等兼容写法）；`httpx2` 采用前核实包名与可用版本 | 行为 |
| E10 | Go：`context` 仅用于需要取消、超时或请求范围的 IO / 阻塞 / 跨进程调用链并尊重取消信号；纯计算、无 IO、无取消需求的内部函数不必携带 | 行为 |

**B0 自包含恢复（相对 v2）**

| # | 变化 | 类别 |
| --- | --- | --- |
| B0-1 | `:3` 删「重复流程按需读 Skill，」：只留「机械检查交给仓库工具链」 | AGENTS→外部引用清理 |
| B0-2 | `:34` 删 `change-linter` 与「级别与命令由技能负责」：「`.py`/`.sh` 改动按仓库配置和项目既有检查命令做静态校验（仓库未配置时按项目工具链做可用检查）」；「技能或工具缺失时」→「工具缺失或检查未执行时」 | 同上 |
| B0-3 | `:50` 删「；用户说『本地同步』时按 `install-toolchain` 的「本地同步」小节执行」；保留正规安装渠道 / 工具命令名 | 删跨文件小节 |
| B0-4 | 新增 `## 6. 输出与协作` = `skills/role-factory/references/output-style.md`@d09b0c77 第 1–17 行逐字（仅 `本节全部`→`§6 全部`）；v2 §6→§7、§7→§8；`不默认同意` 只在 §8，不在 §6 重复；删除该文件 | 输出风格回迁（取代 1.28.0 迁出） |

未恢复：V4（跨模块注入句）、V5（验收节奏 / 提交格式 / 信息 / 成色）——v2 已确认移交。用户已拍板偏好（首行摘要、状态符号、12 行、HTML 选项页等 17 条）逐字保留在 §6。

## 2. D1–D6 决定（Leader 采纳 W63 推荐，已并入实施）

- **D1 边界**：清规则引用（`AGENTS §X`、`TEMPLATE-AGENTS.md` 节号 / 「按 AGENTS 规则」、AGENTS 内 skill 名 / 「按需读 Skill」/ 外部小节）；保留工作区 AGENTS.md 交付指针（`build_roles.py` POINTER、`flow.md:10`、`binding`、backends、`TEST.md` 第 11 / 18 条）与操作 / 审查对象（install-toolchain 全局同步、CRE 的 AGENTS.md 文档类型枚举、README / CONTRIBUTING 模板列名、历史 CHANGELOG / notes）。
- **D2 自含**：角色 / flow 的属性测试与测试口径按 crossrefs §3 改自含，不删关键判据；保留 B1 对 QA 等 core 的既有改法（证据门禁、dimensions 风险自适应、QA.md:14/27、extended/QA.md:3）。
- **D3 总管去重**：只留 `:37` 对外汇报加工；删 :38–:40 输出格式重复行与 :54 指针；`extended/总管.md:3` 去 output-style 短语；输出格式回 AGENTS §6 单源。
- **D4 TEST**：删第 21 条（output-style 断言）；旧 22→21（去 AGENTS 引用、版本 1.28.2、新增依赖改「按授权另行确认」）；B1 第 23 条→22（内容完整保留，仅改号）；编号 1..22 连续。
- **D5 落点**：输出风格回 `## 6. 输出与协作`；v2 §6→§7、§7→§8。
- **D6 版本与机械校验**：role-factory 1.28.1→**1.28.2**；机械校验（B0 跨引用检查 + B2 技能数 / 清单核对）另放 B3，不改 `.py`。

## 3. 范围 / 文件白名单（实施）

| 文件 | 动作 | 最终行号（实施后）与要点 |
| --- | --- | --- |
| `TEMPLATE-AGENTS.md` | 逐字节替换为完整稿 | 93 行；§1–§5 自包含；§6 输出与协作（17 条）；§7 语言与技术偏好；§8 判断纪律 |
| `skills/role-factory/references/output-style.md` | **删除** | 17 行文件不存在；内容已回迁 §6 |
| `skills/role-factory/references/roles/BotBuilder.md` | 删输出指针行 | 25 行（原 27） |
| `skills/role-factory/references/roles/DevOps.md` | 删指针；:36/:37 自含 | 46 行；`:36` 测试两类自含、`:37` 属性测试自含 |
| `skills/role-factory/references/roles/Leader.md` | 删指针；:7/:60 自含 | 63 行；`:7` 属性测试判据要点、`:60` 六问第 6 问要点 |
| `skills/role-factory/references/roles/QA.md` | 删指针；:12/:35 自含；保留 B1 的 :14/:27 更正 | 49 行；`:12` 属性测试复核要点（有界 / 种子 / 收敛 / 常驻回归）、`:35` 两类测试分开判 |
| `skills/role-factory/references/roles/助理.md` | 删输出指针行 | 25 行 |
| `skills/role-factory/references/roles/总管.md` | 删 :38–:40 与 :54；:31 授权自含 | 49 行；`:31` 高风险动作自含（破坏性 / 仓库外 / 全局目录须先取得明确授权，可逆改契约先记账）；`:37` 对外汇报加工保留 |
| `skills/role-factory/references/roles/extended/总管.md` | 去 output-style 短语 | 5 行；`:3` 只留 ①–⑦ 检查清单，⑦ 不原样转发保留 |
| `skills/role-factory/references/flow.md` | :179 自含 | 201 行；`:179` 补属性测试自含要点，`:10` / `:197` 工作区指针与同步操作对象保留 |
| `skills/code-review-expert/references/prompt-failure-modes.md` | 只改 :78/:151/:212/:286/:377 五处自含；B1 改的 :38/:39/:44/:232/:236/:302/:306/:312/:401 保留不动 | 401 行不变；`:118` 的 AGENTS.md 文档类型举例保留 |
| `README.md` | `:67`「与 change-linter 联动」→「自带可执行检查口径，不依赖外部技能」 | 105 行；B1 `:43/44`、B2 `:34/:51/:55/:75-84` 保留 |
| `skills/role-factory/SKILL.md` | 删 output-style 索引行（原 :95）；版本 1.28.2 | 105 行；`:5` 1.28.2；`:94` 本地同步保留（操作对象） |
| `skills/role-factory/TEST.md` | 删第 21 条、重排 1..22、旧 22 自含 + 版本 1.28.2、B1 条保留 | 30 行；编号 1–22；`:28` 属性测试、`:30` B1 条（原 23） |
| `TEMPLATE-roles.md` | 仅由 `build_roles.py` 重生成 | 266 行，15,391 UTF-16 码元 / 37,509 bytes（`render()` 同源；两次 `git hash-object` 同为 `92df2613a2d8aa102d34c89e68085baecb6fc439`） |
| `CHANGELOG.md` | 未发布顶部新增 B0 条目（改动、实测、验证、未改项） | 117 行（基线 113 + B1 / B2 / B0 三条） |
| `notes/designs/README.md` | B1 / B2 备注改「已实施，待统一最终 QA」；追加 B0 索引行 | 行数见下 |
| `notes/designs/2026-12-27-b0-agents-selfcontained.md` | 新建本 Spec（未跟踪） | 本文件 |

**不改**：`scripts/*.py`、`tests/*.py`（含 `tests/test_verify.py:568` 注释，B0 不做）、`TEMPLATE-AGENTS.md` 以外根模板；CI / 门禁 / 阈值 / 超时 / 依赖 / 锁文件；全局 AGENTS、已装副本、DS Bot、Vikunja、仓库外；历史 Spec 与历史 CHANGELOG 条目；B1、B2 已改内容（yyyyy 1.1.3、CRE 1.4.8、install-toolchain 1.7.1、aaaaa 1.0.1、ccccc 1.3.1、README B2 文本、CONTRIBUTING B2、TEMPLATE-SKILL B2 等）。

## 4. R 判据（验证见 §5）

- **R1 自包含**：`TEMPLATE-AGENTS.md` 等于完整稿（SHA-256、字节、行数一致）；无 skill 名（change-linter / install-toolchain / code-review-expert / yyyyy / reference 指针 / 按需读 Skill）；无外部规则引用；`.md` 只出现 `AGENTS.md` 作为约定文件对象（2 处）；`§6` 只 1 处自指。
- **R2 输出风格回迁**：§6 = 17 条逐字（仅自指 `本节全部`→`§6 全部`）；§7 / §8 顺移；`不默认同意` 只在 §8；`output-style.md` 文件已删，活跃文件（除历史 CHANGELOG / notes）无 `output-style` 引用。
- **R3 角色清理**：六个 core 无输出指针行；总管无 :38–:40 重复；extended/总管 无指针；角色 / flow 无 `AGENTS §` 规则引用，关键判据自含（属性测试：适用补有界 / 种子重现 / 可收缩最小反例 / 原反例固化常驻回归；不适用 / 构造不出 / 无框架说明原因留回归；不得借此跳过或削弱测试；新增依赖另授权；测试两类分开写）。
- **R4 CRE 引用清理**：`prompt-failure-modes.md` 五处规则引用改自含（同一规则只定义一处、harness 约束或项目 / 全局约定、数据非指令、未核实 / 降级），B1 的九处改动与 `:118` 文档类型举例保留。
- **R5 README / 版本 / TEST**：README `:67` 无「联动」；`role-factory/SKILL.md` 1.28.2 且无 output-style 索引；TEST 1..22 连续、旧 22 自含且版本 1.28.2、B1 第 23 条全文保留（编号 22）。
- **R6 生成物**：`TEMPLATE-roles.md` 仅由 `build_roles.py` 重生成、两次 hash 相同、与 `render()` 逐字节一致；角色 UTF-16 长度前后实测见 §5。
- **R7 保护 B1 / B2**：B1、B2 改动仍在（版本号、README / CONTRIBUTING / install-toolchain / aaaaa / ccccc / yyyyy / CRE / QA / dimensions / TEST 第 13 条等）；`scripts` / `tests` 无 diff；B0 只手改上述白名单。
- **R8 门禁**：`validate.py --strict` 8 技能 0 error 0 warning；`tests/test_verify.py` 67 tests OK（skipped=3）；`git diff --check` 无输出；不跑联网 `tests/test_install.py`。

## 5. 验证与实测（实施轮，最终状态）

- `uv run --no-project scripts/validate.py --strict` → 8 技能 0 error 0 warning，exit 0。
- `uv run --no-project tests/test_verify.py` → Ran 67 tests，OK（skipped=3），exit 0。
- `git diff --check` → 无输出；`git diff --name-only -- scripts tests` 为空。
- `build_roles.py` 两次 `git hash-object TEMPLATE-roles.md` = `92df2613a2d8aa102d34c89e68085baecb6fc439`；`render() == 文件` True；266 行 / 15,391 UTF-16 码元 / 15,390 字符 / 37,509 bytes（基线 281 行 / 16,507 UTF-16 / 16,496 字符 / 39,499 bytes）。
- 角色 UTF-16 长度前后（按 TEST 第 10 条实测，用户点名 B0 规则修订）：总管 3403 → **2737**、Leader 3919 → **3874**、DevOps 2577 → **2555**、QA 3924 → **3825**、助理 1187 → **1045**、BotBuilder 1227 → **1085**、extended/总管 183 → **139**、extended/QA 345 → 345（不变）；description 长度仍 134 / 212 / 211 / 97 / 185 / 129（≤2000）。
- `TEMPLATE-AGENTS.md`：93 行 / 22,984 bytes / 9,116 UTF-16 码元（9,093 Unicode 码点）/ SHA-256 `33CDDA0DC544FB10534049F52152B03DC7671ABFFF3ABFB070E8C7E8BA5E8F52`；UTF-8 无 BOM、LF、末尾换行。
- grep：`TEMPLATE-AGENTS.md` 无 skill 名 / 外部规则引用（`§7` 为 0、`§6` 仅 1 处自指）；活跃文件（排除历史 CHANGELOG / notes）无 `AGENTS §` 规则引用（保留项：工作区 AGENTS.md 交付指针、install-toolchain 的同步操作对象、CRE 的文档类型枚举、README / CONTRIBUTING 模板列名）；`output-style` 0 命中且文件不存在；`README.md:67` 无「联动」；TEST 1..22 连续；版本 yyyyy 1.1.3 / CRE 1.4.8 / install-toolchain 1.7.1 / role-factory 1.28.2 / aaaaa 1.0.1 / ccccc 1.3.1；B1 / B2 既有文本仍在。

## 6. 风险与回退

- **回退不得丢 B1 / B2**：实施前把 B0 待改文件快照到系统临时目录（`b0-before-20261228`）；回退只按快照恢复 B0 前状态（含 B1 + B2），禁止 `git checkout` / `git reset --hard` 整文件；`output-style.md` 可按快照或 `git show d09b0c77:skills/role-factory/references/output-style.md` 恢复。
- **行为变化**：完整稿 9 处行为变化 + 1 处文字澄清已获用户 / Leader 批准（本 Spec 记录）；不得称作无损压缩（22,984 B 大于 v2 14,514 B，篇幅可接受是用户已拍板口径）。
- **跨 backend**：D2 让角色 / flow 自含测试与属性测试口径；D3 后不加载全局 AGENTS 的 backend 总管不再持首行 / 状态 / 长度格式（只留加工职责）——是 Leader 采纳的代价，另案可议。
- **D6 检查未加**：B0 跨引用机械检查与 B2 技能数 / 清单核对一并放 B3（改 scripts / tests 过 change-linter）。
- **未核实**：未联网，`httpx2` 包名 / 可用版本、`dataclass(slots=True)` 最低版本仅按成稿口径（「采用前核实」「项目支持时用」）；未做真实模型演练；运行时未同步（另需授权）。

## 7. 未决 / 待办（不阻塞本轮）

- B3：机械校验（TEMPLATE-AGENTS 无 skill 名 / 无规则引用模式 + 技能数 / 清单核对），与 B3 其它条目一起做，需过 change-linter。
- 若用户希望所有 backend（含不加载全局 AGENTS 的）总管角色自带输出格式，需要另批（复制 17 条到角色或 backend 注入），不在 B0。
- 运行时同步（全局 AGENTS 真源、已装技能副本、Bot 角色指令）未授权未做；统一最终 QA 后才谈 commit，push 另行授权。

## 8. Review 要求 → 落点

| 要求 | 落点 |
| --- | --- |
| 基线 / 为什么 / 依据 | 头部与 §0–§1 |
| 采用成稿与行为变化清单 | §1 |
| D1–D6 决定 | §2 |
| 范围白名单 / 逐文件落点 | §3 |
| R 判据与验证 | §4、§5 |
| 风险 / 回退 / 未决 | §6、§7 |
