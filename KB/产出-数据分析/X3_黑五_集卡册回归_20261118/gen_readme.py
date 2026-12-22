# -*- coding: utf-8 -*-
"""README.md 全部数字从 gt.json / data/ 生成（11-19 起：防止换水位后 README 手写数过期）。运行：python -X utf8 gen_readme.py
定性判断（结论措辞、建议、未核）写在本文件里；换水位后先看数字方向是否还成立再改措辞。"""
import json
from pathlib import Path
P = Path(__file__).resolve().parent
g = json.load(open(P / 'gt.json', encoding='utf-8'))
RS = ['1超R', '2大R', '3中R', '4小R', '5非R']; RN = lambda r: r[1:]
pct = lambda x: f"{100 * x:.1f}%"; usd = lambda x: f"${x:,.2f}"; n = lambda x: f"{x:,}"
M = g['meta']; den = g['denominator']; pen = g['penetration']; cc = g['pay_cardbook_cash']; ck = g['pay_incl_skin']; dia = g['diamond']
dsr = g['diamond_share_r']; col = g['collect']; ch = g['chapters']; opt = g['optional']; soc = g['social']; dvp = g['done_vs_path']
crc = g['chapter_reward_claims']; tr = g['trend_utc']; bsm = g['box_share_main']; iap = {x['name']: x for x in g['iap']}
tot, totk = cc['合计'], ck['合计']
six = sorted([c for c in g['card_own'] if c['star'] == 6], key=lambda c: c['owners'])
o34 = [c['own_rate'] for c in g['card_own'] if c['star'] in (3, 4)]
_cu = json.load(open(P / 'data' / 'q_card_user.json', encoding='utf-8'))
def _q(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))]
rc = {}
for r in RS + ['合计']:
    us = [u for u in _cu if r == '合计' or u['r'] == r]; k = len(us); ns = sorted(u['n'] for u in us)
    rc[r] = dict(holders=k, avg=sum(ns) / k / 54, med=ns[k // 2] if k % 2 else (ns[k // 2 - 1] + ns[k // 2]) / 2, p75=_q(ns, .75),
                 ch=[sum(1 for u in us if u[f'g{i}'] == 9) / k for i in range(1, 7)], ge45=sum(1 for x in ns if x >= 45) / k, full=sum(1 for x in ns if x == 54))
H = 72; days_left = 17
def tbl(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])
d0, d2 = tr[0], tr[-1]
L = []
L.append(f"# X3 黑五节日集卡册「金秋黑金鉴藏册」期中回归（FINAL，数据截止 {M['watermark_utc']}，18 号全天）\n")
L.append("受众关心：现在卖得好不好、玩家卡在哪、剩下的天数要不要加卡包或调自选。\n")
L.append(f"> 11-19 更新：窗口从 11-18 05:00 UTC（53h）延到 11-19 00:00 UTC（{H}h，D0/D1/D2 三个 UTC 全天）；新增「各 R 级卡册钻石占全部钻石消耗比例」。11-18 版数据备份在会话 scratchpad，未入库。本文件由 `gen_readme.py` 生成，别手改数字。\n")
L.append("## 大白话结论")
L.append(f"1. **钻石消耗很好，现金一般。** 卡册界面、每日礼包和货架是 11-16 08:00（北京）= 00:00 UTC 才上的，到现在 {H} 小时：卡册现金 **{usd(tot['rev'])}**（2081001–006），付费玩家付费率 **{pct(tot['pay_rate'])}**，ARPU **{usd(tot['arpu_payer'])}**，ARPPU **{usd(tot['arppu'])}**，占同期全游戏收入 {pct(tot['share_of_window_rev'])}；算上 $49.99 皮肤礼包是 {usd(totk['rev'])}。钻石货架消耗 **{dia['合计']['gems']/1e6:.1f}M 钻**（按 500 钻=$1 约 ${dia['合计']['usd_eq']:,.0f}，**{n(dia['合计']['users_distinct'])} 人**在花，非R 花了 {dia['5非R']['gems']/1e6:.1f}M）。设计里「主要消耗钻石」这一条做到了。")
L.append(f"2. **卡册钻石只占全部钻石消耗 {pct(dsr['合计']['share'])}，各 R 级差不多**（" + "、".join(f"{RN(r)} {pct(dsr[r]['share'])}" for r in RS) + f"）。卡册货架 {dsr['合计']['gems_cb']/1e6:.1f}M 钻放到同窗口全游戏 {dsr['合计']['gems_all']/1e6:.0f}M 钻消耗里只是一小块；有没有挤占别的钻石用途、免费钻 / 充值钻各占多少，都没核。")
L.append(f"3. **现金基本只有超R 在掏。** 超R 拿走现金线 {pct(cc['1超R']['rev']/tot['rev'])}，付费率 {pct(cc['1超R']['pay_rate'])}；中R 以下付费率都在 {pct(cc['3中R']['pay_rate'])} 以下。鉴赏证 {cc['合计']['pass_buyers']} 人买，其中 {cc['1超R']['pass_buyers']} 人是超R。现金逐日走低：D0 {usd(d0['cash_cb'])} → D2 {usd(d2['cash_cb'])}（{100*(d2['cash_cb']/d0['cash_cb']-1):+.0f}%），鉴赏证 {d0['pass_orders']}→{d2['pass_orders']} 单、每日礼包 {d0['daily_orders']}→{d2['daily_orders']} 单。")
L.append(f"4. **头部已经毕业，大众还很浅。** 已有 **{dvp['done']} 人集齐 54 张**，鉴赏证买家里 **{pct(dvp['done_rate_pass'])}** 已集齐，这批人后面没东西可买了；可持卡的 {n(col['holders'])} 人中位只有 **{col['median_cards']:.0f}/54 张**，第 1 章完成率 {pct(ch[0]['done_rate_holder'])}。")
L.append(f"5. **卡点卡只有三张 6★**（" + "、".join(f"{c['name']} {c['owners']} 人" for c in six) + f"，拥有率 {pct(six[0]['own_rate'])}–{pct(six[-1]['own_rate'])}），3★/4★ 每张拥有率都在 {pct(min(o34))}–{pct(max(o34))}。大众是卡在「张数不够」，不是卡在某张卡上。")
L.append(f"6. **自选宝箱**：一共拿到 {n(opt['got'])} 个，选了 {n(opt['cards_picked'])} 张卡，**还有 {opt['unused_total']} 个没用（{opt['unused_users']} 人）**，其中 {opt['unused_ge2_users']} 人手上压着 2 个以上；选卡时 6★ 占 {pct(opt['pick_by_star']['6']/opt['cards_picked'])}。")
L.append(f"7. **建议**：别给头部加量，也别再放宽自选；先把已经配了卡箱、但还没开出来的渠道按时上（巡游集市 P2–P4、限时抢购阶段奖、命运轮兑换），最后一周发组定向补缺包；提醒那 {opt['unused_total']} 个没用的自选。（普通价一键全买 2081004 按设计已砍，只保留鉴赏家折扣版，0 单是预期，11-18 用户确认。）\n")
L.append("报告（单文件、无外链、无图片，可直接转发）：`X3_黑五集卡册回归_FINAL.html`。demo（带内网登录）：https://demo.tap4fun.com/x3_bf_cardbook_regression_5cd1/ （换数后要重发；登录闸门只注入在上传副本里，不改本 FINAL）。\n")
L.append("## 口径一句话")
L.append(f"- 主窗 {M['window_main_utc']}；收集类从 11-13 00:00 UTC 算（卡册随 106911 预购解锁，那几天只能用兑换箱开卡）。全服不剔服。")
L.append(f"- 分母：主窗总付费人数 **N={n(den['合计']['payers'])}**，主窗活跃 {n(den['合计']['actives'])}。")
L.append("- R 级是**自定义的**：按 `dl_user_pay_info@11-15` 累计付费分档（官方 R 级表这次没有权限）。所以和往期报告的 R 级不能直接比。")
L.append("- 详见 `口径统一.md`。\n")
L.append("## 关键数（都从 gt.json 来）")
L.append(tbl(['模块', '数'], [
    ['打开节日册', f"{n(pen['合计']['openers'])} 人 = 主窗活跃 {pct(pen['合计']['open_rate_active'])}；付费玩家 {pct(pen['合计']['open_rate_payer'])}；超R 付费玩家 {pct(pen['1超R']['open_rate_payer'])}"],
    [f"章节完成（持卡人 {n(col['holders'])}）", " / ".join(f"第{i+1}章 {c['done']}" for i, c in enumerate(ch)) + f"；全齐 {col['full54']}"],
    ['章奖领取对账', f"第1–4章按卡算完成 {n(crc['expected_ch1to4_from_cards'])} 次，实际领自选 {n(crc['230014_rows_ch1to4'])} 次；第6章 {crc['expected_ch6_from_cards']} vs {crc['ch6_52003_users']}；全齐 {col['full54']} vs 领册奖 {crc['book_82050_users']}"],
    [f"卡册现金（分母 N={n(den['合计']['payers'])}）", f"{usd(tot['rev'])}，买家 {tot['buyers']}，付费率 {pct(tot['pay_rate'])}，ARPU {usd(tot['arpu_payer'])}，ARPPU {usd(tot['arppu'])}"],
    ['分 SKU', " / ".join(f"{k} {usd(v['rev'])}（{v['buyers']} 人）" for k, v in iap.items())],
    ['日趋势（UTC）', "；".join(f"{t['d_utc'][5:]} 现金 {usd(t['cash_cb'])}、付费率 {pct(t['pay_rate'])}、钻石 {t['gems']/1e6:.2f}M" for t in tr)],
    ['互赠 / 回收', f"互赠 {n(soc['donate_total'])} 张（{soc['donate_givers']} 人送给 {n(soc['donate_receivers'])} 人）；回收 {n(soc['recycle_total'])} 张（{soc['recycle_users']} 人）→ 换到 {n(soc['stars_earned'])} 鉴赏星，已花掉 {pct(soc['stars_spent']/soc['stars_earned'])}"],
    ['主窗卡箱来源', f"{pct(bsm['cash_share'])} 来自现金礼包、{pct(bsm['gem_share'])} 来自钻石货架，其余来自兑换、星商店和手册首得"],
]) + "\n")
L.append("""## 有没有配套的卡包投放
已在线、并且确实发了卡箱的渠道：黑五珍宝集市 101357（福箱勋章兑换）、巡游集市 101358（大富翁航海币，P1）、920 每日礼包、皮肤礼包 2081007、钻石货架 1602 / 1603、鉴赏星商店、章节奖励、手册首得轨。

**配了卡箱、但截至水位一个都没入账的**：巡游集市 P2–P4（101359–61）、限时抢购 101049 / 101051 的阶段奖、命运轮兑换 103793、鱼币兑换 10072108。它们各自什么时候上线，没有核过。

## 对比
没法做同天数对比：X3 这是第一本节日册，万圣、周年都没有节日册。报告第 4 章只给了两个参照，都不同构，只能看方向：常驻册「大收藏家」和数值模型。

## 未核
- 官方 R 级表没有权限；12-06 结束时间是用户给的，iGame 部署单没核。
- 独立抽卡热更（!5629）、自选修复（!5571/!5572）是否已发 DLC / 热更没核；AI-44605 内容没读；后续卡箱渠道排期没核。
- 钻石里免费钻和充值钻各占多少没拆。
- ☠ **R 级有偏差（11-19 发现，未修）**：`dl_user_pay_info` 不含 TOKEN 币种订单，只用 TOKEN 付费的玩家被分进「非R」。非R 全齐 4 人里 3 个是这种（2670375 累计 $18.1k、2234406 $13.7k、2631772 $499），真正 0 充只有 2118493（靠宝箱 82 张、集市兑换 51 张、钻石货架 10 张、好友赠送 9 张集齐）。窗口内 TOKEN 订单 592 人 / $47.7k，非R 档的人数和金额都被污染，修法 = R 级改用 ods_user_order 全币种累计。

## 产物 / 复跑
- `gen_sql.py`（窗口常量 S0/S/E、分区 PD/PDM、余额快照日写在文件里）→ `sql/`；`q.py <name…>` 跑 Datain → `data/`
- `compute.py` → `gt.json` → `gen_html.py` → `X3_黑五集卡册回归_FINAL.html` → `audit.py`（渲染值对 gt、无外链）→ `gen_readme.py` → 本 README
- 期末复跑：改 `gen_sql.py` 的 E、PD/PDM 上限、`q_bal` 快照日，整批 `q.py` 重跑，再按上面顺序跑；`gen_readme.py` 的 `H`、`days_left` 和 compute.py `meta` 的窗口文字同步改。
- 只读：没改配置、代码，没有 push。
""")
L.append(f"## 各 R 级卡册钻石占全部钻石消耗（11-19 用户要）")
L.append(f"同窗口（{M['window_main_utc'].split('（')[0]}）。全部钻石消耗 = `ods_user_asset` Item_1002 change_type=2 的所有 reason；卡册钻石 = reason=shopitem_buy_item 且 reason_sub_id 1602_*/1603_*（与 gt.diamond 逐档对账一致）。\n")
L.append(tbl(['R级', '花钻人数', '全部钻石消耗', '卡册钻石', '**卡册占全部钻石**', '卡册花钻人数', '占花钻人数'],
             [[RN(r) if r != '合计' else '**合计**', n(dsr[r]['u_all']), f"{dsr[r]['gems_all']/1e6:.2f}M", f"{dsr[r]['gems_cb']/1e6:.2f}M", f"**{pct(dsr[r]['share'])}**",
               n(dsr[r]['u_cb']), pct(dsr[r]['u_cb'] / dsr[r]['u_all'])] for r in RS + ['合计']]) + "\n")
L.append("## 分 R 卡池完成率")
L.append(tbl(['R级', '持卡人', '平均完成率(张/54)', '中位张数', 'P75', '第1章完成', '第5章', '第6章', '≥45张', '全齐'],
             [[RN(r) if r != '合计' else '合计', rc[r]['holders'], pct(rc[r]['avg']), f"{rc[r]['med']:g}", rc[r]['p75'], pct(rc[r]['ch'][0]), pct(rc[r]['ch'][4]), pct(rc[r]['ch'][5]),
               pct(rc[r]['ge45']), rc[r]['full']] for r in RS + ['合计']]))
L.append("分母=持卡人（至少有 1 张卡）。R 级为自定义（累计付费分档），不能与往期报告直接比。\n")
L.append("## 集卡册 ARPC")
L.append(f"口径：模块 ARPC = 集卡册流水 ÷ 窗口内全游戏去重付费人数（memory feedback_arpc_core_metric）。窗口 {H} 小时，付费人数 {n(den['合计']['payers'])}。\n")
L.append(tbl(['R 级', '窗口付费人数', '集卡册现金', '**现金 ARPC**', '含 $49.99 皮肤礼包', '**含皮肤 ARPC**', '全游戏 ARPC（参照）'],
             [[RN(r) if r != '合计' else '**合计**', n(den[r]['payers']), usd(cc[r]['rev']), f"**{usd(cc[r]['arpu_payer'])}**", usd(ck[r]['rev']), f"**{usd(ck[r]['arpu_payer'])}**",
               usd(den[r]['rev'] / den[r]['payers'])] for r in RS + ['合计']]))
L.append(f"- 钻石货架不算流水：{dia['合计']['gems']/1e6:.1f}M 钻 ≈ ${dia['合计']['usd_eq']:,.0f}，除以同一批付费人数是 {usd(dia['合计']['usd_eq']/den['合计']['payers'])}；花钻的人里大量非付费玩家，只当量级参考，不能跟现金 ARPC 相加。\n")
L.append("## 集卡册付费率（两种分母）")
L.append(tbl(['R 级', '活跃', '付费人数（全游戏付费率）', '现金买家', '占付费玩家', '占活跃', '含皮肤买家', '占付费玩家', '占活跃'],
             [[RN(r) if r != '合计' else '**合计**', n(den[r]['actives']), f"{n(den[r]['payers'])}（{pct(den[r]['payers']/den[r]['actives'])}）", cc[r]['buyers'], f"**{pct(cc[r]['pay_rate'])}**",
               pct(cc[r]['buyers'] / den[r]['actives']), ck[r]['buyers'], f"**{pct(ck[r]['pay_rate'])}**", pct(ck[r]['buyers'] / den[r]['actives'])] for r in RS + ['合计']]) + "\n")
L.append("### 付费率放到往期节日模块里看")
L.append("同口径：模块买家 ÷ 该模块窗口的全游戏付费人数。往期数取自 `X3_万圣_整体回归_20261109\\README.md` 和 `深海节&世界杯回归\\数据口径统一.md`。")
L.append(tbl(['模块', '窗口', '付费率'], [[f"**黑五集卡册（现金 / 含皮肤）**", f"**{H//24} 天（{H} 小时）**", f"**{pct(tot['pay_rate'])} / {pct(totk['pay_rate'])}**"],
    ['万圣大富翁（每期）', '4~5 天', '27~32%（周年 27~38%）'], ['万圣福箱·夜玫瑰', '10 天', '26.0%（周年开箱首轮 23.4%）'], ['万圣猜酒杯', '5 天', '20.0%'],
    ['深海每日礼包（$4.99×5）', '7 天', '18%'], ['万圣弹珠·阿迪娜', '7 天', '15.7%'], ['周年福箱第 2 期', '7 天', '9.1%']]))
L.append(f"读法：窗口越长付费率越高；往期窗口都比它长，只看方向。差距主要在中R 以下（{pct(cc['3中R']['pay_rate'])} 及以下），超R {pct(cc['1超R']['pay_rate'])} 已与主力模块持平。")
open(P / 'README.md', 'w', encoding='utf-8').write("\n".join(L) + "\n")
print("README ok")
