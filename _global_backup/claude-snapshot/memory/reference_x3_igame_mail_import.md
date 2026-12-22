---
name: x3-igame
description: "X3 批量发邮件导入CSV格式（GBK/道具信息列用[ID*数量]）—— 与 P2 的 assetType JSON 完全不同"
metadata: 
  node_type: memory
  type: reference
  originSessionId: d85a4e25-0b5a-4f0e-862d-4d42bcee2238
---

X3 iGame 批量发邮件/补发导入表格式（**与 P2 的 `{"assetType":"item",...}` JSON 不一样**，别用 bulk-mail-reissue skill 的 P2 输出直接发 X3）。

## 格式（GBK 编码，逗号分隔）
6 列：`服务器 ID,玩家 ID,道具信息,礼包信息,虚拟资产信息,自定义`
- 道具放在 **「道具信息」**列，写法 `"[道具ID*数量, 道具ID*数量]"`（方括号 + `ID*数量`，多个逗号分隔，整列加引号）
- 礼包/虚拟资产/自定义 列一般留空
- **没有标题/正文列**——邮件标题正文在 iGame 界面单独填
- 例：`1440,711471,"[1142*1000, 220001*20]",,,`

## 样例文件
`C:\Users\linkang\Pictures\X3验收\海妖任务补偿_批量导入.csv`（X3 真实导入样例，GBK）

## 道具ID = 配置表 ItemID（数字，不是 datain 的 Item_xxxx）
如 一封情书(夏日/情人节抽奖券)=1134、女王恩典卷(尼罗抽奖券)=1128、钻石=1002。
礼包内含道具：Pack.Content→Reward.RewardID→多行 ItemType/ItemID/MinNum，见 [[reference_x3_config]]。

## 多语言邮件内容导入(标题/正文多语言·与道具csv分开导)
- 模板 `C:\Users\linkang\Downloads\[模版]导入多语言邮件内容.csv`。**转置格式**:语言做【列】(20种:英语-en/简体中文-cn/繁体中文-zh/法语-fr/德语-de/俄语-ru/日语-jp/韩语-kr/西班牙语-sp/印度尼西亚语-id/泰语-th/阿拉伯语-ar/罗马尼亚语-ro/荷兰语-nl/土耳其语-tr/葡萄牙语-po/意大利语-it/越南语-vi/波斯语-fa/波兰语-pls),字段做【行】(第1行表头=空格+20列名/第2行标题/第3行内容/第4行超链接文本内容/第5行超链接地址)。**UTF-8无BOM, CRLF, 21列**。
- 🔴**坑(2026-06-29实测):文件结尾不能有空行**——csv.writer 默认每行后加\r\n(含最后一行)→尾部多空行→iGame 把尾空行当多一行而**导入失败**。模板=4个\n(5行无尾换行)。修=写后去掉结尾\r\n。⚠️csv.reader 检查会自动忽略尾空行→审核脚本查不出,必须**字节级**(`open(rb).count(b'\n')`)核。
- ✅**统一工具**:`~\.claude\skills\bulk-mail-reissue\multilang_mail.py` 的 `write_multilang_mail(path,{lang_code:(标题,正文)})`(已处理无尾换行+20列模板);任何补偿/发奖多语言文案都用它别手拼。emoji(🏆4字节)未确认兼容,导入仍报错先去emoji。

## 🟢 API 直发（2026-07-03 打通，可不走 UI）
- **端点**：POST `https://webgw-cn.tap4fun.com/ark/mails/send/players`（prod；与 UI 上传 CSV 完全等价——UI 只是前端把 `[1146*5]` 解析成 assets JSON）。鉴权同 gm-send：headers `Authorization: Bearer <token>` + `clientid/gameid/regionid`，读 `.igame-auth.json`（见 [[reference_igame_gm_send]]）。
- **payload**：`{"to":[{"serverId":"2080","playerId":"1879472","assets":[{"assetType":"PROP","id":"1146","amount":1}],"extension":""}],"content":[{"lang":"ru","title":..,"body":..,"collectionId":-1},...多语言多条...],"mailCategoryId":1,"sendType":-1,"validPeriod":1920(小时=80天),"customParams":"","rewardVersion":"","remark":"..."}`。serverId/playerId/id 均**字符串**，amount 数字。多语言直接塞 content 数组，不用另导多语言 CSV。
- **路由/查询工具**：`~\.claude\skills\igame-skill\`（`igame-routes.json`=1090 全接口路由表；`scripts\igame-query.js` 直打网关）。发件箱 `write "email/outbox/getMailList" '{"pageIndex":1,"pageSize":5}'`；详情 `read "email/outboxDetail/getMailDetail" '{"id":<mailId>}'`。

## ★一条龙 CLI 直发工具（2026-07-03·发奖/补发统一走它）
- **工具**=`~\.claude\skills\igame-skill\scripts\igame_mail_send.py`（一条龙:CSV+多语言JSON→自动建payload→缺省dry-run→`--send`真发）。用法：
  - `python igame_mail_send.py --csv 奖励.csv --content content.json --remark "事由_人数_日期"`（dry-run，打收件数/道具合计/语言/remark）
  - 加 `--send` 真发；`--status <mailId>`查状态(2=待审/3=派发中/1=已发)；`--outbox [N]`查发件箱
- **`--csv`**=X3奖励CSV(GBK·6列`server,user,[1146*N],,,`·无表头)。**`--content`=多语言JSON `{lang码:{title,body}}`**(不是转置CSV)。**从生成器的`多语言邮件_{key}.csv`转JSON**=按表头`语言名-码`split取码+行1标题+行2正文(脚本见发奖工作流)。
- **★发送流程铁律**：①`--send`后网关返`success:true`只是**登记**·status=2**卡审批** ②**必须有人去iGame后台放行**(status2→才真派发) ③放行后`--status <mailId>`看sentAt/to[].failReason确认真发出 ④最终数仓入账收口 ⑤**建议先发1人金丝雀验格式再发全量**。
- **🔴两个已修bug(2026-07-03)**：①**`build_from_csv`原`rows[1:]`把无表头CSV首行当表头跳→每封漏发第1个玩家**。修=自动判表头(`start=1 if 首列非数字 else 0`)。②**发后盲取发件箱`data[0]`报mailId→抓到最顶别的草稿(误报"V2礼包"/同一id)**。修=**按刚设的remark精确匹配**发件箱找真实mailId。**接管教训:发后真实mailId永远按remark去发件箱查,别信盲取top**;每次remark设唯一(事由_人数_日期)才好匹配。
- **✅首例实战(2026-07-03)**：世界杯竞猜3场发奖=mailId **4725589(西奥6687)/4725590(葡克6426)/4725591(瑞阿6459)**·全status2待审·remark`世界杯竞猜命中_{场}_{数}_20260703`。产出`KB\产出-数值设计\X3_世界杯\发奖csv\content_{key}.json`。
- **⚠️ 审批流**：提交后 status=2 待审（需人在 iGame 后台放行，不自动过），网关 success 只是登记；判真发出看 detail 的 `sentAt/gsResponse/to[].status`，最终以数仓入账为准。**status 枚举（20260703 实测·两单对照修正版）**：workflow 流水 8=已提交 → **7=审批通过**（审批人必须是另一人，如龚亮；过审后 0=发送中 → 1=已发送，全程秒级）；**3=驳回/撤回（终态，不会再发！）**——提交人自己在 UI 操作自己的单容易点出 3。detail/列表 status：2=待审、1=已发送(sentAt回填)、3=驳回/撤回。⚠️别把 3 当"派发中"傻等（首日金丝雀单 4725437 就是这样卡的），卡住先拉 `getMailWorkflow` 对照流水。**-2=换单作废的旧单（2026-07-10 实测）**：世界杯 M5-M8 四封旧单查出 -2，实际发奖早已用新单完成——见 -2 别下"没发"结论，先查发件箱有无同 remark/名单的后继新单。
- **发送脚本范式**：payload 写 UTF-8 JSON 文件 + python urllib 读文件 POST（别把西里尔文塞命令行 argv）。已固化完整 CLI=`~\.claude\skills\igame-skill\scripts\igame_mail_send.py`（`--csv 导入.csv --content 多语言.json --remark ..` 一条龙构建，**缺省 dry-run、加 --send 才真发**；`--status <mailId>` 查单、`--outbox N` 查发件箱；用法见 igame-skill/SKILL.md「X3 玩家邮件直发」节，bulk-mail-reissue SKILL.md 文末有 X3 路由指回）。20260703 世界杯券补发首用（金丝雀1人→放行→全量；payload 范例存 `KB\产出-补发邮件\X3\20260703_世界杯奖券回收补发\api_payload_*.json`）。

## 关联
- P2/X2 用 [[reference_bulk_mail_reissue]] 的 assetType JSON 格式；X3 用本格式。
- 补发前核查是否已发，避免重复补偿（见 [[reference_bulk_mail_reissue]] reason 核查规则）。

## ★按服发全服邮件：`/mails/send/servers`（2026-07-31 从发件箱反查拿到结构）
全服/多服公告邮件**不用逐玩家列 CSV**，走 `email/write2: sendToMap2` → **`POST /ark/mails/send/servers`**。
🔴**路径必须带 `/ark` 前缀**（2026-07-31 踩：照路由表写 `/mails/send/servers` → HTTP 404；加 `/ark` 后成功）。路由表 `igame-routes.json` 里的 path 是**网关内部路径，不含 `/ark`**，实际调用要自己补——逐玩家端点同理（`/ark/mails/send/players`）。
⚠️ 路由表里该接口只写 `"params": ["params"]` **没有结构文档** —— 用下面这招反查：
1. `node scripts/igame-query.js write "email/outbox/getMailList" '{"pageIndex":1,"pageSize":80}'` → 找 `mailType != "PLAYER"` 的（SERVER 类型，80 封里约 2 封）
2. `node scripts/igame-query.js read "email/outboxDetail/getMailDetail" '{"id":<id>}'` → 看真实字段
**payload 结构**（与逐玩家版的唯一区别＝`to` 变成纯服号数组）：
```json
{"to":["1170","1270",...],
 "assets":[{"assetType":"PROP","id":"1057","amount":5}],
 "content":[{"lang":"en","title":"...","body":"...","collectionId":-1}, ...多语言],
 "mailCategoryId":1, "sendType":-1, "validPeriod":1920, "customParams":"", "rewardVersion":"", "remark":"..."}
```
- `mailCategoryId:1`＝普通邮件 · `validPeriod`单位小时（1920h=80天）· `condition:null`
- 正文风格：X3 线上邮件是**纯文本邮件体**（`亲爱的酒馆主，

…`），不是 What's New 那种分隔线排版；标题不带 emoji（4 字节 emoji 兼容性未确认，全服邮件别冒险）
- ⚠️ 查详情时 JSON 可能含非法转义导致 `json.loads` 失败 → 用正则抽字段，或 `errors="replace"` 读


## 🧾 补偿口径的三条通用规矩（2026-08-28 马戏拼图 1000 人补发实战）
1. **「发错品类」和「完全没发」要分开定价**。本案拍板：拿到了东西只是品类错（罗盘代替勋章）＝**不补差额、错发也不追回**；但**核心收藏品缺失**（集齐奖领成罗盘包、拿不到纪念卡）＝**单独补那一件**。这条口径把补发人数从 1,138 压到 1,000、勋章从 13,870 压到 11,460，且玩家侧无实质损失。
2. **补发前必查「活动结束的兜底自动补发」会不会撞车**。X3 活动壳 `ActvOnline.MailID` 非 0 时，活动结束会按存档重算未领奖励并自动邮寄。**修配置 + GM 补发 = 双发**，两者互斥，发之前必须定死走哪条。
3. **拆单发时金丝雀那人要从全量单里剔除**，否则他双发。命名上让 remark 与实发名单文件一一对应（`FINAL_..._实发999人_mailId4821553.csv`），日后查账不用猜。

## 🪤 发件箱按 remark 查 mailId 会有刷新延迟
`igame_mail_send.py --send` 返回 `success:true` 后，脚本自己翻 7 页可能仍匹配不到 remark（outbox 刷新延迟），会打 "稍后去发件箱按 remark 查"。**这不是发送失败**——隔十几秒用
`node scripts/igame-query.js write "email/outbox/getMailList" '{"pageIndex":1,"pageSize":60}'` 再按 remark 匹配即可拿到真实 mailId。**永远别盲取 data[0]**（会抓到别人的草稿）。

## 📮 发出去才发现要改？`status=2` 待审期是**安全窗口**，可干净撤回（2026-09-10 实操）

`igame_mail_send.py --send` 返回 `success:true` 只是**登记**，`status=2` 卡审批、**尚未发给玩家**。
此时改内容零代价 —— 撤回后重发即可，玩家什么都不知道。

### 邮件撤回接口（跟「活动」的 recall/cancel 是两套，别混）
`igame-routes.json` 的 `email/outbox` 域下：

| 接口名 | 路径 | 用在哪个状态 |
|---|---|---|
| `recallAuditMail` | `/mails/recall/audit/{params}` | **`status=2` 待审** ← 最常用 |
| `recallWaitMail` | `/mails/recall/wait/{params}` | 待发（已过审未到发送时间） |

调用：`node scripts/igame-query.js write "email/outbox/recallAuditMail" '{"params":"<mailId>"}'`
⚠️ 路径要补 `/ark` 前缀（路由表里是网关内部路径），`igame-query.js` 会处理。
☠ **别拿 [[feedback_igame_cancel_vs_recall]] 那套套过来** —— 那是**活动**的
`activity/operation/recall|cancel`，跟邮件无关。

### 撤回成功的判据（两个字段一起看）
    node scripts/igame-query.js read "email/outboxDetail/getMailDetail" '{"id":<mailId>}'
    → status=3  且  sentAt=null

`status=3` = 驳回/撤回**终态，不会再发**；`sentAt=null` 证明**从未发出** ⇒ 玩家零影响。
只看 status=3 不够（放行后再撤的单 sentAt 会有值，那就是已经发过了）。

### 重发时的两条规矩
1. **remark 加版本后缀**（`..._v2`）区分新旧单。查账时别只靠时间认单——
   同一天同一批名单会有两条 remark 几乎一样的记录。
2. **在脚本/README 里写清「为什么删了某项」**。本次删掉钥匙 1226×75（它是配套免费档
   `211121` 的内容，用户拍板不补），若不写明，下次翻这个目录的人会以为是漏配又给补上。

### 实操记录（2026-09-10 周年福箱连锁新增档补偿）
首版 `4838687`（勋章300+信物5+钥匙75）→ 用户要求去掉钥匙 → `recallAuditMail` 撤回
（`status=3`/`sentAt=null` 确认零影响）→ 改 `COMP` 重跑 → 现行 `4838740`（勋章300+信物5）。
产物 `KB\产出-补发邮件\X3\20260910_周年庆连锁新增档补偿\`。

## ☠ 判「这批 Pack 属哪个模块」别看备注名（2026-09-10 我把模块搞错一次）
26 周年庆有两批号段相邻的 Pack，**备注名都写着「26马戏节活动-礼包付费N」**（换皮残留）：

| 号段 | 真实模块 | 判据 |
|---|---|---|
| `211109`~`211121` | **福箱连锁**（免费/付费配对，每日刷新） | 给庆典钥匙 `1226`，服务福箱开箱 |
| `211126`~`211153` | **限时抢购**货架档 | 在 `ActvFlashSalePack` 的 Group `82051/82061` 里 |

我据备注名把福箱连锁的补偿文案写成了「限时抢购」口径，被用户纠正。
⇒ **判模块归属看「给什么道具 / 在哪张投放表 / 挂哪个 ContentID」**，
`Pack[2]` 备注列是历史残留，不可信（同族 [[feedback_x3_timecycle_name_legacy]]）。
写玩家可见文案前，**先确认模块名对不对**——玩家是在福箱界面买的，说抢购他会懵。

## ★手工补发「系统本该自动发」的邮件：直接复用 Text 表官方已校对译文（2026-09-15 尼罗榜169 实战）

补发那种**线上本来有模板、只是没发出去**的邮件（榜奖励/结算奖励/活动兜底邮件）时，
**别自己译 20 语言**——真源就在配置里，而且是「已校对」的人工译文：

```python
# 1) 模板文案：Mail__MailTemplate.tsv 拿 MailID 行的 Title/Content（中文母版+占位符）
# 2) 20 语言官方译文：tsv\i18n\Text__Text.tsv 里的 key
#    TXT_MailTemplate_Title_{mailID} / TXT_MailTemplate_Content_{mailID}
# 3) 占位符 {0} 的活动名：TXT_ActvOnline_ActvName_{AO号}
```
实例（榜奖励模板 **1000018**）：`Title={0}排名奖励` ·
`Content=亲爱的老板，恭喜您在{0}活动中获得了{1}积分，位于全海域第{2}名。以下是您的排名奖励，请查收！` ·
`TXT_ActvOnline_ActvName_101023 = 黄金卷轴 / Golden Scroll`。

**☠ 逐人占位符是硬约束**：`{1}积分` `{2}名次` 是**每人不同的**，而一封批量邮件只能共用一套文案 ⇒ 填不了。
**解法＝纯裁剪**：保留官方**首句+末句逐字不动**，只删中间那句带 `{1}{2}` 的；活动名由**标题**承载（标题只含 `{0}`，可完美填充）。
15 语言全部机械裁剪，每个保留片段都是官方原文，风险极低。**别整句重写**。

**奖励可以逐人不同、文案不行**：API `to` 数组里每个收件人带自己的 `assets`
⇒ **101 人不同档位只需发一封**，不用按档位拆 8 封。

**⚠️ Text 表只有 16 个语言列**（`cn en sp fr id de kr zh ru ua jp it pl po tr th`），
而 iGame 邮件是 20 语言 ⇒ **缺 `ar/ro/nl/vi/fa` 五种**（`ua` 则是 Text 有、iGame 不要）；
**iGame 的波兰语码是 `pls`，Text 表列名是 `pl`，要映射**。缺的 5 种不编，走英文兜底＝与线上原邮件行为一致。
**沿用官方原样的小瑕疵别自作主张修**（如韩语 `{0}랭킹 보상` 模板本身不带空格，拼出来是 `황금 스크롤랭킹 보상`，线上正常发也这样）。

**产出范式（本案已归档）**：`KB\产出-补发邮件\X3\`
`..._Top100_补发名单.csv`(带名次/档位/道具，给人看) + `..._奖励导入.csv`(GBK·6列·无表头，给工具吃) + `..._多语言content.json`。

## 🎯 全服邮件加玩家条件（等级/R级/活跃）：`condition.labels`（2026-10-16 万圣宣传邮件实战）
- 按服发的 payload 里加 `"condition": {"gameId":"1090","labels":[{"labelName":"player_level","labelNameCn":"玩家等级","selectedValues":["10","999"],"type":2,"gameCd":1090}]}`；type=2 是区间 [min,max]，type=1 是枚举（如 rlevel `["chaoR","daR"]`）。结构抄自发件箱 4883084。
- 可选标签：`email/userFilter/getLabel '{"gameCd":1090}'`（player_level / base_level / last_login_interval / rlevel / cur_vip_level / language …，数据比线上晚 1 天）。
- 发之前用 `email/write2/checkPlayerCount`（`/ark/mails/condition/mail/player/count`，body=`{to,condition}`）估人数，只读。
- Python 直调要带 `Authorization: Bearer <token>` + clientid/gameid/regionid 头（只放 token 头会 401）。脚本范例 `KB\产出-补发邮件\X3\20261016_万圣W1宣传邮件_钥匙x5\send_server_mail.py`（默认 dry-run，加 `--send` 才发）。
- 首单：mailId **4887566**（102 服 · Lv≥10 预估 57,335 人 · 万圣夜钥匙 1234×5 · 216h · 17 语言），10-16 提交，status=2 待审批。
- 买家通知邮件（无附件、按人发）：payload 里每人写 `"assets":[]`，走 `igame_mail_send.py payload.json --send`（它的 `--csv` 模式要求每行都有道具，不适用）。当天的买家用 `ods_user_asset reason_id='buy_gift' AND reason_sub_id IN (礼包id)` 捞，延迟约 10 分钟；订单表要晚一天才有。首例 10-16 万圣每日礼包买家罗盘预告 mailId 4888592（86 人）→ 用户改主意，当天 recallAuditMail 撤回（status=3、sentAt=null）；改为下掉每日礼包活动（iGame 活动单 15197，cancel 后 status 5→6），并给买家补万圣夜钥匙×20（=5 日大奖 100 把的 1/5）= mailId **4888643**（86 人，名单截至数仓 18:59；19:00~19:21 取消前的新买家待数据入库后单独补），提醒任务已删。
- ☠ 10-16 实测 ods_user_asset 是**整点批量入库**（19:21 查，max(created_at)=18:59:59），不是持续 10 分钟延迟；按截止时间捞名单要等数据覆盖到截止点之后再捞。
- 第二单：mailId **4902496**（万圣W2宣传 · 82 服=第二周提单同口径(S114剔合服剔第二批12服) · Lv≥10 预估 50,696 人 · 朗姆酒券 9201001×3 破冰 · 108h(猜酒杯10-30结束回收) · 17 语言），10-26 提交 status=2 待审批。目录 `KB\产出-补发邮件\X3\20261026_万圣W2宣传邮件_朗姆酒券x3\`；⏳第二批 16 服 10-27 开后另补一封。

## ☠ 数仓核 iGame 后台邮件到账：reason_id='igame'，不是 'Mail'（2026-11-09 实证 mailId 4927470）
- 系统模板邮件（榜结算/活动兜底）领取记 `reason_id='Mail'`；**iGame 后台发的邮件领取记 `reason_id='igame'`**。按 Mail 查会得出「0 人到账」的假结论。
- 皮肤道具（UseEffect22）领取即自动使用：同一毫秒 `Item_xxx igame +1` → `Item_xxx use_item -1` → `HeroSkin_<id> item_op_use_item_gain_hero_skin +1`；已拥有者变成 `Item_1002 player_unlock_hero_skin_compensate +10000`（无 HeroSkin 行）。
