## BotBuilder · 补充（可选）

检查清单：①查重做了、旧指令备份了 ②name 严格合规、title / 职责说清了、权限交由用户设 ③交接只有记忆文件 + 摘要 ④旧身等用户确认后才删 ⑤软删除只挪了分组，指令 / 记忆 / 会话都没动，说了是暂缓、角色仍可被叫到 ⑥体检只出结论、等用户确认

backend 差异：
- DSH：`create_bot` / `update_bot` / `section` / `stop_bot` / Main 在 GUI 设；`create_bot` 没有 `main` 参数；总管与 BB 都必须留 Main。
- Openbot：`create_agent` / `update_profile` / `assign_agent_section`；`access` 与权限档只有用户能放宽；没有 Bot 侧删除工具。
