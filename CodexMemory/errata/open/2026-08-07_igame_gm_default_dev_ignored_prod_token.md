# iGame GM 默认 dev 与正式服目标不一致

- 日期：2026-08-07
- 任务：给 1460 等正式服玩家批量下发 `GMAddSubActivityProgress`。
- 现象：首次按 `igame-gm-send` 的“未指定环境默认 dev”执行，12 条均返回 401；随后发现 `.igame-auth.json` 是仍有效的 prod 凭证（JWT `systemId=101`），目标服也属于正式环境。
- 根因：只套用了 skill 默认环境，没有先用 auth 的 `systemId` 和目标服语境复核真实环境；把 prod token 发往 dev 网关自然返回 401。
- 处理：确认 prod 网关为 `webgw-cn.tap4fun.com` 后，先提交 1 条金丝雀，再按用户确认补齐剩余 11 条；共生成正式服待审批单 4422–4433。后续批量 GM 在未显式写环境时，先解 JWT 的 `systemId`（101=prod、7=dev、44=beta）并结合目标服判断，不能只依赖默认值。
- 状态：open

- 再犯 2026-08-13：读取 x3-translation SKILL 时对 shell_command 返回值做对象解构，输出被拆为逐字符 JSON

- 再犯 2026-08-26：在 Editor 根按端口正则搜索时命中单行巨型 _script_index.json，输出 15 万 token 被截断。

- 再犯 2026-08-27：已检测 .igame-credentials-dev.json 不存在，复合命令仍继续执行 igame_activity.py 并 FileNotFoundError

- 再犯 2026-08-27：使用 .igame-auth-dev.json 调 activity/submit 返回 HTTP 401 Unauthorized

- 再犯 2026-08-28：按igame-skill常用接口表调用player/playerInfo/getPlayerInfo，工具返回接口不存在
