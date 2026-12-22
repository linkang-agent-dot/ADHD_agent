# 玩家2489140 / 生产2590（#160）双倍礼包购买失败

受众关心：真实请求停在哪里、目标包需付多少钱、券数和金砖余额各有什么证据，避免把现金备用入口缺口归成玩家券不足。

**已证持券3张、目标3740001需199金砖/$1.99，11次真实Prepare后未见BuyGift或成交。历史金砖绝对余额未取得，不能断言余额为0、差199或属于正常拒绝。** 主对话另有代码对照：券包Prepare可能在进入普通包的补金砖/现金备用入口前就以1010019返回；具体生产Ack和server purchaseMode本案未抓到，仍需与代码调查合并判断。

## 原反馈与实际尝试

- Jira [AI-45224](https://jira.tap4fun.com/browse/AI-45224) 回读证实玩家2489140/2590、工单6b0345f086e2a55ed2615137，03:45:44+08建单。
- [AICS原单](https://igame.tap4fun.com/#/aics/all?ticketId=6b0345f086e2a55ed2615137&gameId=1090)：11-23 03:44:31.651+08玩家称持3 tokens，每购消耗1却提示不足；03:45:34.651称活动刚上线即遇到、过去几天已尝试十余次且未扣。
- **原会话所有files均为null，Jira attachment=[]。本轮没有可取得的原图。** 玩家文字称“See screenshot”，AI回复/摘要也称有截图，但接口实际没有附件；不能据此虚构按钮画面或币图标。
- 生产2590日志：03:41:07.643–03:42:52.790+08有11次PrepareGiftCouponReq，全部giftCfgID=ruleID=3740001、giftID7710420832005652484。03:41:48重新登录后继续重试同包。没有对应BuyGift。
- 03:41:48真实LoginReq为iOS 0.10.3985、patchVer4026；仅证明当时版本，不证明版本造成失败。

## SKU、券与金砖

当前origin/master只读配置：ActvGiftCouponPack3740001→OriginalPackID19220→Pack.Price102→PackPrice.Dollar199、iOS product com.gamename.ios.1.99；名称速效治疗药水。不是另一玩家的异国美酒1999档。

|业务时间（北京时间）|已核事实|
|---|---|
|11-21 08:17:06.807|Item_3740000 activity_reward +2，券余额2|
|11-22 10:31:16.236|同券+1，余额3|
|11-22、11-23|该券没有扣减流水；订单查询均0条|
|11-23 03:41–03:42|11次目标Prepare，与持券3的玩家原话吻合|

Item_1700（金砖）11-17至11-23逐日限定本人/服查询均0条；**无流水不能推出余额0**。11-22 ods_user_daily的res只含1001/1002，不含1700；iGame current-custom返回空数组，仍不能取得当时或当前金砖绝对余额。停止扩大历史扫描，保留此缺口。

## 是否恢复及证据边界

11-22/23订单均无记录；04:00+08至本轮查询时支付窄日志无新Prepare/BuyGift/GoldBrick相关请求。**未见购买恢复证据**，也没有把其他包成功当目标包恢复。查询只覆盖当时可用数据，未证明后续永远无法恢复。

03:30–04:00支付/登录日志19行，limit500未达上限；后续支付窄查询0行。生产Ack错误码、内部purchaseMode、历史金砖余额未直接获得。请求中extraInfo.realPackPrice为空，不据此判定真实币种。当前master的199金砖/$1.99配置不等于原图实际按钮画面。

## 文件与接手

- jira-player-search.json、aics-chat.json：Jira与原会话。
- player-basic-current.json、current-custom.json：生产只读后台回执，Griffon/#160、非内部号。
- 按日orders/gold_coupon_assets/gold_assets的sql/json：本人/服/天/limit1000，均未达上限。
- 2026-11-22_daily.sql/json：daily快照不能提供1700余额。
- D:/CodexEvidence/X3_Coupon_2489140_20261123/app_pay_0330_0400.jsonl及后续日志：限定生产/服/玩家，receipt记录参数、退出码、条数。登录JWT已脱敏，禁止原样展示登录行。
- investigate.py、query_evidence.py、log_query.py及case脚本：从昨日已成功只读链复制并改为本案目标；未执行旧案调查、未覆盖旧案。

主对话下一步：合并普通包/券包的Prepare代码对照，向用户说明已证的入口阶段及未核余额；不得仅用“金砖可能不足”判为非缺陷，不要求玩家重复提交已说过的内容。未回复客服/群/Jira，未退款补发/GM/改生产或源码配置/构建部署/Unity操作。全部改动仅为本案证据产物。
