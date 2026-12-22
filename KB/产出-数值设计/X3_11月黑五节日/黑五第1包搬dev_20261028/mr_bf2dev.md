## 内容
dev_festival_11 上**黑五第 1 包 + 大富翁 P2~P4** 搬入 dev。范围：福箱/许愿池/大富翁 P1~P4/预购连锁/累充/皮肤阶梯礼包/门头/纪念卡/至尊 CG 与头衔/英雄皮肤/主城皮肤丰收神殿 等 49 个提交（含 !4568、!4572 撞号改号，!4584 福箱传说视频）。

**不含**：钓鱼、工会团购、OAP 网页累充、节日集卡册、丰收海宴主城特效（力总）、ConstCfg.CitySkinShieldList。

## 屏蔽（进 dev 但不提前露出）
- 主城皮肤 丰收神殿 **Skin 1025 UnlockDate = 2026-11-06 00:00:00**（力总的开放时间机制，到点自动开）
- 英雄皮肤 104702 / 104004 / 104403 ShowReq 挂「预购 106911 已开启」，**上线后要改回 player_level≥10**

## 做法（为什么不是整支合并）
df11 里混着不在本批的功能，整支合会把它们一起带进 dev。这里按行选择性搬运，**不是 cherry-pick**：
- tsv：以 df11 最新内容为准，用 git blame 判每行来源，只取黑五提交写的行（含合并提交里黑五行的改号：Skin 1019→1025、头衔 126→132、Item 1244→1248 / 82037→82043、RuleTips 16073→16087、ItemObtain 100591→100594 等）；dev 也改过的行按格三方合并。
- 撞号旧号（82038~42 / 103910 / 100592 / 117 / 901 / 902 / 41990054~56）在 dev 上已是 zoe 的行，保持 dev 不动；黑五侧用新号。
- DK：以 dev 为底追加黑五条目，keys/values 同序。
- **dev 已拆分页图集**：黑五 18 张道具图标 + 2 张活动图移入 `ItemIcons/New`、`Activity/New`（guid 不变，Path objPath 同步），否则打包被 CheckSplitAtlasFolders 拦。
- 代码：过期道具替换（GiftMeta / ActivityMeta / ActivityUtils，GetGiftReason 补 isFree）、ActvOnline 新列 ExpiredItemReplace=60（GenProto 固定编号）、PostProcessData 跳过集合取并集。
- 最后合入最新 origin/dev（Reward 25 行 41500400~424 是 zoe 缔结海誓有意删除，取 dev；Role DK 两侧追加取并集）。

## 验证
- 本地 ExportTable exit 0，三签名齐，零异常
- 合并审计：lossaudit 48 张表零丢行 / 值级零覆盖 / 零串列 / 撞号对账 9 条均为让出的旧号，内容与 dev 一致
- DK 门禁 pre-commit / pre-build（objPath 存活）PASS
- 服务端 GameServer.Hotfix 编译 0 错误
- ⚠️ 客户端纯客户端文件（预购界面、CG 播放、头衔铭牌）未单独编译，靠 CI 打包验

## 发布方式
- 服务端：GiftMeta / ActivityMeta 有改动 → 需 Hotfix
- 客户端：新增资源 + 代码 → 整包/DLC 由版本流程定；无协议改动（MESSAGE_VERSION 未动）
- 配置：合入后 dev 自动导表
