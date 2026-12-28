---
name: <skill-name>
description: "<这个技能做什么、什么时候该用它>"
# 仅允许用户手动调用时，打开下一行；需要被模型自动触发时，删除该行并在 description 里写清触发场景
# disable-model-invocation 是 Claude Code 扩展字段；其它 harness 不保证识别，可能忽略后自动触发——有副作用的动作靠用户确认 / 权限 / 门禁，不靠该字段
# disable-model-invocation: true
metadata:
  version: "1.0.0"   # 随技能内容改动递增（X.Y.Z）
---

# <技能标题>

<一到两句话说明这个技能要达成什么、交付什么。>

## 何时使用

- <触发场景 1>
- <触发场景 2>

## 步骤

1. <第一步>
2. <第二步>

## 引用文件

<!-- 只有真实需要时才创建 references/ 或 scripts/，并在此写明「何时读取 / 何时调用」；
     用不到的整行删掉。`<...>` 占位符不会被自检判为死引用，但正式技能里应替换成真实文件名 -->

- 详细规则 → `references/<name>.md`（按需创建，用不到就删掉本行）
- 辅助脚本 → `scripts/<name>.py`（按需创建，用不到就删掉本行）

调用脚本**必须用绝对路径**（Bash 的 cwd 是用户项目目录，不是技能目录），指令里禁止写 `python scripts/<name>.py` 这种相对路径：

```bash
SKILL_DIR="${ZCODE_SKILL_DIR:-${CLAUDE_SKILL_DIR}}"   # 由 harness 展开自己的技能目录变量；都未展开时直接填本技能 base directory 的绝对路径
uv run --no-project "$SKILL_DIR/scripts/<name>.py" --help
```

`uv run --no-project` 自带 Python，一条命令跨全平台，不必为不同系统各写启动器；uv 不可用时才退回系统解释器（Windows 用 `py -3`，其他系统用 `python3`）。
