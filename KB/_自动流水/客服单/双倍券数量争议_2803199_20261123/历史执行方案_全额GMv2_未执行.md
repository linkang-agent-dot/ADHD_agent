# AI-45301 · 双倍券数量争议 / 2803199

> **当前有效：玩家主动撤销该笔交易，返本金后奖励应全额回收，不足挂欠账；旧封顶版作废。GM/mail/配置/热更均未执行，等待leader审阅v2后回复“执行”。**

## 当前有效执行方案：全额扣回与欠账 v2（21:27更正，尚未执行）

**本单是玩家主动要求撤销交易：退1999金砖+1张券后，四项奖励按原到账量全额收回，已花部分挂欠账，避免白送礼包。事故多发的余额封顶规则不适用于这种交易撤销；不是“临时允许突破封顶”。旧v1方案和客服草稿全部废弃，不得执行。**

| 业务性质 | 回收原则 | 理由 |
|---|---|---|
| 我们配置/事故多发后的回收 | 按玩家现有余额封顶，不挂欠账 | 错在我方，不让玩家为我们的多发背债 |
| 玩家主动要求并已获批准的交易撤销（本单） | 返还金砖与券，交易奖励全额收回；已花部分挂欠账 | 恢复交易双方的对应给付，避免只退支付却保留奖励 |

新版机器方案：[plan.json](执行单_全额欠账_v2/plan.json)，SHA256 **`c76b9be02297f47a6d7d3ef7a961283cb02db6a038d6e745ef7f8c07b0d434b6`**；唯一业务批次 **`AI45301_7710601263657779205_FULLDEBT_V2`**。收口时间 2026-11-23T21:42:09+08:00。当前GM提交0、邮件提交0、配置/代码改动0、热更0；[当前指针](当前执行方案.json)只指向v2，旧目录有“已废弃_禁止执行”标记。

### 机制结论：单人GM可以挂欠账，主方案无需改表热更

1. `reduceitem/reduceitems` 只能扣到现有余额，差额放弃，不能满足用户更正，本单不再使用。
2. **现役 `GMAddDebt(cfgId,num,quality=0)` 能满足**：先 `AddDebts(add,"gm:add")` 把全量加入Data.debts，再 `TryRecycleFromExistingAssets` 扣现有库存；不足余额继续保留在Data.debts。后续同ID入账走Deduct/DeductFromIncoming抵扣。库存显示可仍为0，另有欠账余额，并不保证前台直接显示负库存。
3. 2022本单已自动使用100个、当前末流水库存0，**仍全额登记2022×100欠账**，不再写掉。UseType=1/AUTOUSE、UseEffect=2/Reward；登录清理PurgeDeadAutoUseDebts只清外观/皮肤等指定效果，2不在名单。StorageMeta.AddItem和AddItemList先抵欠账再自动使用，所以将来获得同款2022时先还债，未还完的那部分不会产生新的VIP效果；本方案不擅自把2022转换成扣VIP等级或数值。
4. 主方案调用已有欠账GM，**没有改配置表/没有新MR/没有服务端热更需求**；生产是否已注册该GM及当前权限，待leader放行后先用只读querydebt确认。不能把静态代码及dry-run当作已在该玩家生效。

已固定源码`origin/master@25c5ffc497260fb15b743a1e2bdb7475a614e196`，逐字节核过六份源文件，见本目录source/和static_mechanism_checks.json。关键位置：DebtRecycleMeta.cs的GMAddDebt/AddDebts/TryRecycleFromExistingAssets/Deduct/PurgeDeadAutoUseDebts，StorageMeta.cs的入账入口，RefundRecycleHelper.cs的清理效果白名单，StorageConst.cs的EffectTypeReward=2。

### 四项全额GM执行单（离线dry-run，未提交）

| 原单奖励 | 新增扣回/欠账总额 | 作用域 | 余额不足时 |
|---|---:|---|---|
| Item_52003 万能传奇信物 | **22** | 2880/2803199 | 库存扣尽，差额留债，后续同道具抵扣 |
| Item_1002 钻石 | **10000** | 同上 | 同上，不因余额少而削减本单债务本金 |
| Item_1008 冒险阅历/英雄经验 | **28000** | 同上 | 同上 |
| Item_2022 100VIP点数道具 | **100个道具** | 同上 | 预计当前实扣0、欠100；不放弃此项 |

```json
{"serverIds":"2880","playerIds":"2803199","cmd":"adddebt","args":["52003","22","0"]}
{"serverIds":"2880","playerIds":"2803199","cmd":"adddebt","args":["1002","10000","0"]}
{"serverIds":"2880","playerIds":"2803199","cmd":"adddebt","args":["1008","28000","0"]}
{"serverIds":"2880","playerIds":"2803199","cmd":"adddebt","args":["2022","100","0"]}
```

完整外层operateType=3、gmCommand=四条纯JSON字符串，见 [gm_debt_payload.json](执行单_全额欠账_v2/gm_debt_payload.json)。基线和事后只读GM为querydebt、args空数组，见gm_querydebt_payload.json。官方iGame生产路由为`toolbox/gm/addGmOperate`（POST /ark/gm-operate/add）；本目录gm_payload_cli.py仅作读取文件与参数校验适配，底层仍走已装官方iGame CLI。缺省离线dry-run，只有明确--send才调用网关，且执行状态文件当前锁定未获leader放行。

- [加债dry-run](执行单_全额欠账_v2/gm_debt_dry_run.json)：四个ID与全额均已核，不按快照余额缩量。
- [querydebt dry-run](执行单_全额欠账_v2/gm_query_dry_run.json)：只预演，无生产GM登记。
- [邮件dry-run](执行单_全额欠账_v2/mail_dry_run.txt)：唯一玩家、1999金砖1700+1券3740000、英俄文案；remark与业务批次一致。附件ID已由生产有效邮件道具列表确认。

### 同一批次的顺序：先扣回/登记欠账核实，再返还

跨GM与邮件接口没有数据库事务，不能宣称两者原子同时成功。为满足“避免只退不扣”，本批固定下列门禁：

1. **先等leader审阅v2并明确回复“执行”**；此时才更新execution_state中的授权及批准SHA。刷新账户/余额，执行只读querydebt取现有债务和水印基线。若目标四种道具有其他旧债，先交leader复核账本，不能清旧债或把旧债的回收全算成本单。
2. 提交上述四条adddebt并按实际iGame流程审批；记录opId、每条正确uid=2803199/errCode=0。GMAddDebt只回ok时还要读querydebt、服务端DebtRecycle.AddDebts/RecycleAssets日志与资产流水，核每项“立即实扣+剩余本单欠账=原到账量”。已有债务要单列，不混账。
3. **四项全部确认已扣或已登记欠账后，才能提交同批返还邮件。** 邮件remark固定`AI45301_7710601263657779205_FULLDEBT_V2`，只寄2880/2803199、附件1700×1999及3740000×1。不能先发邮件再发现只有reduceitems封顶或2022漏挂。
4. 邮件登记status2不算发送；按平台真实审批后读sentAt及该收件人投递结果。附件到账/领取另外以reason_id=igame的+1999金砖/+1券和领取状态核，不把“已寄达”说成“已领取”。
5. GM不是幂等接口：**adddebt重复调用会重复加债**。helper在第一次尝试前记录attempt状态，超时/部分成功后禁止整批重发；先查原op和服务端日志，仅针对被证明未生效的项继续。同样不得在GM部分成功后再按四项全量追加DebtRecycle表。
6. 所有opId、mailId、资产前后、实扣、剩余欠账、领取状态归到这一个业务批次。原BI成功订单/累计付费与券包专用已购收据不伪造删除；原SKU3740007本期已购次数仍保留，普通resetgift GM不能恢复本期名额。

**2022的负数语义是“欠同种道具100个”**：已享有的VIP效果不在本单擅自倒扣，但下一次获得2022会先还债。其他案件须先辨业务性质：我方事故多发按封顶，主动撤销按经批准的完整冲正；不能机械套用，也不能据此擅自操作未授权订单。

### 仅当生产GM不可用时的改表备用案（未实施，需leader转用户批）

主方案已找到挂债GM，因此**不为备用案预先改仓库或创建会重复扣回的MR**。若生产querydebt/adddebt不存在或权限拒绝，先停止本批、邮件不发，再按 [备用提案JSON](执行单_全额欠账_v2/fallback_debt_config_proposal.json) 走：

- 基线/目标分支：**master→master**；建议源分支`fix/ai45301-2803199-full-debt-20261123`，批准后仅D盘独立稀疏WT实施。
- 唯一配置文件：`gdconfig/tsv/DebtRecycle__DebtRecycle.tsv`；PlayerID=2803199、ServerID=2880，一行四个AssetList：

```json
[{"ID":52003,"Val":22,"Arg1":0},{"ID":1002,"Val":10000,"Arg1":0},{"ID":1008,"Val":28000,"Arg1":0},{"ID":2022,"Val":100,"Arg1":0}]
```

**每项都不带Arg2封顶标记。** ID按实施时最大行号+1；VersionID必须全局新批次、>既有最大及玩家lastAppliedVersion，不能复用已上线旧版本。若已有本单任何GM入账，先按已核实实扣/新增债务剔除已入账部分，不能再写四项全量。

- MR：拟题`Draft: X3NEW-AI45301 2803199 单笔双倍券撤销全额回收并保留不足欠账`；**尚未创建，无MR号**。配置执行专员负责批准后的改表、WT本地ExportTable.py exit0及Draft提交；不直接推master/dev，不触发jolt、不合MR。
- 热更负责人：**leader协调并明确点名的线上服务端值班程序，当前姓名未指定**；由leader把分支/MR/批次/热更责任人一起转用户审批。**本窗口不自行热更。** 配置热更后在线玩家reload入账、离线玩家登录入账，DebtRecycle行须保留；只在本玩家已入账核实后释放同批返还邮件。

### 更新后的客服草稿（执行全批成功后才可用，当前未发送）

**中文：**

已按您选择的方式为这笔双倍礼包办理游戏内退还，1999金砖和1张礼包双倍券已发送到系统邮件，请领取。该笔礼包对应奖励已全额回收或记入待回收账；当前余额不足的部分将在以后获得相同道具时抵扣。原包11个万能传奇信物在双倍礼包中为22个，界面显示22已是翻倍后的最终数量。对于显示说明不够清楚，以及此前客服错误声称奖励没有完整发放，我们向您致歉。本期该档已购次数保留，返还券可用于其他符合条件的未购礼包。

**English：**

We have processed the in-game refund you selected for this Double Pack purchase. The 1,999 Gold Bars and one Double Pack Coupon have been sent by system mail; please claim the attachments. The rewards from this purchase have been fully reclaimed or recorded as outstanding recovery. Any amount exceeding your current holdings will be deducted when you receive the same items in the future. The original pack contained 11 Universal Legendary Tokens; the Double Pack contained 22, so the displayed 22 was already the doubled total. We apologize for the unclear display and our earlier inaccurate reply stating that rewards had not been fully delivered. This pack's purchase limit for the current event remains unchanged; the returned coupon may be used on other eligible unpurchased packs during the event.

邮件英俄正文见本版mail_payload.json，仅承诺游戏内返还，不再出现“不会形成欠账”的旧客服话术。当前没有发送、没有回工单。

### 当前回报

| 已做 | 待leader确认 | 未做/未核 |
|---|---|---|
| 已撤销v1效力；核出现役adddebt可挂债；2022欠账持久化/未来入账抵扣链已查；四项全额payload及离线dry-run、同批邮件和新客服草稿已准备 | **审阅v2后回复“执行”**；如改走配置备用案，还需用户批准及明确线上热更负责人 | 生产querydebt/AddDebt未提交；生产实际GM注册/权限、债务基线/实扣/余债、mailId/GM opId/投递/领取均未核；配置/MR/热更均0 |


---


## 已核付费画像与订单事实（21:15只读核查，数据截至20:00）

## 付费画像

对象：Blackbeard，UID **2803199** / 服 **2880**；注册 **2026-09-25 19:01:48.880**，本次工单注册59天、版本0.10.4818.4844。Datain最新可取R级快照11-22为 **`daR（大R）`**，AI-45301当日字段也为daR，**不是chaoR（超R）**，分级以BI与工单字段为准。

| 窗口（北京时间） | 美元归一付费额 | 成功付费笔数 |
|---|---:|---:|
| 累计至11-23 20:00 | **$2,768.76** | **224** |
| 近30×24小时：10-24 20:00～11-23 20:00 | **$1,404.68** | **132** |
| 黑五期间：11-21 00:00～11-23 20:00 | **$41.92** | **8** |
| 今天：11-23 00:00～20:00 | **$11.94** | **6** |

口径：ods_user_order，UID跨服全历史，pay_status=1且actual_charge>0，金额sum(pay_price)，224个order_id均唯一。累计值与订单中max(total_pay_price)=$2,768.76一致；注册日已核，2026年分区覆盖全59天。累计分渠道：GP美元现金84笔/$1,281.16；TOKEN金砖消费140笔/$1,487.60。这里是Datain礼包付费/消费的美元归一口径，TOKEN actual_charge不是美元，网页充值额不再叠加。**不是在核他现金充值/退款可退额度。** 最新成功付费11-23 08:03:55.371；今天仍有6笔消费，不能据此保证后续留存。

## 争议订单与逐项到账

本期11-21起只查到 **1笔双倍券专用SKU订单**，与早期“Legendary Token Pack、22×2”的玩家原话吻合；最新工单确认退款仅针对这次购买。

| 项目 | 已核值 |
|---|---|
| 订单ID（BI） | `7710601263657779205` |
| 时间 | **2026-11-21 20:30:55.705 北京时间** |
| 券包 / 原包 | **3740007 / 2810006，传奇信物礼包** |
| 档位 | PackPrice111，标价 **$19.99** |
| 实际支付 | **1999金砖**，currency_type=TOKEN、pay_channel=63、pay_status=1；不是本次新发生的GP现金直扣 |
| 消耗券 | **3740000×1**，同毫秒扣除，库存1→0 |
| 发货 | 同毫秒4条buy_gift奖励流水，reason_sub_id=3740007，逐项与专用包Reward相等 |

| 道具 | 原包2810006 | 券包3740007最终配置 | 实际到账 | 是否足额 |
|---|---:|---:|---:|---|
| 万能传奇信物 Item_52003 | 11 | **22** | **22** | 是，核心翻倍 |
| 冒险阅历 Item_1008 | 14,000 | **28,000** | **28,000** | 是，核心翻倍 |
| 钻石 Item_1002 | 10,000 | **10,000** | **10,000** | 是，附属奖励未翻倍 |
| 100 VIP点数道具 Item_2022 | 100个 | **100个** | **100个** | 是，100个道具各含100VIP点数，勿写成仅100VIP点 |

配置链：ActvGiftCouponPack3740007→OriginalPackID2810006、CoreItemIDs52003/1008→Pack.Content3740207 / 原包15914006→Reward固定数量。配置快照来自此前体检master `1548c76d3e109c7c31c1a02a329924ceec8c3caa`；该Reward源已与实际出现的4844/4026构建源逐字节对过，原始表留在体检证据目录。本轮独立重取此玩家订单/资产，并重新逐项核对，未只复述旧报告。道具中文名另从本机origin/master Item表只读确认。

发货依据是资产增加流水，不是当前背包余额：例如信物到账后总库存112，不代表本单发了112。券随后20:31:06领取2张、11-22领取1张，不是重复扣券或退款回券。钱包流水另证：20:30:10.429网页入账5000金砖，余额253→5253；45秒后本单扣1999，余额5253→3254。5000金砖原充值的真实现金金额、平台资金单及可退状态未核，不能把$19.99券包消费标价等同于原充值退款额。见evidence/disputed_gold_debit.json；不可把金砖商品单当GP退款单。

## 客服原话与本次升级

原工单：[AI-45097](https://jira.tap4fun.com/browse/AI-45097)，AICS `6b018f5f86e2a55ed25dcd6c`；跟进单 `6b03252e86e2a55ed2614625`；本次[AI-45301](https://jira.tap4fun.com/browse/AI-45301)，[AICS最新单](https://igame.tap4fun.com/#/aics/all?ticketId=6b0439d386e2a55ed2638f1b&gameId=1090)。本轮3个聊天线程只读回取。

- **11-21 23:23～23:25，PLAYER**：明确说看到了“22”和上方“×2”，因此期待22×2；接受补齐所见承诺或退款。这证明是展示预期争议，不能只说他没有看规则。
- **11-22 00:17:50，SYSTEM**：称已报研发，给追踪号`6ad3b`。该号有效性/对应真实单未核。
- **11-23 01:24:04，SYSTEM（消息6b03253486e2a55ed2614629）**：原文关键句 **“the advertised x2 rewards weren't fully delivered”**，并称这是`6ad3b`下的已知问题、退款请求已一并记录。该断言与实际足额到账不一致，容易把“玩家期待44”升级为“官方已承认漏发”。后续SYSTEM多次重复该编号及“退款或双倍奖励”的等待口径，没有承诺退款批准。
- **11-23 21:05:48，SYSTEM**：才明确改为“显示数量已是翻倍后的实际数量，不会再额外翻倍”，并称描述将优化；这里记录的是答复内容，不等于已验证文案改完。
- **21:06:27～21:06:42，SYSTEM**：再次追问退款原因和是否还涉及别的购买，虽然玩家已经解释；PLAYER 21:06:57回复 **“Just that”**，本次仅这单。21:07:22再次坚持“按展示发或退款”。

完整节选、时间、消息ID见 [客服原话摘录](客服原话摘录.md)；原始JSON在evidence/客服关键消息.json，全部聊天保留D盘原始证据。**SYSTEM错误确认缺发以及后续改口，是值得安抚的独立原因；不是发奖代码少发的证据。**

历史方案只供审计：[21:15初查报告](初查报告_2115.md)、[已废弃v1](执行单/执行方案.md)。两者旧建议均不可作为执行依据。
