# 玩家2077865万圣弹珠：Jira / AICS / 客服群只读核查

本次受众最关心：这是不是已有内部修复、奖励是否核实、客服是否真正闭环。

**结论：同一玩家同一问题已有内部修复记录；客服原单存在后续，且未见向玩家同步11月2日修复结论。玩家明确说不知道奖励是否发放，不能把重载后残球消失当成奖励正常。**

查询时点 UTC `2026-11-05T06:32:44.182307+00:00`。AICS 原单状态为 `WAITING_CUSTOMER_REPLY`；这是接口查询时点状态。玩家提出 close ticket 不等于平台已经关单。未见同步结论仅针对本次读取的原单和指定客服群，不断言其他渠道绝无通知。

## 客服闭环证据（先读）

原单 [6ae536b8f46a026610984a0e](https://igame.tap4fun.com/#/aics/all?ticketId=6ae536b8f46a026610984a0e&gameId=1090)，设备信息确认 userId=2077865、serverId=2290、Android、版本0.10.4654.4690。原件 `aics_6ae536b8f46a026610984a0e.json`，下表 id 可直接查 messages_response.data。

| UTC | 北京时间 | 消息ID | 发件角色/平台署名 | 原文/要点 |
|---|---|---|---|---|
|10-31 00:32:46.650|10-31 08:32:46.650|b462ef2e-f9cd-4c90-bf2e-7be350604ded|PLAYER/玩家|it appears some of the pinballs  got stuck in the bottom left corner that did go throw a gate.|
|10-31 00:34:38.437|10-31 08:34:38.437|f8f3ab4e-9231-430f-9778-2f50f3831134|PLAYER/玩家|today roughly 5 minutes ago. they appear to be stuck and not moving.|
|10-31 02:02:54.042|10-31 10:02:54.042|6ae54c4ef46a026610985f58|CUSTOMER/姚元超|Thank you for the screenshot. We are checking both the marbles remaining on the board and whether the round settles correctly. If this happens again, please record the board and counters for about 15 seconds, then leave and reopen the event. Let us know whether the stuck marbles disappear and whether the round's rewards are credited. This will help us distinguish a display problem from a round that has not settled.|
|10-31 04:31:18.993|10-31 12:31:18.993|c8473842-f617-4614-8fd3-a11c71f3f50a|PLAYER/玩家|the marble was gone after reload, I don't know if the reward happened or not|
|10-31 08:18:16.127|10-31 16:18:16.127|6ae5a448f46a02661098c68a|CUSTOMER/黎茂松|内部备注：粘贴弹珠及弹珠币资产流水；属于客服转录，不代替本轮BI独立核证。|
|10-31 08:21:45.440|10-31 16:21:45.440|68e443ea6a4f4787a43edd442f19ba57|CUSTOMER/黎茂松|Dear player, thank you for your patience; the development team is still looking into your issue.|
|11-01 09:39:33.016|11-01 17:39:33.016|a9790ee596384820ad3d287f8ed0cccf|CUSTOMER/黎茂松|Dear player, thank you for your patience; the development team is still looking into your issue.|
|11-02 11:30:02.080|11-02 19:30:02.080|ebd8b5067c1543859b7994c810215914|CUSTOMER/黎茂松|Dear player, thank you for your patience; the development team is still looking into your issue.|
|11-03 11:34:30.230|11-03 19:34:30.230|0b0156255cff48a8bfff202fc9c6b2c6|CUSTOMER/黎茂松|Dear player, thank you for your patience; the development team is still looking into your issue.|
|11-04 15:09:00.896|11-04 23:09:00.896|f2f0e0d98c614b5982aacd1aa235b794|CUSTOMER/黎茂松|Dear player, thank you for your patience; the development team is still looking into your issue.|
|11-04 18:34:02.151|11-05 02:34:02.151|d589c687-3a20-42c3-b104-7a4da42ee579|PLAYER/玩家|close ticket. nothing is happening other than multiple message be patient.|

作者映射：02:02:54 UTC索录屏消息的 createdBy=26、createdByName=姚元超，支持用户“超哥”指向姚元超；平台没有“超哥”这个别名字段。资产内部备注及后续五次“仍在查”署名均黎茂松（3971），不能都归给姚元超。

## Jira内部结论与实际修复证据

[AI-43874](https://jira.tap4fun.com/browse/AI-43874) 创建于10月31日00:34:47 UTC；正文准确关联上述AICS单、玩家ID和服务器。AI单为原始客服记录池，状态“打开”不代表研发未修。

[X3NEW-3949](https://jira.tap4fun.com/browse/X3NEW-3949) 正文准确引用AI-43874、玩家2077865/服2290与原话。当前状态“完成”、resolution“已解决”，修复端客户端。11月2日05:48:38 UTC（北京13:48:38）李映荷评论 id=1729308：

> 已修复（客户端热更）：弹珠偶尔会卡在机台上静止不动，9 月加的兜底（41aceaf95ef）会按已落定的槽位强制结算，所以奖励照常到账、玩家没有损失；但重置时只清空了列表、没有销毁场上的弹珠，卡住的球就一直留在机台上。修复后重置时把没出局的弹珠一并销毁。

**证据分级：**“修复残球清理”有Jira评论、代码提交及merge记录互证；“奖励照常到账、玩家无损失”在本子任务仅是既有内部主张，不以此代替本轮逐局BI、预期奖励和客户端链路核验。

| 分支 | MR（Jira关联） | 原修复commit | merge commit（本轮本地git核到） |
|---|---|---|---|
| dev | [!4839](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4839) | dbc8cc6f5aa8e4c4443a48b363270b0ce30dc69a | 6f28c2346e4e6611b2ba7b2be5a00ebcb8a5ace1 |
| qa | [!4840](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4840) | 48647b065aac8788c22b70c687f8fd8112d0cdd8 | c408916f5032801034a102571cd222525a20c0a0 |
| master | [!4841](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4841) | fc3f4fe3fbb6fc8daef0da8d1115d10e37a0730a | c113b2499edf9adb75da82bf19055a31a31b1989 |

本地 `git log --all --grep=X3NEW-3949` 核到上述6笔；master merge stat 为 MarbleManager.cs 14行新增。原修复patch见 `master_fix_fc3f4fe.diff`，git清单见 `git_log_3949.txt`。不据此宣称已发到玩家DLC或当前玩家设备。MR在线状态、现役分支包含关系与DLC发布覆盖由主对话代码线继续核。

## 指定钉钉客服群复核

调用真身 `C:/Users/linkang/bin/dws.exe chat message list --conversation-id cidTFAF1g46ePAC830nNHb/Vw== --time "2026-10-30 00:00:00" --direction newer --page-all --max-items 1000 --format json`。源返回381条/4页，complete=true、hasMore=false、partial=false、stopReason=source_complete。原件 `dingtalk_cs_1030.json`；关键词摘录 `dingtalk_matches.json`。

命中3条：10月31日08:34:50北京的原通知（id msgIWMNlXHzTUS4NSuaKdc10Q==，龚亮反应“转刘为为”）、08:41:05的auto-L2自动建单通知（msgpPbfeGwd5jhlLg6DulBI0w==）、23:55:06当日日报（msgflZjBTvjYf1eRRuLozwAiw==）。未命中本问题后续修复通知。机器人标题含“大超R”而正文rlevel=中R；不拿标题当付费分层证据。

## 查询范围与能力边界

- Jira：按玩家ID全项目搜到6单；英文marble搜、X3NEW 10月20日起116单拉回本地中文过滤，避免中文全文0的假阴性。所有JQL、分页响应和数量保留在 jira_queries.json / jira_search_*.json；候选单完整JSON带changelog。X3NEW-3949评论total=11，实际取回11。
- AICS：只读列表POST不是业务写入；pageSize100、waitTimeAsc=false，翻25页到整页最大updatedAt早于10月28日UTC；按deviceInfo.userId筛出2单，其中另一单为10月13日推币机翻倍投诉，不与本次弹珠混同。查询条件与页边界见aics_scan.json。工单消息GET已全量取回。
- 钉钉：仅复核已知“X3-客服问题反馈专用”会话；未读取其他员工私聊或其他群。最先裸dws解析为npm同名网站工具，仅跑help；后续已改真实钉钉exe，查询结果成功。
- 历史11月2日报告 pinball_stuck_review 与本单关联准确；其中watchdog→Reset→新局残球回调红例证明另一可达生命周期问题，不能当本玩家该局具体轨迹或少奖的实锤。本轮不把历史报告当用户定稿。
- 只读授权已遵守：无发送消息、Jira写入、GM、补发、线上改动、分支切换、构建或部署。

## 主对话下一步

1. 把“有内部修复”与“客服闭环缺口”同时报告，引用玩家不知道奖励是否发与11月4日要求关单原文。
2. 将李映荷“无损失”主张交奖励线对照本轮BI及预期奖励；将merge提交交代码线核现役分支/DLC覆盖及仍未覆盖的生命周期边界。
3. 本子任务不自行回客服、改Jira或补发；需要外部协作动作由用户另行授权。

证据完整性清单见 manifest.json（SHA256）；所有JSON均未保存认证headers或token。
