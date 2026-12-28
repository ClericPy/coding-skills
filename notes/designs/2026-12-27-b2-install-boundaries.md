状态：已定稿（Leader 2026-12-27 审批通过，决定已并入）

# B2 安装 / 跨 Harness / 数据边界（P1-1 / P1-2 / P2-2 / P2-11 / aaaaa / ccccc）

- 日期：2026-12-27（起草跨 12-28 00:17）
- 档位：B 档（单仓文档 / 技能提示词；无产品代码、脚本或安装器行为变更）
- 基线：`master` @ `d09b0c77afa872e8c6f6518ddbc74fa7339d7d99`（ahead 2，未 push）；**工作区另含未提交的 B1 改动**（13 个已跟踪文件 + 3 个未跟踪 Spec）。本 Spec 的行号以该工作区为准（B1 已改 README:43/44 等）。
- 依据：交接文档 §1 / §5.3；评估计划 `C:\Users\lidon\AppData\Local\Temp\skill-library-review-assessment-20261227.md`（P1-1 / P1-2 / P2-2 / P2-11 与逐技能 aaaaa / ccccc 小建议）；用户已批准「按推荐全弄完」及 4 项确认（P2-9 保留 8/12、P2-3 无费用 Evals 后续、P1-3 不自动归档、P2-1 不改名）与 P1-1 先文档分层、不改适配文件。
- 新指令（2026-12-28）：不再每批 QA；B0/W63 与 B2–B6 全部做完后只做一次最终 QA；中间不送 QA、不单独 commit。起草轮只写本 Spec 与 `notes/designs/README.md` 索引行；评审通过后按 §2 实施（见 §9 实施记录）；B1 改动保留，不回退。

## 0. 为什么 / 应然

**为什么**：技能里用了 Claude Code 扩展字段，README / CONTRIBUTING 未分层说明，用户可能误以为所有 harness 都会阻止自动触发；install-toolchain 第 1 步默认跑全局 `npx skills update -g`，会顺带改全局已装物；技能数和清单两处漂移；安装 / 配置修改 / 数据外发（`--autoConnect`、Repomix 打包、codegraph 写配置）缺少统一前置确认；aaaaa 的澄清提问条数写死、未声明「只生成提示词、不代发」；ccccc 提交前未要求展示暂存差异。

**应然**：规则仍留在各自真源，不搬进 AGENTS（AGENTS 自包含、技能不反向引 AGENTS）；跨 Harness 只做文档分层；install-toolchain 三个升级动作分开、各自确认，安装前有统一计划卡；数字与清单与 README 技能表一致；aaaaa / ccccc 只补缺口、不动既有授权与红白线。

## 1. 现状核对（REALITY，工作区当前行号）

| 项 | 现状（当前 file:line） |
| --- | --- |
| P1-1 跨 Harness 扩展字段 | `CONTRIBUTING.md:6` 把 `disable-model-invocation` / `argument-hint` 称「Claude Code 扩展字段」；`:41` 写 `true` = 仅手动调用、`false`/省略 = 还会被模型自动触发，未限定 harness；`:44` 写其他 harness「忽略，无害」；`:50-54` 调用方式与判断依据未限定 harness；`:106` 称「主流 harness 普遍接受扩展字段」；`README.md:3,28,34` 宣称支持多 harness；`:49` 调用方式图例把 `disable-model-invocation` 等同「仅手动 / 点名唤醒」；`TEMPLATE-SKILL.md:4-5` 只写启用 / 删除注释，未说明是 Claude Code 扩展；技能侧：`aaaaa:4`、`ppppp:4`、`install-toolchain:4` 为 `true`，`ccccc:4`、`change-linter:4`、`code-review-expert:4`、`yyyyy:4` 为 `false`，`role-factory` 省略；`aaaaa:5`、`ppppp:5` 用 `argument-hint` |
| P1-2 默认全局更新 | `skills/install-toolchain/SKILL.md:56-63` 第 1 步标题「先更新 skills CLI 到最新」，`:62` 默认 `npx skills update -g`；`:266-268` 第 8 步升级代码块默认整表 `npx skills update -g -y`；`README.md:34` 英文「refresh with `npx skills update -g -y`」、`:72` 默认整表升级；`:76` 只讲 `add` 回退；install-toolchain `:259-260` 已说明 update 只认技能名 / 只对已装生效、失败可重跑 add；`:278` 本地同步按技能名 update；`:312` 第三方安装前须确认；HTTP/CLI 条目另有 npm/brew/cargo 安装与 anysearch key 流程（`:144-184`） |
| P2-2 数量 / 清单 | `README.md:53` 写「除本仓库 7 个技能外」；`:80`「其余 7 个技能不依赖这些工具」（8 总 − change-linter = 7，**核对后不是漂移**）；`skills/install-toolchain/SKILL.md:257` 写「含 7 个技能」且漏 `aaaaa`；README 技能表 `:40-47` 实际 8 个（aaaaa / ccccc / ppppp / yyyyy / code-review-expert / change-linter / role-factory / install-toolchain）；另发现在 `CONTRIBUTING.md:70`：`prompt-failure-modes.md` 标「394 行」，实测 401 行；`:72`「verify.py 约 1400 行」为近似值，实测 1280 行 |
| P2-11 安装前计划 / 数据风险 | install-toolchain 无统一计划卡：`:37` 只要求先问绑定哪些 agent；`:56` 默认全局 update；`:82-107` Repomix 写 MCP 配置但未要求先排除敏感 / 大文件；`:114-138` 已说明 `--autoConnect` 复用登录态 / Cookie / 已开标签页，且 `:135` 装好默认不启用，但没有「单独确认数据边界」动作；`:212` `codegraph install` 自动往各 agent 写 MCP 配置；`:144-160` anysearch key 已有环境变量优先 / 明文回退 / 密钥告知；`README.md:24,58` 的 `-y` 与安装命令会让用户以为无需确认 |
| aaaaa 小建议 | `skills/aaaaa/SKILL.md:51`「先出 3–7 条澄清问题」无适用范围；`:88-93` 只有脱敏与质量清单，未写「只生成可复制提示词、不自动调用外部服务；脱敏不等于已获准外发」；`references/脱敏与质量清单.md:17` 已写「本技能不代发、不写入文件、不回显」；`:4` 为 `true`（仅手动） |
| ccccc 小建议 | `skills/ccccc/SKILL.md:26` 规则 6「提交前检查暂存内容，发现密钥等敏感信息或明显无关文件时停下询问」，未要求展示 `git diff --cached` / 区分暂存与未暂存；`:3` 点名口径、`:4` `false`、`:22` ID 复用、`:27` 500 行、`:28` 粒度规则保持 |
| 模板 / 版本 | `skills/install-toolchain/SKILL.md:7` `1.7.0`（324 行，正文 22,599 bytes，`validate.py:61-63` 的 BODY_MAX_BYTES=24,000 参考上限，余额 1,401 bytes）；`skills/aaaaa/SKILL.md:7` `1.0.0`（95 行）；`skills/ccccc/SKILL.md:6` `1.3.0`（53 行） |

## 2. R1–R8 判据与改法

### R1 — P1-1 跨 Harness 扩展字段文档分层（不改适配文件）

**判据**：CONTRIBUTING（及按需 README / TEMPLATE-SKILL）写清三层：开放标准 Portable Core（`name` / `description` / `license` / `compatibility` / `metadata` / `allowed-tools`）、Claude Code 扩展（`disable-model-invocation` / `argument-hint`）、harness-specific 薄适配（不在本仓默认范围）；明确其它 harness **不保证**识别扩展字段、可能忽略 `disable-model-invocation` 而自动触发，也可能不显示 `argument-hint`；高危动作（提交、安装、写全局配置等）依赖真实用户确认 / 权限 / 门禁，**不把 description 或扩展字段当安全边界**；不给任何 harness 打「支持 / 已验证」包票；不新增 `agents/openai.yaml` 或任何适配文件。

**落点（旧文→新文）**：
- `CONTRIBUTING.md:35`「frontmatter 字段」表前或表后新增一小节「可移植性分层（Portable Core / Claude Code 扩展 / harness-specific）」，3 行表 + 2 句边界（约 +10 行）。
- `CONTRIBUTING.md:41` 的 `disable-model-invocation` 行：说明是 Claude Code 扩展，`true` / `false` 语义只在 Claude Code 保证；其它 harness 可能忽略（见上节）。
- `CONTRIBUTING.md:44` 的 `argument-hint` 行：「其他 harness 忽略，无害」→「其他 harness 不保证识别（可能忽略）」。
- `CONTRIBUTING.md:50-54` 调用方式段末补一句：这些字段的保证范围是 Claude Code；其它 harness 若不识别，仍可能自动触发；高危动作必须在技能正文 / 角色层有真实确认或权限门禁，不能靠 description。
- `CONTRIBUTING.md:106`「主流 harness 普遍接受扩展字段」→ 限定为「本仓的判断，不代表各 harness 识别其语义」；六字段告警才算真问题的口径保留。
- `README.md:49` 图例后补一句：仅手动 / 点名唤醒的字段语义属 Claude Code 扩展，其它 harness 不保证阻止自动触发；高危动作以实际用户确认与权限为准。`:43/44` B1 行不动。
- `README.md:3,28` 的「面向 Claude Code 等」保留；`:28` 的 `<agent>` 取值仍指 `npx skills add --help`，不新增 harness 支持声明。
- `TEMPLATE-SKILL.md:4-5` 注释补「`disable-model-invocation` 是 Claude Code 扩展字段，其它 harness 可能忽略；不保证阻止自动触发」。

### R2 — P1-2 全局更新拆三个动作、默认不做全局 update

**判据**：install-toolchain 把「刷新 skills CLI」「升级指定技能」「升级全部已安装」分成三个动作；第 1 步不再默认执行 `npx skills update -g`；每个动作先展示包名 / 版本 / 范围 / 回滚并等用户逐项确认；指定技能升级默认走 `npx skills update <技能名> -g -y`；整表升级只在用户明确要求时做；README 不再把整表升级当默认选项；既有 update 语义注意事项、本地同步小节与第三方确认保留。

**落点**：
- `skills/install-toolchain/SKILL.md:56-65` 第 1 步整节替换为（精简版，具体措辞可压但不能弱化）：
  > ## 第 1 步：skills CLI 与已装技能（三个动作分开，各自确认）
  >
  > `skills` 是多智能体 skill 安装器（npx skills）。三个动作分开报计划、不默认执行：① 刷新 skills CLI：`npx -y skills@latest --version` 联网取最新，报来源与解析版本后确认；② 升级指定技能：先 `npx skills list -g`，报技能名 / 版本 / 范围 / 回滚，我点名才执行 `npx skills update <技能名> -g -y`；③ 升级全部已安装：报范围与回滚，我明确要求才执行 `npx skills update -g -y`。其它步骤不顺手全局 update。
- `skills/install-toolchain/SKILL.md:266-268`：删掉代码块里的 `npx skills update -g -y` 默认行，改为注释「之后升级：按技能名单独升级（升级全部已安装见第 1 步，须我明确要求）」，`:268` 的按名升级命令保留。
- `skills/install-toolchain/SKILL.md:259-260`、`:278` 不动（update 语义与本地同步按技能名）；`:312` 不删。
- `README.md:34`：`refresh with \`npx skills update -g -y\`` → `refresh a skill with \`npx skills update <name> -g -y\`（整表升级须显式确认，见下）` 类表述（不新增命令语法）。
- `README.md:71-74`：`npx skills update -g -y # 升级全局全部技能` 从默认块移出或标注为「显式可选、默认不跑」；默认给按技能名升级并先 `npx skills list -g` 展示技能名 / 版本 / 范围 / 回滚；卸载行保留。
- `README.md:24,58,89` 的安装 `-y` 语义不改（安装是用户主动发起的动作，R4 的计划卡管 install-toolchain 内部执行）。
- 命令只用仓内既有写法（`install:61,267,268,278`、`README:72`），不新增 / 猜测 CLI 参数；`@latest` 解析版本做不到时写「报出将使用的来源与版本，解析不到写未核对」。

### R3 — P2-2 技能数量与清单一致

**判据**：README:53 与 install-toolchain:257 都写 8 个；install-toolchain 第 8 步清单补齐 `aaaaa`（外部专家咨询编排，仅手动），8 个名字与调用方式与 README 技能表 `:40-47` 逐项一致；README:80「其余 7 个」保留（正确）；其它活跃数字 / 清单漂移记录并处理。

**落点**：
- `README.md:53`「除本仓库 7 个技能外」→「除本仓库 8 个技能外」。
- `skills/install-toolchain/SKILL.md:257`：「含 7 个技能：`ccccc`…」→「含 8 个技能：`aaaaa`（外部专家咨询编排，仅手动）、`ccccc`…」（其余 7 个描述与顺序保留）。
- `CONTRIBUTING.md:70` 的「394 行」→ 按实测改 401 行；`:72`「约 1400 行」可改「约 1300 行」或保留近似值（见待决②）。
- 其余活跃计数核对结果：README:80 正确；install-toolchain:75 的「18 个」Mattpocock 子技能与列表一致；未发现其它技能数量漂移。
- 机械检查：现有 `validate.py` 无「技能总数 vs README / install-toolchain 清单」检查；新增此类检查需改 `scripts/validate.py`（B2 禁止），列入待决③，不在本轮擅自改。

### R4 — P2-11 安装前计划卡、数据 / 登录态风险

**判据**：install-toolchain 加统一「安装前计划卡」（每个安装 / 升级 / 写配置动作前，逐项确认）：工具来源、锁定或解析版本、安装目标、写哪些配置、网络 / 登录态 / 数据外发、回滚；`--autoConnect` 单独确认数据边界；Repomix 先排除密钥 / `.env` / 敏感与大文件并报打包范围；`codegraph install` 写配置属配置修改；**安装与配置修改分开授权**（同意安装 ≠ 同意写配置 / 启用 / 全局升级）；既有 Chrome 装好不启用、anysearch key 处理、第三方安装前确认全部保留。

**落点**：
- 在 `skills/install-toolchain/SKILL.md` 第 0 步（`:35-54`）之后、第 1 步之前插入「安装前计划卡（每个安装 / 升级 / 写配置动作前）」小节：先报计划卡、逐项确认再动手；列来源与版本（`@latest` 先解析实际版本）、安装目标（哪些 agent、全局 / 项目、落点）、会写的配置（MCP / 插件 / 环境变量 / profile、key 或权限）、网络 / 登录态 / 数据外发（是否复用登录态 / Cookie / 已开标签页、哪些内容发给谁）、回滚方式；末句安装与配置修改分开授权，同意安装不等于同意写配置或启用，也不等于同意全局升级。
- `:82` Repomix 简介后补一条：打包会把仓库内容交给模型或外部服务；先按 `.gitignore` / repomix 忽略配置排除密钥、`.env` 等敏感与大文件，并把范围报用户确认。
- `:114` chrome 段说明后补一条：`--autoConnect` 属数据边界变化（复用已有登录态 / Cookie / 已开标签页），按计划卡单独确认连哪个 Chrome / profile、可见哪些页面数据，用户明确同意才用；未确认时沿用 `:135` 的装好不启用；`:119` / `:129` 的带参数命令保留为「确认后才可用」的可选项，不声称有不带该参数的已验证写法（未联网核对）。
- `:212` codegraph 块后补一条：`codegraph install` 自动写各 agent 的 MCP 配置，属配置修改，按计划卡确认目标与回滚后再运行。
- `:316-324` 执行要求新增第 8 条：安装与配置修改分开授权；同意安装不等于同意写生效配置、改 shell profile 或启用条目；每个动作先给计划卡、确认后再动手。
- 保留：`:14` 与 `:323` 的「先查再装」、`:135-138` Chrome 默认不启用、`:144-184` anysearch key、`:259-260` update 语义、`:273-289` 本地同步、`:312` 第三方确认。

**正文体积预算（硬约束，实测）**：`validate.py:61-63` BODY_MAX_BYTES=24,000（`:417-421` 超了报 warning，`--strict` 失败）。当前 install-toolchain 正文 22,599 bytes，仅 1,401 bytes 余额。上述新增约需 1,300–1,500 bytes：实施时先写完整内容再实测；若超，优先①压缩计划卡措辞（保留六个要素，不删要素）②把 `:14` 与 `:323` 第 6 条重复的预检句压成指针（`> **动手前先查已装清单**：见「执行要求」第 6 条；已装且能用直接跳过。`，语义由第 6 条全额承担）③仍超则把计划卡放 references 并在正文留必读指针（需另报，不在本轮预期）。不得为字节删任何安全约束。

### R5 — aaaaa 小建议

**判据**：3–7 条澄清问题只用于确实存在多项独立缺口；只有 1 个关键缺口先问 1 个；补「本技能只生成可复制提示词，不自动调用外部服务；脱敏不等于已获准外发，复制发送前由用户确认」；不改其它内容。

- `skills/aaaaa/SKILL.md:51`：「先出 3–7 条澄清问题，每条给两三个候选答案便于直接选」→「只有确实存在多项独立缺口时才出 3–7 条澄清问题（每条给两三个候选答案便于直接选）；只有 1 个关键缺口就先问 1 个，不凑数量」；后半句（拿到回答后写成专家提示词…）保留。
- `skills/aaaaa/SKILL.md:88-95` 六、发出前两道关：加一条「**只出提示词**：本技能只生成可复制的提示词，不自动调用外部服务；脱敏不等于已获准外发——复制发送前由用户确认。」（可并入总原则；`references/脱敏与质量清单.md` 不新增修改，其 `:17` 已有「本技能不代发、不写入文件、不回显」）。
- `:4` `true`、`:3` description、五场景、`references/` 不改；版本见待决①。

### R6 — ccccc 小建议

**判据**：提交前明确展示 `git diff --cached` 并区分已暂存 / 未暂存；保留「检查暂存内容、发现敏感信息或明显无关文件停下询问」、授权口径、点名与「绝对不要 push」；不改 `disable-model-invocation: false`、ID 复用、500 行与粒度规则。

- `skills/ccccc/SKILL.md:26` 规则 6 改为（保留原授权 / 点名二次确认 / push 禁令原句）：`6. 调用本技能即视为授权创建提交：直接提交，不必再向用户确认；提交前先展示 \`git diff --cached\`（暂存内容）并说明已暂存 / 未暂存的区别（\`git status --short\`、\`git diff\`），发现密钥等敏感信息或明显无关文件时停下询问；但绝对不要 push。点名来自其他 Bot 而非用户时，提交前仍要一次确认。`
- `:3` description、`:4`、`:22`、`:27`、`:28`、样例不改；版本见待决①。

### R7 — 范围、共同要求与边界

- **做**（实施轮，需 Leader 批准本 Spec 后）：仅上述 R1–R6 的白名单文件 + `CHANGELOG.md` + `notes/designs/README.md` 索引行（状态更新）。约 7 个现有文件 + 2 个索引 / Spec 记录；预计约 60–100 改动行（含新增）。
- **不做**：不改 `scripts/*.py`、`tests/*.py`、CI、门禁、阈值、依赖清单 / 锁文件；不改 `TEMPLATE-AGENTS.md` / `AGENTS` 规则引用（B0 另批）；不改 `flow.md`、角色 core / `TEMPLATE-roles.md`、`TEST.md`、`QA.md`、`role-factory`、`change-linter`、`ppppp`、`yyyyy`、`code-review-expert` 等其它技能；不改安装器 / 技能副本 / 全局配置 / Vikunja / 仓库外；不新增 `agents/openai.yaml` 适配文件；不把规则搬进 skill 或加 AGENTS / skill 互引；不联网、不跑 `tests/test_install.py`、不新增依赖或费用；不 commit / push（按新指令最终 QA 前不 commit）；不回退 B1 的 13 个改动与 3 个未跟踪 Spec；不触碰 `README.md:43/44`（B1）及其它 B1 内容。
- 交付物：修改后的技能 / 文档、`CHANGELOG.md` 未发布顶部 B2 条目（按实际改动、实测、验证；不写个人环境 / 绝对路径）。

### R8 — 验证门禁（实施轮最终状态重跑，证据入交付块）

1. `uv run --no-project scripts/validate.py --strict` → 期望 8 技能 0 error 0 warning（重点：install-toolchain 正文 ≤24,000 bytes、各 SKILL 行数、frontmatter、行尾）；若报 install 正文字节 warning，按 R4 预算先压缩措辞，不删约束。
2. `uv run --no-project tests/test_verify.py` → 期望 Ran 67 tests OK（skipped=3）；`tests/test_install.py` 不跑（联网）。`git diff --name-only -- scripts tests` 为空。
3. `git diff --check` 无输出；`git diff --stat` / `--name-only` 仅白名单文件（含 B1 未提交改动与 3 个未跟踪 Spec 的基线差异另行核对，不混入 B2 越界文件）。
4. 清单 / 数值核对：`README.md` 技能表 `:40-47` 8 个 name 与 `skills/install-toolchain/SKILL.md` 第 8 步清单、`README.md:53`「8 个」逐项核对；`grep -n "7 个技能\|7 个 skills" README.md CONTRIBUTING.md skills/install-toolchain/SKILL.md` 无残留（README:80「其余 7 个」为正确表述，排除）；`grep -n "update -g" README.md skills/install-toolchain/SKILL.md` 只出现在「升级全部已安装（显式可选）」与本地同步之外无默认调用（逐处读上下文）；`grep -n "394 行"` 无残留。
5. 跨 Harness 措辞：`grep -n "disable-model-invocation\|argument-hint" CONTRIBUTING.md README.md TEMPLATE-SKILL.md` 每处都有 Claude Code 扩展 / 不保证其它 harness 的限定；无「其他 harness 忽略，无害」原文；无新增「所有 harness / 普遍支持」类断言。
6. 计划卡 / 数据边界：install-toolchain 含「安装前计划卡」六要素（工具来源、版本、安装目标、写哪些配置、网络 / 登录态 / 数据外发、回滚）、「安装与配置修改分开授权」、「`--autoConnect`」单独确认、Repomix 排除敏感 / 大文件、`codegraph install` 写配置提示；Chrome `:135` 装好不启用、anysearch `:144-184`、`:312` 第三方确认仍逐字在。
7. aaaaa：`:51` 有「多项独立缺口 / 只有 1 个关键缺口先问 1 个」；发出前有「只生成可复制提示词、不自动调用外部服务；脱敏不等于已获准外发」。ccccc：`:26` 有 `git diff --cached` 与「已暂存 / 未暂存」区别展示，原授权句与「绝对不要 push」仍在；`:4` 仍为 `false`。
8. 红线：`git diff -U0` 新增行不含 `AGENTS §` / `TEMPLATE-AGENTS` 规则引用；`TEMPLATE-AGENTS.md` 未改；`README.md:43/44` 与 B1 改动保持；`notes/designs/README.md` 只有索引行追加。
9. 验收节奏：按用户新指令，本批不单独送 QA、不单独 commit；实施后自跑上述门禁并把证据写入交付块与 CHANGELOG；最终在 B0/W63 与 B2–B6 全部完成后做一次最终 QA（`[[yyyyy]]` + 评审口径按届时指令），PASS 后仍需用户逐次授权 commit，push 另行授权。

## 3. 行为变化清单（对应改动，均按用户已批准口径）

| # | 原版 → 新版 | 影响 | 确认 |
| --- | --- | --- | --- |
| 1 | 扩展字段文档只说「Claude Code 扩展 / 其他 harness 忽略，无害」→ 明确不保证阻止自动触发，高危动作靠真实用户确认 / 权限，不靠 description | 用户与维护者知道跨 harness 的边界；不改任何技能运行字段 | 用户已确认 P1-1 先文档分层、不改适配文件 |
| 2 | install-toolchain 第 1 步默认 `npx skills update -g` / README 默认整表升级 → 三个动作分开、各自确认；默认按技能名升级，整表升级只在明确要求时做；README:34/72 同步 | 不再顺带改全局已装技能；多一次确认 | 用户已确认「按推荐全弄完」（P1-2 推荐采纳） |
| 3 | README:53「7 个技能」→ 8；install-toolchain:257 由 7 个补为 8 个并加 `aaaaa` | 清单一致；不改技能集合 | 用户已确认 P2-2 推荐采纳 |
| 4 | 安装 / 配置修改无统一前置确认 → 安装前计划卡（来源、版本、目标、配置、网络 / 登录态 / 数据外发、回滚）；Chrome `--autoConnect` 单独确认；Repomix 排除敏感 / 大文件；codegraph install 属配置修改；安装与配置分开授权 | 每个动作多一次确认；不改已装物 | 用户已确认 P2-11 推荐采纳 |
| 5 | aaaaa「3–7 条澄清问题」一律 → 只在多项独立缺口时 3–7 条，1 个缺口先问 1 个；补「只生成提示词、不自动调用外部服务；脱敏 ≠ 已获准外发」 | 问题更贴缺口；外发仍由用户确认 | 用户已确认逐技能 aaaaa 小建议（评估计划推荐） |
| 6 | ccccc 提交前只「检查暂存内容」→ 还要展示 `git diff --cached` 并区分暂存 / 未暂存 | 提交前多一次展示；授权、点名确认、绝不 push 不变 | 用户已确认 ccccc 小建议 |

## 4. 输入 / 输出 / 判定 / 失败模式

- **输入**：本 Spec §1 的当前文件原文与行号；评估计划 P1-1 / P1-2 / P2-2 / P2-11 / 逐技能小建议；用户确认口径；B1 未提交工作区。
- **输出**：上述白名单文件的提示词 / 文档改动、CHANGELOG 未发布 B2 条目、实测与门禁证据。
- **判定**：R1–R8 逐条满足，门禁全绿；不满足项按失败处理并回报 Leader。
- **失败模式**：install-toolchain 正文超 24,000 bytes → `--strict` 报 warning；修法为压缩措辞 / 合并重复预检（R4 预算），不删安全约束。清单改了 README 没改 install 或反之 → R3/E4 失败。把 B1 README:43/44 回退或覆盖 → R7/R8 失败；不得发生。把计划卡写成「只提示不确认」→ R4 失败。新增 AGENTS 引用 → R7 红线失败。`@latest` / `update` 语义未经联网核实 → 只沿用既有命令，不编造参数。

## 5. 依赖与顺序

1. B1 已完成实施但未提交；B2 在 B1 工作区之上实施，不 commit、不送 QA。实施前先记录工作区与文件内容（尤其 README.md / CONTRIBUTING.md / CHANGELOG.md / install-toolchain 的 B1 后版本）。
2. 先改 install-toolchain（R2 / R4，含字节预算实测）→ 再改 README / CONTRIBUTING / TEMPLATE-SKILL（R1 / R2 / R3）→ 再改 aaaaa / ccccc（R5 / R6）→ 最后 CHANGELOG 与索引；每步后跑 `validate --strict` 看字节 / 结构。
3. 批间：B0 与 B2–B6 全部完成后一次 QA（按用户新指令）；B2 的 README / install / aaaaa / ccccc 改动不得与 B0 的 AGENTS 清理互相覆盖（B2 不碰 AGENTS 引用）。

## 6. 风险与回退

- **回退不得丢 B1**：工作区已有 B1 未提交改动。B2 回退只能恢复 B2 触及文件在 B2 前的状态（含 B1 内容）：实施前把白名单文件复制到系统临时目录（B2 前快照），回退按快照恢复；或用 B2 diff 反向编辑。**禁止 `git checkout -- <文件>` / `git reset --hard`**（会连 B1 一起回退）。
- **正文字节上限**：install-toolchain 紧贴 24,000 bytes；若最终 gate 报 warning，按 R4 预算压缩，不删规则。
- **行号漂移**：Spec 的旧行号是 B1 后工作区；实施时先 `grep -n` 复核再改；B1 已改 README:43/44，不得回退或重写。
- **语义过度**：R1 不把任何 harness 写成「已验证支持」；R4 不删现有安全提示（Chrome 默认不启用、anysearch 凭据处理、第三方安装前确认）；R2 不改第三方条目自身的安装命令与 `-y` 用户主动安装语义；R5 / R6 不动授权与红线。
- **未核实**：未联网，不核对各 harness 当前对扩展字段的实际行为（按「不保证 / 可能忽略」写）；不核对 `npx skills update` / `@latest` 的最新 CLI 行为（沿用仓内既有命令与实测记录）。

## 7. 评审决定（Leader 2026-12-27 审批通过，全部并入实施）

1. **版本递增**：按建议补丁：`install-toolchain` 1.7.0 → **1.7.1**、`aaaaa` 1.0.0 → **1.0.1**、`ccccc` 1.3.0 → **1.3.1**；`CHANGELOG.md` 未发布顶部加 B2 条目（实际改动、预算实测、验证结果，不写个人 / 绝对路径）。
2. **CONTRIBUTING 行数漂移**：纳入本轮并按实测改——`:70` 的「394 行」→ **401**；`:72`「约 1400 行」→ **约 1300 行**（实测 1280）。
3. **计数机械核对**：本轮不塞进 `.py`；与 B0 的跨引用机械检查一起放到 **B3**（届时改 `scripts/tests` 过 change-linter）；B2 只做文档一致。
4. **TEMPLATE-SKILL 注释**：纳入 R1，补 Claude Code 扩展 / 其它 harness 不保证识别与真实确认边界一句。
5. **Chrome `--autoConnect` 示例**：保留 `:124` / `:134` 的带参数写法为「确认后才可用」的可选项并加数据边界确认门，不编造无参数命令。
6. **R4 计划卡写正文**：若超 24,000 bytes，按 Spec R4 优先压缩措辞 / 合并预检句，不得删安全约束（实施见 §9）。
7. **其余**：按 R1–R8 执行；不碰 B1 的 README:43/44 及其它 B1 更改；不碰 `scripts/*.py`、`tests/*.py`；不改全局 / 已装 / Vikunja，不联网、不 commit/push、不送 QA；实施前记录 HEAD / status 并把 B2 待改文件快照到系统临时目录，回退只回退 B2 自己的改动，禁止 checkout 掉 B1 / B2 之前内容。

## 8. Review 要求 → 落点

| 要求 | 落点 |
| --- | --- |
| 背景 / 现状 REALITY（file:line） | §1 |
| 判据 R1–R8 与映射 | §2（每条含判据 / 落点 / 验证） |
| 逐文件旧文→新文建议 | §2 R1–R6 |
| 行为变化与用户确认 | §3 |
| 范围白名单 / 预估行数 | §2 R7（7 个现有文件 + 索引 / Spec；约 60–100 行） |
| 验证门禁 | §2 R8 |
| 风险 / 回退 / 待决 | §6 / §7 |

## 9. 实施记录（2026-12-28，B2 实施轮）

- 基线：`master` @ `d09b0c77`（ahead 2，未 push），工作区含 B1 未提交改动；实施前把 B2 待改文件快照到系统临时目录（`b2-before-20261228`），回退只按快照恢复 B2 前状态。
- 改动落点（最终行号）：
  - `skills/install-toolchain/SKILL.md`：`:7` 1.7.1；`:14` 预检句压成指向「执行要求」第 6 条的指针；`:56-58` 安装前计划卡（来源 / 版本 / 安装目标 / 配置 / 网络·登录态·数据外发 / 回滚 + 安装与配置分开授权）；`:62-64` 三个升级动作分开、各自确认；`:85` Repomix 排除敏感与大文件并报范围；`:119` `--autoConnect` 确认门（保留带参数命令为确认后可用选项）；`:221` `codegraph install` 属配置修改；`:264` 第 8 步清单 8 个含 `aaaaa`；`:273` 升级注释改为按技能名，移除整表 update 默认行；`:331` 执行要求第 8 条安装与配置分开授权。正文字节实测 **23,980**（上限 24,000，余 20）；行 331。
  - `README.md`：`:34` 英文句改按技能名升级 + 全局 update 显式可选；`:51` 新增跨 Harness 图例边界一段（在 B1 的 `:43/44` 技能表之后）；`:55` 7→8；`:75-84` 默认按技能名升级、全局 update 标为显式可选项并须确认；B1 的 `:43/44` 不动。
  - `CONTRIBUTING.md`：`:41/:44` 字段表限定 Claude Code 扩展；`:48-56` 新节「可移植性分层（Portable Core / Claude Code 扩展 / harness-specific）」+ 安全边界段；`:66` 调用方式段末补一句；`:82/:84` 行数 394→401、约 1400→约 1300；`:118` 末段限定扩展字段语义不保证。
  - `TEMPLATE-SKILL.md`：`:5` 新增扩展字段注释。
  - `skills/aaaaa/SKILL.md`：`:7` 1.0.1；`:51` 澄清条数限定；`:91` 只出提示词 / 不代发 / 脱敏 ≠ 已获准外发。
  - `skills/ccccc/SKILL.md`：`:6` 1.3.1；`:26` 展示 `git diff --cached` 并区分已暂存 / 未暂存，保留原授权 / 点名 / 绝不 push。
- 机制决定：计数机械核对（P2-2）不塞进 `.py`，与 B0 跨引用机械检查一起放 B3。
