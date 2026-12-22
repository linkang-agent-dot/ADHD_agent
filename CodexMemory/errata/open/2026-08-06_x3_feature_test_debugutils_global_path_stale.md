# x3-feature-test 引用的 DebugUtils 全局路径已失效

- 日期：2026-08-06
- 任务：修复并通过 MCP 验收航海之路随机奖励 BUG。
- 现象：按旧惯例读取 `C:\Users\linkang\.claude\skills\DebugUtils\SKILL.md` 失败。
- 根因：DebugUtils 当前随 X3 工程维护在 `C:\x3-project\.claude\skills\DebugUtils\`（Codex 镜像在 `.codex\skills`），不在用户全局 skills 根。
- 处理：用 `rg --files` 定位真实入口，后续从工程内路径读取。
- 状态：open。

- 再犯 2026-08-12：纪念卡配方检查正常返回0条，但随后两个rg DebugUtils路径均零匹配，复合命令exit1。

- 再犯 2026-08-12：按reference_x3_unity_mcp中的 .claude\skills\DebugUtils\scripts\client.py 路径调用时目录不存在。

- 再犯（由 2026-08-12_跨skill引用文件路径误取DebugUtils目录.md 合并，2026-08-12）

- 再犯 2026-08-14：按知识库示例调用 C:\\Users\\linkang\\.claude\\skills\\DebugUtils\\scripts\\client.py 失败，实际脚本仅存在于现有项目 worktree 内。

- 再犯 2026-08-17：client.py被解析到C:\x3-project\client\.claude导致文件不存在

- 再犯 2026-08-21：多份 x3-feature-test 参考文档已成功读取，但末尾查找 DebugUtils 文件名零匹配返回 exit 1，使整次复合调用显示失败。

- 再犯 2026-08-25：rg同时读取SKILL、GenCSharp.py和不存在的local.json，返回路径不存在错误

- 再犯 2026-08-31：修改 C:\x3-project 时使用 ../x3-project，实际解析为 C:\Users\x3-project，补丁未执行

- 再犯 2026-09-01：按 SKILL 文案读取 C:\x3-project\x3-gm-commands.md 报路径不存在。

- 再犯 2026-10-30：用户连续追问是否会验证和录屏格式，明确本轮不是截图而是真录屏，要求写进流程skill。

- 再犯 2026-11-02：给弹珠修复worker派单时包含commit和MR，worker读仓库CLAUDE后指出提交一律由用户进行

- 再犯 2026-11-04：读旧D:/X3Worktrees/bf-slot-r5和global x3-config-mr/merge路径不存在

- 再犯 2026-11-05：读取Users linkang .claude quality-gate numerical-checklist不存在

- 再犯 2026-11-12：C:/x3/gdconfig/scripts/x3_skill_merge.md已不存在
