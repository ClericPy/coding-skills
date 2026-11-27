# 设计落盘索引

B/C 档改动的 Spec 落在这个目录，命名 `<YYYY-MM-DD>-<slug>.md`；首行写状态，取值固定四个：`草案` / `待评审` / `已定稿` / `已作废`。

加一份就往下表加一行；状态变了改一行，不另起文件。作废的保留，别删——下游可能引过它的原文。

| 日期 | 主题 | 状态 | 指针 | 备注 |
| --- | --- | --- | --- | --- |
| 2026-11-28 | role-factory 一次建全团队（默认总管+助理+BB、项目加专家/DevOps/QA、通用与项目分组、语言白名单、频道默认不建、字段完整性） | 已验收 | [2026-11-28-role-factory-full-team.md](./2026-11-28-role-factory-full-team.md) | B 档；4 项已拍板；QA 判 PASS（head 0e0f5ce）；nit 与 Major/Minor 收口至 54b4d66，未 push |
| 2026-11-28 | QA 终验口径（提交前一次终验，按 code-review-expert / yyyyy 两技能契约，删自造档位与两轮封顶） | 已定稿 | [2026-11-28-qa-final-review.md](./2026-11-28-qa-final-review.md) | A 档但改 3 文件；J1–J9 已自检，已实现并验收（head 5a8823f；extended/QA.md 同步在后一笔） |
| 2026-11-28 | 两处 Minor 裁定（emoji 口径改基线一处；CONTRIBUTING 硬规则 6 加 core 自包含例外） | 已定稿 | [2026-11-28-rulings-minor.md](./2026-11-28-rulings-minor.md) | 行级编辑，已实现并验收（head 5a8823f） |

索引随仓库走；`notes/designs/` 下的具体 Spec 默认不入库，所以表里的指针可能只在本机存在——换机前自己迁移。