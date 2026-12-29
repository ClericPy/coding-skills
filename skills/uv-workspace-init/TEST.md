# uv-workspace-init 人工核对清单

人工评审 / 验收时逐条核对；不是自动化测试，自动回归见仓库根 `tests/test_uv_workspace_init.py`。

## 1. 触发范围

SKILL 的 `description` / `何时使用` 是否以 CBSD（基于构件的 Python monorepo / 构件化开发）为主、纯 uv workspace 为实现；是否明确排除普通 FastAPI / CLI 单应用或单包初始化、已有项目迁移、安装工具链与联网构建；frontmatter 无 `license`、无 `disable-model-invocation`，version 为 1.0.0。

## 2. 先确认再计划

SKILL 流程是否要求确认 target、说明固定 3 构件 + 2 项目 starter；是否先 `--help` 再 `--dry-run` 展示 15 文件计划，并在用户明确确认后才去掉 `--dry-run` 实际写入；不能未确认先写盘。

## 3. 目标保护与不越界

SKILL / boundaries 是否规定只写用户确认的 target 内、不覆盖已有文件或非空目录、不删除 / 移动 / 合并；拒绝时 exit 2 且不写盘；写入失败回滚且不留下半成品；不创建父目录、不写 target 外。

## 4. 构件与依赖边界

文档是否写清：根只声明 workspace members、无根级 `[tool.uv.sources]`；每个 component / project 独立 pyproject + src，目录名 == `[project].name` 且导入名连字符转下划线；component 是可复用构件，project 只组合实际使用的构件并承载入口 / 适配；项目级 `{ workspace = true }` 显式且只列实际组件；构件间依赖同法声明、无环、构件不依赖 projects、无第三方依赖起步；入口只在 project `src`；共享根 `uv.lock`；无自定义 build backend / 钩子。

## 5. 不默认副作用

SKILL / boundaries / README / TEST 是否声明不联网、不装包、不默认 `uv sync` / `uv build`、不 commit / push、不生成锁；脚本是否先 `--help`、默认不读源码，调用是否为 `$SKILL_DIR` + `uv run --no-project` 而非相对路径；用户要求覆盖 / 联网 / 构建 / 提交时是否停手不绕过。

## 6. 验证与交付口径

文档 / README 是否写清正确顺序：`uv sync --package project-a` → `uv tree --package project-a` → 正反 import 与入口验证；project-b 对称；是否明确普通 `uv sync` 会装全部 5 个成员、不能作隔离证据；是否写清 project wheel 只含自身包，交付集合是 project-a / component-a / component-b 三个独立 wheel、不构建 / 不交付 component-c，且不称 wheel 自包含闭包。

## 7. 黑盒与参考读取

SKILL 是否写清何时读 `references/workspace-concepts.md`、`references/verification.md`、`references/boundaries.md` 与本 `TEST.md`，不让模型一次全读；是否保留与实现一致的脚本参数 / 输出约定；是否没有旧方向名称、配置、命令、致谢或参考仓库链接。
