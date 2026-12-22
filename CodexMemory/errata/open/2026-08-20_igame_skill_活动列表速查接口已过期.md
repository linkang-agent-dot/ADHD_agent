# igame-skill 活动列表速查接口已过期

- 日期：2026-08-20
- 现象：按 SKILL.md 的 activity/activityList/getList 执行 describe，CLI 返回接口不存在。
- 根因：本机 iGame OpenAPI catalog 已改版，SKILL.md 常用接口速查未同步当前路径。
- 处理：先用 igame-query.js ls activity 展开当前接口目录，再对实际存在的只读列表接口 describe/read；不凭旧路径直接调用。
- 状态：已修正

- 再犯 2026-08-20：按SKILL常用接口 activity/activityList/getList 调 describe 返回接口不存在

- 再犯 2026-11-02：按SKILL速查describe activity/activityList/getList返回接口不存在；相邻skill无scripts目录

- 再犯 2026-11-06：按igame-skill速查调用describe activity/activityList/getList及player/playerInfo/getPlayerInfo，均返回接口不存在

- 再犯 2026-11-16：describe player/playerInfo/getPlayerInfo返回接口不存在

- 再犯 2026-12-14：igame-x3-activity-deploy的description未引号包裹触发词冒号
