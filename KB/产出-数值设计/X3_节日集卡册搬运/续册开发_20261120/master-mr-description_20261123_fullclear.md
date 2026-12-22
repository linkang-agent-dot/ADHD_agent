黑五节日鉴藏册 1081002 续册：集齐整本后玩家主动确认进入下一轮，总 3 轮（含首轮）。**默认关闭（PrestigeOpen=0），未部署未启用。**

### 11-23 现行规则（覆盖此前「每卡扣1、余卡结转」）
- **开启续册 = 本册卡全部收回**；重复卡（每种多于 1 张的部分）**按手动「藏品回收」同口径自动返还回收道具**：道具=`CardRecycleCoin.GetItemId`（本册 RecycleCoin=230015 金秋鉴赏星），单价=`CardGallary.Recycle`（3★1/4★5/5★20/6★50）。走 `HandleEndowItemDatas`，reason=`card_gallary_recycle`，玩家看到通用获得弹窗。先例 Monopoly GO Prestige。
- R2=R3 同奖：六页合计英雄美酒4、万能传奇信物2、自选券4；整本蓝64/紫26/橙18/1h加速4（页奖 826182～826187，整本 826188）。续轮无铭牌/家具。
- 首次卡奖、BP、已领荣誉不重置；自选券、已有回收币、未开卡包保留。
- 确认框 `TXT_CardBook_Prestige_Confirm` 16 语种改为「本册藏品将全部收回，重复卡按回收价返还回收币……」。
- 界面：续册册所有状态领奖按钮居中放进度条位 (0,-128)、在原生缩放上×0.8、字号放大，避免压住头像框与资源数量角标。

### 改动点
- `CSShared/Game/CardBookPrestigeState.cs`：`TryStartRound(..., surplus)` 清零并回报重复数（共享层不碰存储）。
- `GameServer.Hotfix/.../ShopCardGalleryMeta.Prestige.cs`：`RefundPrestigeSurplus` 按回收口径返还 + 日志 `CardBookPrestige refund surplus:[卡,数] coin:[道具,数]`。
- `UI/CardBook/UICardBookFestival.cs`：按钮位置/缩放/字号。
- `Text__Text.tsv` + i18n bytes/MD5（本人 WT 官方 ExportTable 生成）。
- 单测改为全清口径（全清、重复数上报、重放不重复返还、清空后不能直接续下一轮）。

### 兼容与风险
- 网络 proto / 字段号 / MESSAGE_VERSION 不变；旧 DLC 不发续册请求就不会清卡。旧档无轮次=R1，登录不清档。
- 缺卡、过期、重复ID、跨册共享卡、旧轮次、开关关闭、到达上限均在清卡前拒绝；重放请求 expectedRound 不匹配直接拒绝，不会二次清卡/返还。
- ⚠️ 旧 DLC 客户端的确认框仍是旧文案（「每种消耗1张」），服务端已按全清执行 → **必须 DLC 覆盖后再开开关**。
- 金秋鉴赏星随宿主活动 AO106911 结束清空，最后一轮续册返还的星需在节日结束前使用。

### 验证
- 服务端编译 0 错；`CardBookPrestige.Tests` 30/30；客户端离线编译 0 错；本人 WT `ExportTable.py` exit 0。
- 合入最新 origin/master：真 3-way，冲突仅导表生成物（11 个 i18n bytes + MD5，取导表产物覆盖）；`Text__Text.tsv` 由 tsv3way 自动合并；双向丢行审计零丢行（6 表）、值级审计零覆盖、i18n 空覆盖 0。
- 本地服 + 共享 Unity 实机（11-23 用户亲测三轮）：QA32875/32876 R1→R2→R3，续册时卡全部清零、11232601 多出 4 张返 230015×4（R2 后 4、R3 后 8），服务端日志与获得弹窗一致；确认框新文案三行；R1/R2/R3 按钮不遮挡。

### 发布方式（x3-mr-effect-check）
**服务端部署重启 × 客户端 DLC**（CSShared 进主程序集，不能只推 Hotfix）。顺序：开关 0 部署服务端 → DLC 覆盖并核验 → 另批 `CardGallaryBook.PrestigeOpen=1` 及服务器范围。

唯一入口：`KB/产出-数值设计/X3_节日集卡册搬运/续册开发_20261120/README.md`。reviewer：zhangli。
