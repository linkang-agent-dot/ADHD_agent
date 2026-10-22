# igame-skill 活动列表速查接口已过期

- 日期：2026-08-20
- 现象：按 SKILL.md 的 activity/activityList/getList 执行 describe，CLI 返回接口不存在。
- 根因：本机 iGame OpenAPI catalog 已改版，SKILL.md 常用接口速查未同步当前路径。
- 处理：先用 igame-query.js ls activity 展开当前接口目录，再对实际存在的只读列表接口 describe/read；不凭旧路径直接调用。
- 状态：已修正

- 再犯 2026-08-20：按SKILL常用接口 activity/activityList/getList 调 describe 返回接口不存在
