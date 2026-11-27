草案

# QA 终验口径（提交前一次终验，按两技能契约）

## 为什么

用户口径：一轮需求全部开发完成后、**提交前做一次终验**，不要「开发一步验一步」「每个提交验一次」。现 QA core 自造了 `blocker / should / nit` 三档与「两轮封顶」，与 `code-review-expert`（Blocker/Major/Minor、≥80% 置信度）和 `yyyyy`（三态 + 第 6 步存档清理）两套契约对不上；档位是私货、轮次是私货，最终结论无法与技能原文对齐。另：两个技能都吃 token，所以只在终验用。

## 现状（REALITY）

- REALITY: 自造档位 finding `定级：blocker｜should = Major｜nit` 与两技能契约不一致 `skills/role-factory/references/roles/QA.md:16`
- REALITY: 自造轮次 finding「两轮封顶，第三轮不开」无出处，技能里两处都没有轮次上限 `skills/role-factory/references/roles/QA.md:18`
- REALITY: 轮次衍生 finding 闸门「不计入评审两轮」、范围「第 1 轮审全量 diff」、停「两轮已满」、交棒「两轮结束只剩 nit」共 4 处随轮次一起失效 `skills/role-factory/references/roles/QA.md:6,24,31,32`
- REALITY: 终验时机 finding QA core 无「提交前一次终验」与「禁止逐步验」的时机句，只有硬边界与流程 `skills/role-factory/references/roles/QA.md:1-32`
- REALITY: 存量 nit 措辞 finding 硬边界 2「只挑 nit 视为没找到」`skills/role-factory/references/roles/QA.md:10`
- REALITY: 阶段表 finding「评审 → PASS → 提交」已隐含提交前验收，但未写「只做一次」`skills/role-factory/references/flow.md:146`
- REALITY: TEST.md 无终验核对项 finding 现有 12 条只核交付形状与字数，不核验收节奏 `skills/role-factory/TEST.md:16`
- REALITY: 两技能契约 pass `code-review-expert` 七维度 + T1–T7/P8–P25 + ≥80% 置信度 + Blocker/Major/Minor `skills/code-review-expert/SKILL.md:17,54,73`；`yyyyy` 三态 + 第 6 步存档清理 `skills/yyyyy/SKILL.md:34`
- REALITY: CONTRIBUTING 无节奏 finding 全文只写点名唤醒，无验收时机或档位句 `CONTRIBUTING.md:51`（故不改）

## 应然

1. **时机**：一轮需求全部开发完成后、提交前做一次终验；禁止「开发一步验一步」「每个提交验一次」。唯一例外：Blocker 修完做单点确认，不重开全审。
2. **判据两段**：`[[code-review-expert]]` 出问题清单（七维度 / T1–T7 / P8–P25；Blocker·Major·Minor；只报 ≥80% 置信度）；`[[yyyyy]]` 判放行（三态；第 6 步存档清理**必须真的执行**，口头「通过」不算）。
3. **删私货**：删 `blocker / should / nit` 三档与「两轮封顶」，改为按两技能契约表述。
4. **成本**：两个技能都吃 token，只在终验加载；实现过程中不加载。

## 落点清单（行级，交 DevOps）

1. `references/roles/QA.md:4` 后新增时机段（一句时机 + 一句禁止 + 一句成本理由）。
2. `QA.md:6` 删「不计入评审两轮」，改「闸门按 `[[yyyyy]]` 自身流程走」。
3. `QA.md:10` 「只挑 nit」→「只挑 Minor」。
4. `QA.md:12` 「不因轮次压力放行 blocker」→「不因终验时限放行 Blocker」。
5. `QA.md:16` 定级行改为「按 `[[code-review-expert]]` 的 Blocker / Major / Minor；只报 ≥80% 置信度」。
6. `QA.md:18` 整行替换为「收敛：一轮终验；Blocker 修完只做单点确认，不重开全审；剩余 Blocker 只上报」。
7. `QA.md:24` 「第 1 轮审全量 diff」→「终验审全量 diff」。
8. `QA.md:31` 停的条件删「两轮已满」，留「Blocker 遗留、覆盖不完整需重跑、需用户拍板」。
9. `QA.md:32` 交棒「两轮结束只剩 nit」→「终验只剩 Minor」。
10. `TEST.md:16` 后新增第 13 条：终验时机 + 两技能契约 + 无私造档位（核对原文见下）。
11. `references/flow.md:146` 评审行补「（提交前一次终验，不逐步验）」；`flow.md:58` §5 标题不动。
12. `SKILL.md:50`、`CONTRIBUTING.md` 无相关行，不改。
13. 重跑 `build_roles.py` 生成 `TEMPLATE-roles.md`（QA 摘要未变，仍应二次无 diff）。
14. `CHANGELOG.md` 记 `fix:`，字数前后实测（UTF-16 码元），QA core 预计净减。

## 判定（J1–J9）

- J1 `QA.md` 含「提交前」「一次」「不逐步」三个意思的时机句 ≥1 行，且含成本理由（token）。
- J2 `grep -n "两轮\|轮封顶" skills/role-factory/references/roles/QA.md` 为 0。
- J3 `grep -n "should\|nit" skills/role-factory/references/roles/QA.md` 为 0。
- J4 `QA.md` 明写按 `code-review-expert` 的 Blocker/Major/Minor 与 ≥80% 置信度。
- J5 `QA.md` 明写 `yyyyy` 三态，且「第 6 步存档清理必须真的执行，口头通过不算」。
- J6 `QA.md` 含「Blocker 修完只做单点确认，不重开全审」。
- J7 `TEST.md` 新增第 13 条，含时机 + 两契约 + 无私造档位三项核对。
- J8 `flow.md:146` 评审行含「提交前一次终验」；`validate.py --strict` 0 error 0 warning；`test_verify.py` 60 OK(3 skipped)；`test_install.py` 6 OK；`build_roles.py` 二次运行无 diff。
- J9 `TEMPLATE-roles.md` 只是重生成，QA 摘要（首个正文行）未被改动。

## 字段与篇幅影响

`QA.md` 删「两轮封顶」等约 40 字、加时机段约 70 字，预计净增 ≤40 字；按 TEST.md 第 10 条先删等价条款（第 6 条整行替换已删本轮次表述），净增须在 CHANGELOG 写明实测值，必要时按用户点名豁免口径处理（本次为用户点名口径，可在条目里注明）。

## 分档与批次

A 档偏 B：9 处行级改、2 文件 + 生成物，authored ≈60 行、不碰接口语义 ⇒ 判 **A 档**（≤100 行、≤2 文件：`QA.md` + `TEST.md`，`flow.md` 一句另计 ⇒ 实为 3 文件，按 B 档走登记，但不需六问逐条问用户）。单批，回退 `git checkout -- skills/role-factory`。

## 失败模式 / 回滚

`QA.md` + 时机段后 description 摘要仍取首个正文行，摘要不变；若误移到新加段落导致摘要变化，`build_roles.py` 生成的 description 会变，`validate.py` 报 TEMPLATE 不一致 ⇒ 重跑脚本并核对摘要。回滚一条命令。

## 依赖与顺序

本 Spec（专家）→ 总管核 → DevOps 落地 + 跑门禁 → QA 终验（按本 Spec 即首次实操）。

## 待决

无。若 DevOps 认为「A 档却改 3 文件」应记 B，按 B 登记即可，不影响交付内容。

## 六问

1 真需要吗：是，QA 现有档位与轮次无出处，结论不可复核。2 边界：只改 role-factory 文本与生成物。3 能否更小：已压到 9 处行级改。4 失败会怎样：摘要漂移 ⇒ validate 报错，重跑脚本即复原。5 有无现成做法：直接采用两技能既有契约，不自造。6 谁验收：总管核，DevOps 落地，QA 终验，结论只认 QA / 接管人 / 用户。