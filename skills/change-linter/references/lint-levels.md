# 分级校验命令与工具

本文件是 L1–L4 分级规范、类型检查器与复杂度策略、工具命令的落点，外加 `verify.py` 的用法。**级别由模型判定**，脚本只按传入级别执行。

## 分级与命令

| Level | 场景                                          | 校验                                                        | 备注                    |
| ----- | ------------------------------------------- | --------------------------------------------------------- | --------------------- |
| L1    | 独立脚本（不会被 import / 调用的一次性脚本）                 | Python: ruff check + ruff format --check + C901 复杂度（默认新代码 >8 / 存量 >12，阻断）; Bash: `bash -n`（只查语法） | 纯文档/注释/格式/空白变更也视为 L1  |
| L2    | 包内变更 / 会被 import / 调用的文件（含新增文件）                | L1 + 唯一主类型检查器（改动文件） | 被 import / 调用的文件至少 L2；第二工具只在显式 cross_check |
| L3    | 跨模块交互 / 公共接口或类型签名变更                         | L1 + 唯一主类型检查器；跨模块时显式 `--project-scope` | 不自动加工具、不自动扩大范围 |
| L4    | 大规模重构 / 核心模块 / 类型系统大范围变动                    | L1 + 唯一主类型检查器（mypy 被选中时沿用 `--strict`） | 其他主工具严格度由项目配置负责；不自动堆工具 |

裁决规则：

1. 取最高适用 Level，场景不命中方可跳过
2. 判定后打印 `后置校验 L<N>`，并行运行本次适用命令，汇总结果
3. 工具缺失按下方「缺失工具策略」处理：`ruff` 硬失败，已选类型检查器降级并显式标注，均不得视为通过

```bash
# FILES 由脚本自动发现，或用 --files 显式传入

# ---- L1 ----
ruff check --select E,F,W,I,S,PERF,B,UP,DTZ --ignore W291,W293,E203 --line-length 120 <FILES>
#   ↑ B(bugbear) / UP(pyupgrade) / DTZ(flake8-datetimez) 专拦模型从训练数据里
#     带出来的过时写法（datetime.utcnow()、typing.List）与时区裸 datetime
ruff format --check <FILES>
ruff check --select C901 --config lint.mccabe.max-complexity=<生效阈值> --output-format concise <FILES>   # 见下
bash -n <SH_FILES>   # 仅语法检查；shellcheck 存在则加跑（可选增强）

# ---- L2–L4：唯一主类型检查器（四选一，按下方策略解析）----
ty check <FILES>
pyrefly check <FILES>
pyright <FILES>
mypy [--strict，仅 L4 且 mypy 被选中] <FILES>

# 交叉检查（仅显式 --cross-check / 策略 cross_check 时叠加；缺失即降级）
```

### 类型检查器策略（P1-5）

**优先级（主检查器）**：`--type-checker TOOL` > 策略文件 `type_checker` > 项目类型检查器配置声明 > 无声明时按可用性回退 `ty → pyrefly → pyright → mypy`。

项目声明的识别：从 cwd 向上找最近一层含声明的目录，找不到再按 `--files` 首个目标文件的父目录向上；只看该目录真正存在的配置文件 / section 标题：

| 工具 | 识别标记 |
| --- | --- |
| ty | `ty.toml`；`pyproject.toml` 的 `[tool.ty]` 或 `[tool.ty.*]` 段 |
| pyrefly | `pyrefly.toml`；`pyproject.toml` 的 `[tool.pyrefly]` 段 |
| pyright | `pyrightconfig.json`；`pyproject.toml` 的 `[tool.pyright]` 段 |
| mypy | `mypy.ini` / `.mypy.ini`；`setup.cfg` 的 `[mypy]` 段；`pyproject.toml` 的 `[tool.mypy]` 段 |

- 同一最近目录出现 ≥2 种不同工具的声明、且没有更高优先级指定：**报冲突退 1**，列出标记并提示用 `--type-checker` 或 `.change-linter.json` 指定，不按顺序猜。
- 声明 / `--type-checker` / 策略指定的主检查器缺失时：该级降级并显式标注「未真正执行」，**不换成别的工具**；只有「无任何声明」的可用性回退阶段才按上面顺序选本机已装第一个（四者都未安装时按名义 `ty` 记缺失并降级）。
- 第二工具只在 `--cross-check TOOL`（可重复）或策略 `cross_check` 时运行；与主工具重名 / 重复项报配置错误。L1 不做类型检查：在 L1 使用 `--type-checker` / `--cross-check` 退 1，策略里的 `cross_check` 在 L1 不生效。
- `--project-scope` 仍为显式 opt-in（L2–L4）：类型检查对象从改动文件改为整个项目目录（抓下游调用方）；不自动扩大。
- L4 只有 mypy 被选中（主或 cross）时沿用 `--strict`；其他主工具的严格模式由项目自身配置负责，脚本不替它强制。
- 未被选中的工具缺失不构成该级缺口，也不出现在缺失工具提示里。
- 报告会打印：`类型主检查器: <tool>（来源：--type-checker / 策略文件 / 项目配置 <marker> / 可用性回退）`、`交叉检查: …（来源）`（无则省略）。

### 可选策略文件 `.change-linter.json`

JSON，放在项目目录（缺省从 cwd 向上找最近一个；`--config PATH` 可显式指定，相对 cwd）。**不强制存在，本仓不提供也不提交该文件**；无文件即默认行为。只认以下键（未知键 / 错类型 / 非法值 / 冲突在执行前报「策略配置无效」并退 1，不回落默认）：

```json
{
  "type_checker": "ty",
  "cross_check": ["pyrefly"],
  "complexity": {
    "mode": "block",
    "new_limit": 8,
    "legacy_limit": 12,
    "reason": "保留既有门禁",
    "exemptions": [
      {
        "file": "src/state_machine.py",
        "function": "dispatch",
        "reason": "集中状态分派，拆分后状态跳转更不可见"
      }
    ]
  }
}
```

- `type_checker`：`ty` / `pyrefly` / `pyright` / `mypy` 之一（可选）；`cross_check`：上述之一组成的字符串数组（可选、不重复、不得等于解析出的主工具）。
- `complexity.mode`：`block`（默认）或 `report-only`；`new_limit`（默认 8）、`legacy_limit`（默认 12）为正整数且 `new_limit <= legacy_limit`；`reason` 放宽时必填非空；`exemptions` 每项严格是 `{file, function, reason}`，`file` 相对策略文件所在目录的规范化 POSIX 路径（不做 glob / 正则 / 目录豁免）。
- CLI 只覆盖它给出的字段：`--complexity-report-only` / `--complexity-block`（互斥）、`--complexity-new-limit`、`--complexity-legacy-limit`、`--complexity-reason`；`--type-checker` / `--cross-check` / `--config` 如上。

### 复杂度（C901）双阈值与策略（P2-9）

随 ruff 一起跑，阈值由脚本二次裁决，**不交给 ruff 的退出码**：

| 函数归属 | 默认阈值 | 判定 |
| --- | --- | --- |
| 本次改动碰过的函数（def 行落在新增/修改行区间内） | **>8** | 拦下（可经 `new_limit` / `--complexity-new-limit` 调整） |
| 同一次改动里没碰过的存量函数 | **>12** | 拦下（可经 `legacy_limit` / `--complexity-legacy-limit` 调整） |
| 存量函数落在两阈值之间 | — | 放过，报告里记为「存量容忍」 |

- 区间来自 `git diff -U0 HEAD` 的块头；未跟踪的新文件整 file 按新代码算。
- 取不到 diff（非 git 仓库、路径不在仓库内、改动已提交）时**一律按存量口径**（`legacy_limit`），避免把老函数误判成新代码制造噪音。
- 默认阻断（>8 / >12）；任何放宽（`mode=report-only` 或把阈值调高到 8 / 12 以上）都必须在策略 `reason` 或 `--complexity-reason` 给出非空理由，否则在执行前退 1「放宽复杂度门禁必须写明理由」；收紧阈值不要求理由。
- 精确豁免（策略 `complexity.exemptions`）：匹配 `(file, function)` 的 C901 命中归入「已豁免」并显示理由，不算超限 / 不算失败；未命中的豁免在报告里告警「豁免未命中（可能是改名 / 已清理）」。豁免只影响复杂度 C901，绝不吞掉 ruff 其它规则错误、ruff 自身异常或缺失工具。
- `--complexity-report-only`：只把已解析出的 C901 命中降为 advisory（不阻断），报告的模式行、明细标题 `--- complexity（仅报告，不阻断） ---` 与 `verify:` 行都会明示；命中时结论写「verify: 通过 — 复杂度仅报告（N 处超限未阻断），其余校验通过」，**不写「全部通过」**；ruff 其它规则失败 / 缺失仍照常退 1。
- 模式行固定打印（`复杂度策略: …`）：默认写明「默认阻断 → 新代码 >8 / 存量 >12；默认沿用既有 8/12 门禁，不静默放松；放宽必须显式配置 / 开关并写明理由」；放宽 / 仅报告写明生效阈值、理由与来源。
- 该检查独立成一条 `complexity` 记录，与 ruff 的风格检查分开显示，通过时也会打印「存量容忍 N 处」。

### Shell 检查强度（P2-10）

`bash -n` 只检查语法，不等于 Shell 质量通过。`shellcheck` 是可选增强：本机存在则对 `.sh` 加跑（发现即失败），缺失只提示、不影响通过与否、不自动安装。Shell 重的仓库应在自己的门禁 / CI 明确启用 ShellCheck（版本固定、退出码门禁）；本技能不把它设为必需依赖。

## 两个正交轴（不并入 L1–L4）

`--security` 与 `--deps` 由**改动的性质**触发、单独成轴不编号；触发条件、参数、三条实现口径、报告头与降级规则见 `references/axes.md`（判级时一并判定，命中才读）。

## 工具安装（仅 uv）

```bash
uv tool install ruff --upgrade
uv tool install ty --upgrade
uv tool install mypy --upgrade
uv tool install pyright --upgrade
uv tool install pyrefly --upgrade
uv tool install bandit --upgrade      # --security 轴
uv tool install pip-audit --upgrade   # --deps 轴
```

`uv` 自身缺失时无法用上述命令补齐，需用户先自行安装 uv。`shellcheck` 为可选增强，补装见「缺失工具策略」。

## 用法

```bash
# Bash 的 cwd 必须是你的项目目录（改动发现依赖它）
SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"   # 由 harness 展开自己的技能目录变量；都未展开时直接填本技能 base directory

uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L2                    # 自动发现改动的 .py/.sh；默认只跑一个主类型检查器
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L1 --files a.py       # 显式指定文件
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L3 --project-scope    # 公共接口变更：类型检查器扫整个项目
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L2 --type-checker ty --cross-check pyrefly   # 指定主工具 + 显式交叉检查
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L2 --config path/to/.change-linter.json       # 显式策略文件
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L1 --complexity-report-only --complexity-reason "实验阶段"   # 仅报告须理由
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L1 --complexity-new-limit 12 --complexity-reason "集中状态分派"   # 放宽阈值须理由
uv run --no-project "$SKILL_DIR/scripts/verify.py" --probe                       # 只打印工具清单
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L3 --fast             # 使用项目缓存换速度
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L2 --install-missing  # 经用户同意后安装缺失工具
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L1 --security        # 叠加 bandit 源码安全扫描
uv run --no-project "$SKILL_DIR/scripts/verify.py" --level L1 --deps            # 叠加 pip-audit 依赖审计
```

- **`--project-scope`**：类型检查器（主检查器与显式 cross_check）的检查对象从改动文件扩大到整个项目目录，ruff 与 `bash -n` 仍只查改动文件。用于 L3/L4 公共接口 / 跨模块变更——单文件检查抓不到「改签名破坏下游调用方」；会连带扫出项目存量类型错误，汇报时须区分存量与本次引入。
- **复杂度检查**：随 ruff 一起跑（L1 起），默认 8/12 阻断；阈值 / 仅报告 / 精确豁免与 `--complexity-reason` 必填规则见上方「复杂度（C901）双阈值与策略」。
- **ruff 兜底参数**：`--select/--ignore/--line-length` 仅在项目未自带 ruff 配置时传入；项目根有 `pyproject.toml`（含 `[tool.ruff]`）或 `ruff.toml` 时自动以项目配置为准，脚本会显式打印这一让位。**复杂度那条不受此让位影响**：它固定带 `--select C901` 与 `max-complexity`，否则项目配置一存在就会查不到复杂度。

`uv` 自带 Python，因此不依赖系统上有没有 `python`，**也不需要为不同系统各写一个启动器**。只有 uv 不可用时才退回系统解释器：Windows 优先 `py -3`（`python` 常是 Microsoft Store 占位程序，存在 ≠ 可用），其他系统用 `python3`。

`py_compile` 兜底由**运行本脚本的解释器**执行。经 `uv run` 调用时用的是 uv 受管的版本，可能与你的项目目标版本不同 —— 例如 3.13 不认识 3.14 的 t-string 语法，会把正确的文件误报成语法错误。失败详情里会带上解释器版本，便于判断。

- **改动文件发现**：`git status --porcelain` ∪ `git diff --name-only HEAD`，过滤 `.py` / `.sh`。
- **缓存隔离**：默认给带缓存的工具使用**按进程隔离的临时缓存目录**，避免多处并发调用互相污染；`--fast` 改用项目缓存换取增量速度。
- **工作目录与相对路径**：检测到项目自带 ruff 配置时，校验子进程以**配置所在目录**为工作目录，传给工具的文件路径也相对化。ruff 的 `per-file-ignores` 按「文件相对工作目录的路径」匹配——工作目录与配置目录错位（如在子目录里调用、或用绝对路径）会让 `tests/**` 之类豁免静默失效，表现为成片 S101 假阳性。找不到配置时先按 cwd 上溯，仍无则按首个目标文件所在目录上溯。
- **退出码**：`0` 通过（含改动仅为删除文件、无适用校验对象的空跑）；`1` 失败（任何校验命令失败、`ruff` 缺失或无适用改动）。
- **零隐式联网**：默认路径不联网——pyright 子进程显式设 `PYRIGHT_PYTHON_IGNORE_WARNINGS=1`（关掉包装器每次纯文本运行查 PyPI 版本，实测 6–8.5s → 1.2s；只影响「有新版本」的提示，不碰类型检查判定）；缺工具**只提示、不安装**。只有显式 `--install-missing`（装工具）与 `--deps`（pip-audit 查漏洞库）会联网。

## 缺失工具策略

| 缺失项 | 处理 |
| --- | --- |
| `ruff` | **硬失败**，退出码 1，不得降级放过；此时改用 Python 自带的 `py_compile` 保住语法底线 |
| 已选的主类型检查器 / 显式 `cross_check`（`ty` / `pyrefly` / `pyright` / `mypy`） | 该级降级执行，显式打印「该级未真正校验」；**不换成别的工具**；未被选中的工具缺失不算该级缺口 |
| `uv` | 报告「缺少 uv，无法安装校验工具链」，不尝试安装 |
| `bash`（存在 `.sh` 改动时） | 先按 PATH 探测，找不到再回退到 Git for Windows 的常见安装位置（`%ProgramFiles%\Git\bin\bash.exe` 等）；两处都没有时该级判为未校验并显式标注「没有任何校验被真实执行」 |
| `shellcheck`（可选增强） | 存在则对 `.sh` 加跑静态检查（发现即判失败）；缺失仅提示，不影响通过与否，也不自动安装。补装方式：`uv tool install shellcheck-py`（PyPI 再打包，自带官方二进制，装完可执行名是 `shellcheck`） |
| `bandit`（`--security` 轴） | 该轴降级并显式标注「未真正校验」，不学 `ruff` 硬失败。补装：`uv tool install bandit --upgrade` |
| `pip-audit`（`--deps` 轴） | 同上。另外「找不到依赖来源」「离线跑不通」「自身环境被破坏（依赖文件缺失，如杀软误杀 `cyclonedx/model/vulnerability.py`）」三类都记为未校验，都不得算通过；后两类会分别给出各自的补救提示（重装 + 白名单 vs 检查网络） |
| `--files` 指定的路径不存在 | 预检后直接报「--files 找不到文件」并给出「相对当前工作目录解析」的提示，不把 `E902 系统找不到指定的文件` 这种误导读者的报错抛给用户 |
