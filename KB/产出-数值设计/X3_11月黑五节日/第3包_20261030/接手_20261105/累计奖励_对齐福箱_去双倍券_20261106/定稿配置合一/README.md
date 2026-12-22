# 星璃老虎机：用户数值定稿配置基座

已提交并手工ls-remote确认远端：`52a459050071c5f63779dcf11fefda88aa2644ec`；WIP !5230 → dev_festival，工作区干净。官方本地ExportTable exit0；源38项、含bytes45项通过；独立差量无新增静态问题。自动PUSH-VERIFY未定位仓库，已由手工远端全SHA一致核验补齐。MR保留既有冲突，未合未部署。

目标：让界面/程序接手人直接使用已定数值，不再从旧A/B削币草案搬配置。用户11-06确认“感觉可以了，这个数值OK了”。

- 当前分支：feature/bf-slot-v1-df-20261105，WIP !5230 → dev_festival。本次12张TSV；代码/协议/UI/资源未变。不合、不部署。
- 皮肤：普通3000，私密5000，榜资格2500。九档阶段合计6150兑换勋章＋150随机养成箱＋两皮。
- BP：AO103794→3792→20级，首1分后19×100；三轨10/44/160币，付费9.99/19.99美元。满三轨224币包含至尊对未领取免费轨的双倍，不补已领取免费轨。
- 累充：AO103795→3793→十档，5/10/25/40/75/240/300/400/600/600币，共2295；17包白名单。
- 主链完整保留。抢购211241/211242/211246/211248同价改30/120/600/600币；没有削直购/额外补钻。
- 券：停止来源、可用礼包空；保留框架和历史定义，旧冻结订单按原购买快照。
- 同舟共济55015按用户1美元/个计；养成箱3791005沿已定34.5%技能书、0.5%信物。无每抽固定1兑换勋章。

## 回收必须按物品分类

入场币3791001→R2100=钻石1002×1；兑换勋章3791002→R82062012=1分钟通用加速11001×1，绝不可拿入场币价格补偿兑换勋章。每日/新BP/新累充分别补齐自己未领邮件映射；主AO原映射保留。未开兑换币箱3791003按已保留方案1钻另列，不等同抽奖券；随机养成箱3791005不回收。

必须同SID/schema/时区、同结束秒（11-30～12-06），不可主玩法尚可使用币时先关BP/累充/每日；后者可能回收仍能使用的全背包币。预购D14主动晚领已静态配好，自动结束补发入口仍未证实，不能以通用出口能转换代替。

## 交接与测试入口

配置入口：103791主、103792每日、103793兑换、103794通行证、103795累充。新增两AO是TC0、无自动GroupSchedule绑定，需要各自iGame单；待服号与准确起止秒后由leader安排。共享Unity未交接，本轮未运行。

验证顺序：先确认版本/活动均同窗，再验证成功耗币累计进度、BP首1分与三轨/至尊免费双倍边界、白名单17包计分与非白名单不计、3000/4000/5000阶段、抢购新币量、券不新授权，最后同秒结束验证在线/离线未领补发与物品回收。

已知代码依赖：BuyLv=0服务端守卫、成功抽奖才计BP积分、旧504/505与目标分支活动类型冲突/协议合流。资源DK/两皮视频必须与ed界面资源同批集成。没有因业务数值OK而将这些标为通过。

## 证据

- 重放回执.json：新增业务键、三分支编号核查、单元格变更与源哈希。
- 源配置与数值核对.json：38项源配置核对，含原主链整组未变。
- 导表回执.json／ExportTable.log：本次正式本地导表结果。
- 实际bytes与数值核对.json：导表后读回关键量。
- 独立差量核对：沿用旧完整台账，本次只检查合一新增差量；未核运行项继续保留。

## 本次文件

- gdconfig/tsv/ActvBattlePassScore__BattlePassScore.tsv
- gdconfig/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv
- gdconfig/tsv/ActvGiftCoupon__ActvGiftCoupon.tsv
- gdconfig/tsv/ActvOnline__ActvOnline.tsv
- gdconfig/tsv/ActvScore__ActvScoreTask.tsv
- gdconfig/tsv/ActvTask__ActvTask.tsv
- gdconfig/tsv/ItemObtain__ItemObtain.tsv
- gdconfig/tsv/Item__Item.tsv
- gdconfig/tsv/Pack__Pack.tsv
- gdconfig/tsv/Reward__Reward.tsv
- gdconfig/tsv/RuleTips__RuleTips.tsv
- gdconfig/tsv/i18n/Text__Text.tsv
