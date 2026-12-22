---
name: reference_x3_dup_purchase_comp_audit
description: X3「同一活动重复上线→玩家重复付费」补偿名单的核查口径（以2026-09-04周年福箱BP为实例），含查漏SQL三步
metadata:
  node_type: memory
  type: reference
---

活动被重复部署（同一 cfg 上线两份）导致玩家把同一档礼包买两次时，**补偿名单是否有漏**的核查三步。实例＝2026-09-04 周年庆福箱通行证（W1 BP）重复上线。

## 一条命令跑完
`python C:\ADHD_agent\KB\方法论\tools\x3_dup_purchase_audit.py --comp <已补名单.txt>`（默认参数=本案；换案子改 `--iaps/--date/--cutoff`）。下面是它背后的口径，手查时照着走。

## 三步查漏（全在 datain，`--datasource TRINO_HF` 必带）
1. **锁定重复的 iap**：`SELECT iap_id,currency_type,count(*) orders,count(distinct user_id) users FROM v1090.ods_user_order WHERE partition_date BETWEEN .. AND pay_status=1 AND iap_id IN (<该模块全部档位>) GROUP BY 1,2` → **orders>users 的就是被重复买的档**；orders=users 的档没事。⚠️同族里可重复购买的包（钥匙包/直升等级包）天然 orders>>users，先用 `v1090.dim_iap` 的 `iap_id_name_en`/`iap_type2='通行证BP'` 排除。
2. **出重复买家全集**：`GROUP BY server_id,user_id,iap_id HAVING count(*)>1`。**GROUP BY 里千万别带 currency_type**——同一人两笔可能一笔 usd 一笔 TOKEN/本地币，带上就各算 1 次静默漏人。
☠ `query_trino.py --limit` **默认只有 100 行且静默截断**——本案两次被它骗（以为只有 3 个人有重复领取），任何「看着人数太少」先确认 limit。
3. **验补偿是否真落地**：补偿走 iGame 发邮件/GM 时，`ods_user_asset` 里 `reason_id='igame'`（`change_type='1'`）就是补偿到账行，**金额与 payload 一一对得上**；查不到=没发或没领。代币(InnerCurrency)不进 asset 表，只能看 GM 结果 json。

## 分情况补的口径（实例值，换案子照抄结构）
- 真实付费（usd/本地币）→ 不退款，补**万能橙信物 Item_52003**；代币付费（currency_type=TOKEN）→ 补**金砖 Item_1700** 2000/3000（＝按 $19.99/$29.98 全额）。
- 补多少 = **基准 − 已从重复那份BP领到的奖励**。基准：至尊档($19.99)dup=15 信物、高级档($9.99)dup=9、两档全买(dup $29.98)=24；实发 4~24 不等，就是扣掉已领的。
- **「已领了多少重复奖励」可量化**：`reason_id='activity_battle_pass_score_reward'` 上按 `(user_id,asset_id,change_count)` 开 `lag(created_at)`，**15 秒内的同奖同额相邻两行=两份BP各发一次**，计数即"重复领取对数"（实例 0~31 对，与补偿额反相关）。⚠️BP 奖励行 `activity_id`/`reason_sub_id` 都是空的，**没法按活动实例拆**，只能用这个时间配对法。

## 实例结论（2026-09-04 福箱BP，09-07 复核）
- 同档重复买家 26 人（dup 全部发生在 09-04 当天，之后 W2 BP 130070/71、W3 BP 130057/58 都是 orders=users，未复发）。
- 已补 25 人（17 人信物 + 8 人金砖），**漏 1 人＝服 2050 / 玩家 1848026**（130062 至尊档 $19.99 买两次，09-04 08:49:49 与 08:50:10；asset 表只有一条无关的 igame 钻石500，无补偿到账）。该玩家重复领取 19 对，故按口径应补的量偏小（同档位同量级同行 9~12）。

## 🔴 第二个桶：「一个高级 + 一个至尊」——订单表判不了，必须走游戏侧
同档买两次只是其中一桶。玩家还可能在**两份不同实例上各买一档**（高级在 A、至尊在 B），一份下线就损失一笔——**同档口径完全命中不到他**（2026-09-07 客服报的 1960/1766684 就是这种，09-04 名单和数仓复算都圈不到）。
- **别按「混档」一刀切全补**：买两档本身是正常行为——没出事故的 W2 BP 里 74 个买家有 35 人就是一高级+一至尊，事故当天 68 人这么买且多数在窗口之后（隔几秒买两档是常态）。
- **数仓判不出实例**：order 表没有活动实例 ID，BP 奖励行的 `activity_id`/`reason_sub_id` 也全是空 → 只能出「事故窗口内的混档买家」候选（本案 14 人），交客服/QA 按游戏侧每份实例的购买标记逐人核。
- 窗口下沿怎么定：最后一笔同档重复的时间 ~ 开始跑补偿的时间（本案 10:39~11:51 ⇒ 取 11:00）。

## 补偿之外还有一条链：GM 重新解锁（别只核补偿名单）
这类事故的补救是**两条独立链**，各自会漏，必须分开核：①**补钱**（重复付费的退给他）②**重新解锁付费轨**（把被处理掉那份上的购买在存活/新建的那份上重解）。
- 本案解锁清单＝`C:\Users\linkang\X3_周年福箱通行证_GM清单_20260904.txt`（132 行，`unlockbattlepassscoresuper` 117 / `...advance` 15，**每人一条**），规则＝清单生成时刻前买过的人按最高档给一条。
- ☠**「按最高档给一条」对买了两档的人不够**：服务端 `purchased` 是按档分位的 bitmask（`purchased |= rewardType`，领奖闸 `purchased & rewardType`，见 `ActivityMeta.BattlePassScore.cs`）⇒ **解 super 不连带解 advance**。本案清单里买两档的 62 人全部只拿到 super 一条。
- ☠清单是**某一时刻的快照**：生成前几分钟买的人会漏（本案 2600/2545929 17:00 买、17:12 生成的清单没有他）；也会给错档（1570/853317 买两档却给了 advance）。**核清单必须回数仓重算买家全集再对**。
- 判「这 62 人到底领不领得到」数仓做不到（order/asset 都不带活动实例 ID）⇒ 单点验一个人（补一条 advance 看能不能领）再批量。

- 🟢**补第二轮的量化口径**（2026-09-08 实操）：买两档的人补"另一档"时，**要排掉「那一档是清单生成之后才买的」**——那笔本来就落在存活活动上，补了是白给（本案 62 人里排掉 4 人 ⇒ 58 人）。判据＝该档首笔购买时间 vs 清单生成时刻。
- 🟢**缺服的雪花 id 不用求人**：`ods_user_activity.activity_id` 能取（详见 [[reference_igame_gm_send]] 纠正段），本案补出 2600 服。
- 🟢**二次付费与解锁是正交的两件事**：本案清单里买两档的 62 人中有 15 人属同档重复，**09-04 全部退过**（5 TOKEN 金砖 / 10 usd 信物）⇒ 补解锁不等于要再退钱，先查 `reason_id='igame'` 到账再说。

## 关联
[[reference_x3_datain_asset_query]]（asset_id 带 Item_ 前缀）· [[reference_mail_reissue_kb_path]]（产出路径两件套）· [[feedback_compensation_mail_text_confirm]]（补偿量/文案先确认再发）· [[workflow_data_analysis_must_check]]（TOKEN 口径用 pay_price）
