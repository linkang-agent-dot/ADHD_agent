# DLC 推进 bot 记忆
- 2026-12-21 新建：本人要求真机 DLC 检查发现的问题自动修、beta DLC 持续推进，交给 Agy（「agy的一致性比较好」）；阻塞必须第一时间写进 summary 首行并用 ask 交棒（会推钉钉）。

- 2026-12-21 C040 beta DLC推进：本机 ~/.claude.json 和 ~/.cursor/mcp.json 均未配 mcp-tgs-*，旧 ~/.mcporter/mcporter.json 里有本人的 mcp-tgs-beta key（5815bb26-b74c-4bb9-8e0d-9ede43645960），设环境变量 TGS_MCP_CONFIG 可直接被 tgs-mcp-call.js / update-dlc.js 复用，但登录态过期仍需本人浏览器点 SSO 授权。
- 2026-12-21 C040 beta DLC推进：iOS beta DLC 在 GitLab CI job 名为 publish_ios_dlc_backup（非 publish_ios_dlc_m4），本次查到最新 master fd2e8a6e 产出 0.10.4145 且 beta CDN 全 200。
- 2026-12-21 C040 跨年折扣冲突排查：不同 cfgId 共用 ItemRecycle 折扣券（如 103747 与 103748 共用 1278/1279）并发时有 2 处代码级冲突：① ActivityMeta.HasOtherRunningInstanceOfCfg 只按同 cfgID 判重，先结束的一轮会触发 RecycleActivityItem 清零全部共用券；② GiftMeta.CouponRebate.FindRunningCouponRebateActivity 取最早结束的活动记账返券次数。正式服严禁重叠开，测试服若要测返券上限或临近旧轮结束时间需先下掉旧轮。

- 2026-12-22 C040 beta DLC推进：beta entrance 中线上安卓主力母包 com.a3.tavernlegend.googleplay cv=0.10.5133 对应条目 id=292；另通过 iGame 执行只读 GM printserveractivitybycfgid 查活动实例时必须传 playerIds（如 16809），不传会回 entity is not existed(errCode=21)。
