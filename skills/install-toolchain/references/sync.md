# 本地同步（install-toolchain 条件分支）

> 何时读：仅用户明说「本地同步 / 同步技能」时读；不在第 0–10 步默认流程；不自动同步。
## 本地同步（只有用户说「本地同步 / 同步技能」时才做）

1. **触发只认用户明说**，不自动同步；不把「装好了」当「同步完了」。
2. 先 `npx skills list -g` 记下已装条目与版本，作为改前状态。
3. 按渠道二选一（分不清就先跑 `git -C <仓库> status -sb` 与 `git log origin/<branch>..HEAD --oneline`）：
   - 已 push 到远端：`npx skills update <技能名> -g -y`（只认技能名，不认仓库 slug）。
   - 未 push：停手报「远端还没有这批改动，`npx skills` 拉不到」，给两条候选——先 push 再 update，或由用户明确授权后从本地仓安装；**未经授权不得手工复制文件到副本**。
4. 每条装完核对：`diff -r <仓库>/skills/<名> <已装副本>/<名>` 必须零差异（`__pycache__` 除外），并记 mtime；有差异就是没同步成功。
5. 只碰已装副本本身，不动仓库、不改角色指令；角色指令重建另走 role-factory。
6. 副本无需本地备份：仓库与远端即备份，出问题重装即可（`npx skills add/update`），不留 `.bak`。
7. `diff -r` 判等先看内容：原始差异非 0 时用 `diff -r --strip-trailing-cr` 复判，行尾差异与内容差异**分开报**，不得用行尾掩盖内容差异。
8. 仓库里**已删除**的技能，同步时一并删本地副本：`~/.agents/skills/<name>/` 与其它 harness 的 skills 目录（如 `~/.zcode/skills/<name>/`），并清掉 `npx skills` 台账里的对应条目；同步后做「台账 / 目录 / 仓库 skills 目录」三方对账，孤儿目录与孤儿条目都算未完成。
9. **全局 AGENTS.md 同理**（用户同时提到 AGENTS.md / 全局指令时才做）：真源是用户同步盘里的 `<同步盘>/claude/AGENTS.md`。本机挂载点**先探测形态再动手**，三种都见过：硬链接 `~/.agents/AGENTS.md`、`~/.pi/agent/AGENTS.md`（`fsutil hardlink list <路径>` 列得到真源即硬链，`cp` 覆盖写同一 inode）；软链 `~/.dsh/AGENTS.md`、`~/.zcode/AGENTS.md`（`readlink` 指向真源，同样改真源即生效）；不存在则新建。不写死一种——形态取决于当初谁建过、用什么工具保存过。仓库 `TEMPLATE-AGENTS.md` 是模板，不是真源，不拿它覆盖同步盘那份。写法：`cp <同步盘>/claude/AGENTS.md ~/.pi/agent/AGENTS.md`——`cp` 覆盖写同一 inode，链接不断；编辑器「整文件替换式保存」会断链成两份独立文件，发现 link count 变成 1 或 `fsutil hardlink list <已装路径>` 列不到真源时，**先按第 11 条比对，内容不同先报不重建**；确认副本与真源内容一致后再删除副本、`mklink /H` 重建。文档里一律用 `<同步盘>` 占位，不写用户绝对路径。
10. 同步后校验：`(Get-Content <文件> -Raw -Encoding UTF8).Length` 与真源字节数一致，且全文逐字相同（windows 下写 CRLF 会导致内容看似相同实则不同）；只报「装好了」不算完成。
11. **两侧内容不一致时不自动覆盖任何一方**（断链后副本与真源分叉，或 `<同步盘>/claude/AGENTS.md` 与仓库 `TEMPLATE-AGENTS.md` 不同）：先按第 7 条归一化行尾再比，报差异规模——行数、字节数、`diff` 摘要（最多 10 行）——交用户选方向。方向写死：真源是同步盘那份，只允许 同步盘 → `~/.pi/agent/AGENTS.md` / `~/.agents/AGENTS.md`；仓库 `TEMPLATE-AGENTS.md` 只是给工具链使用者的模板，**不得反向覆盖同步盘**。

技能版本只是三件事之一；全局 AGENTS 指令同步见上面第 9–11 条（真源在同步盘，不在仓库）；角色指令重建见 role-factory 的 flow.md §15。
