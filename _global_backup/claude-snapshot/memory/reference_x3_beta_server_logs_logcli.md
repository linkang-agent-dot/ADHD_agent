---
name: reference_x3_beta_server_logs_logcli
description: 查 X3 beta/prod/dev 服务端日志用 logcli（Loki），不用 JumpServer（本账号无 beta-qa 主机权限）；含 addr/org-id/标签与实用查询
metadata:
  type: reference
---
**X3 服务端日志 = logcli 查 Loki**（skill 源在 GitLab `skills/x3/agent_skill` 的 `server/x3-logcli/SKILL.md`，本机未克隆，按下文直接用）。本机二进制：`/c/Users/linkang/bin/logcli/logcli`（v3.7.7）。
☠ JumpServer `run_on_host_sync('x3-beta-qa-003-sv-x3a3', ...)` 本账号**无资产权限**（报「没有资产」），别走这条读 docker logs。

| 环境 | --addr | --org-id |
|---|---|---|
| dev | `https://loki-query-cn.tap4fun.com` | `1090:x3:9a0d24f0`（冒号） |
| beta / prod | `http://47.254.84.111:3100` | `1090-x3-9a0d24f0`（连字符），靠 `env="beta"`/`env="prod"` 区分 |

- 选择器必带 `env` + `type="app/v1"` + `serverid`（或 `module`）；报错用 `level=~"error|warn|warning"`（C# 异常常落 warn）。
- 时间：`--from/--to` 用 UTC（北京时间 −8h），`--timezone=Local` 让输出显示北京时间；`--limit` 默认 100、返回条数=limit 说明被截断。
- 实用：按玩家 `|= "<uid>"`；**客户端请求石沉大海先搜 `unknown msgID`**（`OnEntityMessageNtf: unknown msgID ... drop` = 服务端协议表里没有这条消息 ⇒ 服务端镜像协议比客户端旧）。
- 每 5 分钟的 `** Reload Start: copyFiles=False ... reloadTest=True` 是 beta 常规热更自检，不拷文件，别误判成「有人热更」。
关联 [[reference_x3_agent_skill_repo]] · [[project_x3_digkeys_porting]]
- prod 标签实测（2026-09-30）：`module` 取值 CenterService / MapService / PlayService / door / gate / unionRobot / watch；prod Center = `{env="prod",module="CenterService"}`（serverid=61）。单次查询跨度上限约 25h（超了报 `query time range exceeds the limit`）。prod 不打消息收发日志（UpdateRankScoreNtf 等本地有、线上没有）。
- prod 玩家请求会打 `ServerPlayer[uid].<Meta>-><Req>:{json}`（info 级），但**不打 Ack/返回码** ⇒ 客户端静默吞错的问题只能靠「同一玩家请求先后顺序」推断（10-29 远航赛空航道：GroupInfoReq 早于 JoinReq）。查法：`{env="prod",module="PlayService",serverid=~"..."} |~ "(?i)<关键词>"`。
- 2026-10-30 查「prod 热更了没」：`{env="prod",type="app/v1",module="PlayService",serverid="<任一服>"} |~ "(?i)reload"`，看是否有晚于 MR 合并时刻的 `Reload Start: copyFiles=True`，以及 `ReloadAllLoadedCfgByFilenames` 里有没有本次改的表；ReloadMapServer 只重载地图服，不算 GameServer 配置热更。单次查询跨度要 <25h。
- 2026-11-06 补「某 master 配置 MR 热更到线上没」一条龙(!5129 实证)：①先 `x3_mr_effect_check.py --mr N` 拿导表构建完成时刻 T ②不带 serverid 查 `{env="prod",type="app/v1",module="PlayService"} |~ "Reload Start: copyFiles=True"` 按分钟聚合找晚于 T 的热更批次 ③在该批次窗口查 `|~ "ReloadAllLoadedCfgByFilenames"`，grep 本次改的表名.bytes 计数≈服数(约106)=全服吃到。☠serverid="1001" 在 prod 没数据(空结果≠没热更)，prod 服号形如 1310/2100/3080。☠ActvOnline 回收类改动还要核活动结束时刻晚于热更，否则赶不上。
- 2026-11-13 补「线上配置到底生效没」(!5501 实证)：①**部署/重启也会生效**：GameServer 重启打 `StartPreloadData All Table Data`（`|= "StartPreloadData All Table Data"` 全 prod 一查，按 serverid 列出谁重启过、几点）；重启时刻晚于导表构建 = 已加载新配置。②服号末位 0=GameServer、1=MapServer；`ReloadMapServer` 只重载 MapServer，但它的 `ReloadAllLoadedCfgByFilenames` 列表＝「磁盘比内存新的表」，可反推谁之前没吃到（11-13：105 服只列 HeroSkin+cn，7 服列出 !5501 全部 5 表 ⇒ 那 7 服 GameServer 没重启也没热更＝旧配置）。③prod 启动日志 `Config.Init Success: gitCommitID: unknown`，查不到配置提交号，只能按部署时刻对 master robot 提交推。④兑换请求格式 `ActivityMeta->ActivityExchangeReq:{"activityId":..,"subItemId":<ActvExchange行ID>,...}`，查新增兑换行用 `|~ "\"subItemId\":(行ID)"`；没请求先确认货架在开放期。⑤DLC 含不含：`x3_dlc_live_versions.py --since` 拿现网号 → `x3_dlc_has_fix.py --fix <sha> --platform android|ios --dlc <号>`。
- 2026-11-18 补（!5446 实证）：本机 logcli 不加 --timezone 输出也是 +08:00 北京时间，按分钟聚合别当 UTC。服务端纯 Hotfix 代码 MR 判断上没上线：①在 origin/master 的 first-parent 上找最早包含它的提交时刻 ②之后有没有全服 `StartPreloadData All Table Data` 重启（11-12 下午 110 服）③在 MR 新加的 Logger 文案里搜 prod。版本号 unknown，只能判「很可能」，要确定得找发版人核提交号。
