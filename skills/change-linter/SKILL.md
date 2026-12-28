---
name: change-linter
description: "改动 Python / Shell 文件后判定并执行 L1–L4 分级后置校验（ruff / 单一主类型检查器：ty、pyrefly、pyright、mypy 中一个，--cross-check 可选第二个 / bash -n 仅语法、shellcheck 存在才加跑），并按改动性质叠加两个正交轴：--security（bandit 源码安全扫描）与 --deps（pip-audit 依赖漏洞审计）；复杂度默认 8/12 阻断，可经策略或 CLI 调整但放宽须写明理由；如实报告工具缺失导致的未校验缺口。Add --security when the change touches auth, input validation, subprocess, deserialization, crypto or secrets, and add --deps when it touches dependency manifests or lock files. Do NOT use for JS/TS/Go/Rust or any other non-Python/Shell change — those go through the repo's native toolchain (npm scripts / Makefile / go vet / cargo check) with the gaps reported explicitly. 仅在消息里出现 `[[change-linter]]` 形式的点名（含用户或其它 Bot 直接写出全名），或角色指令里明确写了按 `[[change-linter]]` 加载校验时调用；其余情形不主动使用。"
disable-model-invocation: false
compatibility: "Requires git and uv (which provides Python); ruff required, ty/pyrefly/pyright/mypy/bandit/pip-audit optional"
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/scripts/verify.py *)
metadata:
  version: "1.3.0"
---

# 改动分级后置校验

修改 `.py` / `.sh` 文件后，用本技能完成分级校验，再声称改动完成。

## 分工（别越界）

- **级别判定归你（模型）**：脚本不做级别推断。你必须先判定本次改动适用 L1–L4 中的哪一级，再传给脚本。
- **机械执行归脚本**：改动文件发现、工具探测、并行执行、汇总与退出码全部由 `scripts/verify.py` 负责。
- **脚本默认黑盒**：先跑 `--help` 看用法，**不要整份通读** `scripts/verify.py`（上千行，整份读入会占满上下文）。只有故障 / 异常结果、行为不透明需要定位、审计、安全疑点，或正在修改脚本本身时，才按目标只读相关函数 / 片段，仍不要通读全文；黑盒约定只限制上下文加载方式，不禁止必要的维护与安全审计。
- **不写仓库**：脚本只向 stdout 输出。默认把工具缓存隔离到临时目录（ruff 用 `--no-cache`、mypy 用临时 `--cache-dir`），不往项目里写任何文件；`--fast` 例外，它按你的选择改回项目缓存。
- **不跑测试**：本技能只做静态分级校验，不执行测试套件。测试状态按「汇报契约」处理，不因为要写汇报就把测试重跑一遍。

## 流程

1. **判级** — 按下方速查表判定级别；拿不准时取较高一级。
   **另判两个正交轴**（与级别无关，按改动性质决定是否叠加）：改动涉及认证授权 / 输入校验 / 子进程 / 反序列化 / 加密哈希 / 密钥处理 / SQL 拼接 / `eval`·`exec` → 加 `--security`；改动涉及依赖清单或锁文件（`requirements*.txt` / `pyproject.toml` / `uv.lock` / `poetry.lock` / `Pipfile.lock`）→ 加 `--deps`。
2. **执行** — 用 uv 跑脚本（uv 自带 Python，一条命令跨全平台，不依赖系统上有没有 `python`）：

   ```bash
   SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"   # 由 harness 展开自己的技能目录变量；都未展开时直接填本技能 base directory
   uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L<N>
   ```

   - `uv` 不可用（报 `command not found`）时**才**退回系统解释器：Windows 用 `py -3`，其他系统用 `python3`；都没有就明确报「无法执行，本次改动未被校验」。注意 Windows 上 `python` 常是 Microsoft Store 的占位程序，命令存在 ≠ 可用。
   - **⚠️ 禁止 `python scripts/verify.py`**（相对路径只在 cwd 恰好是技能目录时才成立）。
   - 脚本靠 git 发现本次改动的 `.py` / `.sh`。**非 git 项目、或改动已提交导致发现不到时，改用 `--files` 显式指定**；不加 `--files` 时脚本会报「未校验」并退 1，不会静默判通过。
   - 自动发现会**排除本技能自身的安装副本**，排除数量会打印出来；确需检查这些文件时用 `--files` 显式指定。已删除的文件不会被送检；改动**仅为**删除文件时脚本空跑并报「无适用校验对象」。
   - 两个可选开关：**`--project-scope`**——判定为 L3/L4 且改动涉及公共接口 / 跨模块时**显式**加上，类型检查器（主检查器与显式 cross_check）改扫整个项目；单文件检查抓不到「改签名破坏下游调用方」，此开关补上这个盲区，但会连带暴露项目存量类型错误，汇报时须区分存量与本次引入。**ruff 配置自动让位**——项目根有 `pyproject.toml`（含 `[tool.ruff]`）或 `ruff.toml` 时，脚本不传兜底参数，以项目自己的规则为准。
   - **类型检查按唯一主检查器**：L2–L4 默认只跑一个主检查器（优先级 `--type-checker` > 策略文件 `type_checker` > 最近的项目类型工具配置 > 可用性回退 `ty → pyrefly → pyright → mypy`），不再按级别自动叠 ty + pyrefly + pyright + mypy；第二个工具只在 `--cross-check`（可重复）或策略 `cross_check` 时叠加。L3/L4 不自动扩大 `--project-scope`；L4 只有 mypy 被选中时才沿用 `--strict`，其他主工具的严格度由项目自身配置负责。声明的主检查器缺失时该级降级、不换工具；未被选中的工具缺失不算缺口。报告会打印主检查器来源、交叉检查与复杂度策略。
   - **可选策略文件 `.change-linter.json`**（不强制存在、本仓不提供）：`type_checker`、`cross_check`、`complexity` 三类键；`--config PATH` 可显式指定，缺省从 cwd 向上找最近一个。未知键 / 错类型 / 冲突一律在执行前报「策略配置无效」并退 1，不回落默认。schema 与示例见 `references/lint-levels.md`。
   - **复杂度随 L1 一起跑**：默认本次改动碰过的函数卡 8、没碰过的存量函数放宽到 12（8~12 记为「存量容忍」并打印出来），**默认阻断**；可经策略或 `--complexity-report-only` / `--complexity-block`、`--complexity-new-limit` / `--complexity-legacy-limit`、`--complexity-reason` 调整，`complexity.exemptions` 可按 `{file, function, reason}` 精确豁免。任何放宽（仅报告或调高阈值）必须写明非空理由，否则退 1；仅报告命中不算失败，但报告写「仅报告」、**不写「全部通过」**。它独立成一条 `complexity` 记录，与 ruff 风格检查分开；阈值判定在脚本内完成，不交给 ruff 退出码。
3. **处理缺失工具** — 脚本**默认只提示、不安装、不联网**（连工具版本查询也不做），缺口按未校验标注。脚本报工具缺失时，**先问用户一次**是否安装；用户同意才加 `--install-missing` 重跑（该开关会联网）。**被拒绝后同一会话内不再重复询问**（新会话可再问一次），只如实标注未校验。
4. **汇报** — 输出 `verify:` 行；未真正校验的部分必须如实标注。

## 级别速查

| Level | 场景 | 校验内容 |
| --- | --- | --- |
| **L1** | 独立脚本（不会被 import / 调用的一次性脚本）；纯文档 / 注释 / 格式 / 空白变更 | ruff check + ruff format --check + C901 复杂度（默认新代码 >8 / 存量 >12，阻断）；Bash 为 `bash -n`（仅查语法，不代表质量；shellcheck 存在则加跑，缺失仅提示） |
| **L2** | 包内变更 / 会被 import / 调用的文件（含新增文件） | L1 + 唯一主类型检查器（改动文件；需要时显式 `--project-scope`；只有 `--cross-check` / 策略才加第二个工具） |
| **L3** | 跨模块交互 / 公共接口或类型签名变更 | L1 + 唯一主类型检查器；不自动加工具；跨模块时显式加 `--project-scope`，并靠项目严格配置与测试证据补强 |
| **L4** | 大规模重构 / 核心模块 / 类型系统大范围变动 | L1 + 唯一主类型检查器；只有 mypy 被选中时沿用 `--strict`，其他主工具严格度由项目自身配置负责；不自动堆工具、不自动扩大扫描范围 |

裁决规则：取最高适用 Level；判定后打印 `后置校验 L<N>`。两个正交轴（`--security` / `--deps`）见下节，**不并入级别编号**。逐项命令、安装方式与缺失策略见 `references/lint-levels.md`。

**Shell 检查强度**：`bash -n` 只检查语法，不等于 Shell 质量通过。`shellcheck` 是可增强项：本机存在则对 `.sh` 加跑（发现即失败），缺失只提示、不影响通过与否、不自动安装；Shell 重的仓库应在自己的门禁 / CI 明确启用 ShellCheck（版本固定、退出码门禁），本技能不把它设为必需依赖。

## 两个正交轴（不并入 L1–L4）

`--security`（bandit 源码安全扫描）与 `--deps`（pip-audit 依赖漏洞审计）跟类型检查深度无关，由**改动的性质**触发，因此单独成轴、不编号——否则「只改了一个依赖」也会被要求跑 `mypy --strict`。触发条件见流程第 1 步。

**何时读 `references/axes.md`**：本次改动命中任一轴时读——里面是两轴参数、三条实现口径（不看退出码 / 只扫本次改动 / 依赖来源必须确定）、报告头写法与降级规则。纯 L 级改动不必读。

## 缺失工具的处理（重要）

- `ruff` 缺失 → **硬失败**，不得降级放过；此时脚本改用 Python 自带的 `py_compile` 保住语法底线（只查语法，不含 lint 规则）。
- 已选的主类型检查器 / 显式 `cross_check`（ty / pyrefly / pyright / mypy）缺失 → 该级**降级并显式标注「该级未真正校验」**，**不换成别的工具**；未被选中的工具缺失不构成该级缺口。
- `bandit` / `pip-audit` 缺失 → 对应轴**降级并显式标注未真正校验**；`--deps` 轴另外把「找不到依赖来源」与「离线导致审计跑不成」也各记为一次未校验。
- `bash` 缺失 → 先回退探测 Git for Windows 的常见安装位置；两处都没有时该级判为未校验并明说「没有任何校验被真实执行」，不会静默跳过 `.sh`。
- `uv` 缺失 → 报告「缺少 uv，无法安装校验工具链」，本机由此无法补齐，交回用户处理。
- **解释器与 uv 都不存在** → 脚本根本无法执行；本次改动即**未被校验**，不得当成通过。
- 只有 `uv` 与缺失工具都存在时，才允许在**用户同意后**执行安装。

**绝不静默安装**：安装会改动用户全局环境，必须经用户明确同意；未被同意时把它作为待办明确交回用户。安装命令见 `references/lint-levels.md`。

## 其他语言的改动

本技能只校验 `.py` 与 `.sh`。修改其他语言（JS/TS/Go/Rust/YAML/JSON 等）时，由你按**项目原生工具链**自行校验（`package.json` 里的 scripts、`Makefile`、`go vet`、`cargo check` 等），并**在汇报里明确说明哪些校验做了、哪些没做**——不得因为本技能没报错就当作整体已通过。

## 汇报契约

最后必须给出可复核结论。全部通过时：

```
后置校验 L2
类型主检查器: ty（来源：未声明，按可用性回退）
执行: ruff ✓ | ruff ✓ | complexity ✓ | ty ✓
verify: 全部通过 (L2)
```

存在缺口时（示例：策略声明主检查器 ty 缺失，不换成别的工具）：

```
后置校验 L2
执行: ruff ✓ | ruff ✓ | complexity ✓
缺失工具: ty → uv tool install ty --upgrade
  本次未安装（默认不联网）：对应校验按未校验处理，检查强度不足；需要代装加 --install-missing
verify: 未完全通过 — ty 缺失，对应校验未真正执行，不得视为已通过
```

叠加了正交轴时（报告头带上轴标记）：

```
后置校验 L2 + S + D
执行: ruff ✓ | ruff ✓ | complexity ✓ | ty ✓ | bandit ✓ | pip-audit ✓
verify: 全部通过 (L2 + S + D)
```

显式交叉检查时（`--type-checker ty --cross-check pyrefly`，第二个工具只在此时出现）：

```
后置校验 L2
执行: ruff ✓ | ruff ✓ | complexity ✓ | ty ✓ | pyrefly ✓
verify: 全部通过 (L2)
```

复杂度仅报告命中时（`--complexity-report-only --complexity-reason "实验阶段"`）：

```
verify: 通过 — 复杂度仅报告（1 处超限未阻断），其余校验通过 (L1)
```

只有依赖变更、没有 `.py` / `.sh` 改动时，报告头写 `后置校验 D`——L 级什么都没跑，不能写成「L1 通过」。

测试不在本技能范围，**也不重复执行**：改动涉及可运行的测试时——本会话内已真实跑过并拿到结果的，直接引用（写明已跑、范围与结论），**不得重跑**；尚未跑过且改动确需测试验证时，才运行必要用例（优先定向用例，不默认全量）；两者都不成立时如实写明未跑。禁止留白，也禁止为凑汇报重复执行刚跑过的测试。

**严禁把未校验写成已完成**，也严禁省略缺失工具清单。

## 输出语言

汇报的语言跟随用户提问语言；工具输出与报错原文照抄，不翻译；汇报契约里的固定字段名（`后置校验` / `执行` / `缺失工具` / `verify`）保持原样，只翻译自由文本部分。
