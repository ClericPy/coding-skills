# 环境验证、wheel 与交付口径

在用户问怎么验证、准备真实运行 uv、检查依赖闭包、理解 wheel 内容或交付集合时读本文件。

以下口径同步写入生成项目内的 `docs/uv-workspace-cbsd.md`（项目内规范单一真源）、`README.md` 与本 `TEST.md`；无需安装本技能即可按 docs 接手。

## 前提与次序

所有命令从生成的 target 根执行；真实运行可能需要网络 / 已安装的 uv / 可用的 Python 与 `uv_build`。脚手架不运行这些命令。**必须先按包 sync，不能用普通 `uv sync` 作为隔离证据**：普通 `uv sync` 会安装全部 5 个成员，而 Python 的共享 `.venv` 不会在语言层面阻止跨成员 import。

## project-a：环境闭包与入口

从干净生成的目标开始：

```bash
uv sync --package project-a
uv tree --package project-a
uv run --package project-a --no-sync python -c "import project_a, component_a, component_b"
uv run --package project-a --no-sync python -c "import component_c"
uv run --package project-a --no-sync python -m project_a
```

预期：第一条只同步 project-a 与其依赖 component-a、component-b；tree 只显示这两个组件，不显示 component-c 或 project-b；正 import exit 0；负 import 失败（`ModuleNotFoundError`、exit 1）；入口输出 `component-a component-b`。

## project-b：对称验证

```bash
uv sync --package project-b
uv tree --package project-b
uv run --package project-b --no-sync python -c "import project_b, component_a, component_c"
uv run --package project-b --no-sync python -c "import component_b"
uv run --package project-b --no-sync python -m project_b
```

预期：tree 根为 project-b，依赖为 component-a、component-c（无 component-b / project-a）；正 import exit 0；`import component_b` 失败；入口输出 `component-a component-c`。

## 普通 uv sync 的陷阱（不是隔离证据）

```bash
uv sync
uv run --package project-a --no-sync python -c "import component_c"  # 会成功
```

普通 `uv sync` 装全部 5 个成员（3 构件 + 2 项目）。之后即使 `--no-sync` 且指定 project-a，`import component_c` 仍会成功；不能据此证明环境闭包。需要先从干净状态（或重新）执行 `uv sync --package project-a` 再验 tree / import。官方文档亦说明：Python 无依赖隔离，uv 不能保证包不 import 其它成员声明的依赖。

## 按成员构建 wheel 与交付集合

```bash
uv build --package project-a --out-dir dist/project-a
uv build --package project-b --out-dir dist/project-b
uv build --package component-a --out-dir dist/component-a
uv build --package component-b --out-dir dist/component-b
```

- `uv build --package project-a --out-dir dist/project-a` 只构建 project-a；产出的 `project_a-0.1.0-py3-none-any.whl` 只含 `project_a/` 与 `project_a-*.dist-info/`，**不含任何 component 源码**。project-b 同理只含 `project_b`。
- component-a/b 各自独立构建自己的 wheel（只含自身包）；如需全部构件，component-a/b/c 分别 `uv build --package component-c --out-dir dist/component-c` 等。
- **交付集合 A**：project-a 交付 project-a、component-a、component-b 三个独立 wheel，**不构建 / 不交付 component-c**；project-b 交付 project-b、component-a、component-c。project-a 的 wheel 不自包含闭包；部署时需同时安装该集合的三个 wheel，不要声称单个 project wheel 含构件。
- `uv.lock` 由 uv 生成并共享；脚手架不写锁，也不运行构建。sdist 如出现，不是“project 内包含闭包构件”的证据；验证只看 `.whl` 的成员路径。
- 离线环境：若本地已有解释器与 `uv_build` 缓存，测试可优先带 `--offline` 执行这些命令；缓存不足属于环境缺口，不得伪造成通过。
