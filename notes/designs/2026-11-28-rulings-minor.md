草案

# 两处 Minor 裁定（emoji 口径、单一真源例外）

## Minor-1：emoji 口径不一

- 冲突两处：六份 core 写「emoji 只在能分辨状态或分组时用」`skills/role-factory/references/roles/QA.md:29`（另五份 `助理.md:17`、`DevOps.md:29`、`专家.md:46`、`总管.md:34`、`BotBuilder.md:25` 同句）；基线写「状态、分组或优先级」`TEMPLATE-AGENTS.md:63`。
- 裁定：**改基线一处**，core 全不动。理由：改 core 要动 6 处、每处 +4 字，直接撞 `TEST.md:14` 的「净增须先删等价条款」，而基线这句话改一次即统一；且「优先级」在 core 语境里已由「状态」覆盖（🔴 高优即状态），丢掉它不损失判据。
- 可粘贴原文（替换 `TEMPLATE-AGENTS.md:63` 整行）：

```
- **可读性**：emoji 只在能一眼分辨状态或分组时用（如 🟢 🔴），不堆装饰、不当标题符号；符号不替代文字结论。
```

- 备选（不推荐）：改 6 份 core 为「状态、分组或优先级」——口径统一方向相同，但要 6 处编辑 + 24 字净增，须逐条删等价条款。
- 判定：`grep -rn "或优先级" TEMPLATE-AGENTS.md` 为 0；`grep -rn "状态或分组" skills/role-factory/references/roles/` 仍 6 处。

## Minor-2：单一真源与 core 自包含冲突

- 冲突两处：硬规则 6「同一内容只写一处…正文一律不复制」`CONTRIBUTING.md:32`；同一句「可读性…emoji…」在 6 份 core + 基线共 7 处各写一遍（见上）。
- 裁定：给硬规则 6 加例外句，不改规则本身。理由：`references/roles/*.md` 是**按原文粘贴进 Bot**的单角色指令，抽共享块会让按原文建的 Bot 缺约束，`build_roles.py` 也不生成 Bot 指令、补不回来（脚本头已写明「重复是必要的」`skills/role-factory/scripts/build_roles.py:7-9`）。
- 可粘贴原文（接在 `CONTRIBUTING.md:32` 该条末尾）：

```
例外：`references/roles/*.md` 是自包含的单角色指令，同一约束按需在各角色里各写一遍不算复制；只要求同一角色内不重复，`TEMPLATE-roles.md` 仍禁止手改。
```

- 判定：`grep -n "自包含的单角色指令" CONTRIBUTING.md` ≥1；硬规则 6 其余文字不动。

## 落点与顺序

两处都是一行级编辑，`CONTRIBUTING.md:32` 与 `TEMPLATE-AGENTS.md:63`；与 QA 终验 Spec 无依赖，可并入同一次提交，但须分两条记录（`fix:` 文档口径）。回退：`git checkout -- TEMPLATE-AGENTS.md CONTRIBUTING.md`。