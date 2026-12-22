"""把 gt.add_sku / gt.limit 渲染成「11-30 续」节，追加到 md 末尾（render_md.py 之后跑；已有该节则先删再追加）。"""
import json
MDP = '../券SKU调整空间_20261130.md'
G = json.load(open('../券SKU调整_gt.json', encoding='utf-8'))
A, L = G['add_sku'], G['limit']
m = lambda v: (f"${v:,.0f}" if v >= 0 else f"−${-v:,.0f}")
md = lambda v, d: f"{m(v)}（日均 {m(v / d)}/天）"
H = '## 11-30 续：新增SKU与限购放开'
o = []
w = o.append
w(H)
w('> 用户 11-30 批：①双倍券撤地牢 3 包后补位 + 额外加包；②两券在售挂券包限购能不能放开。口径不变。数字真源 = `券SKU调整_gt.json` 的 `add_sku` / `limit`（脚本 `券SKU调整_sql/limit_calc.py` → `build_add.py` → `render_add.py`）。')
w('')
w('### 续·结论')
p = {x['pack']: x for x in A['picks']}
w(f"1. **补位不用改代码的只有 3 个位置**：服务端把双倍包 ID 写死在 3740001~3740019，客户端专区固定 10 个族行（地牢是第 10 行）。撤掉地牢后，把 3740017~019 改成新内容，仍用第 10 行，只改配置。**推荐放股权币族**：2014007 $1.99、2014008 $4.99、2014006 每日股契 $1.99，三档同族、能放在同一张卡里左右切。第 4 个起要改服务端 ID 范围（热更）+ 客户端加族行（DLC）。")
w(f"2. **额外再加（要改代码）：格蕾丝技能书 19026、技能冷却药剂 12907**；争霸转盘 2006010 可评估，但没有同形式类比，倍数未核。")
w(f"3. **参考倍数（类比估计，不是预测）**：道具获取型、高基线（19026、12907）照治疗药水 ×{A['analog']['A_hi']['x_range'][0]}~{A['analog']['A_hi']['x_range'][1]}；股权币 $1.99/$4.99 ×{A['analog']['A_mid']['x_range'][0]}~{A['analog']['A_mid']['x_range'][1]}；每日股契 ×{A['analog']['B_daily']['x_range'][0]}~{A['analog']['B_daily']['x_range'][1]}。19026 的基线是治疗的 2.7 倍、买家只有 71 人，实际可能低于下沿（未验证）。")
w(f"4. **每日特惠 60001/60002、材料周卡、储蓄罐做不成双倍包**：每日特惠 Pack.Content 为空，内容按天生成，没有固定内容可以 ×2；周卡和储蓄罐不是一次性发货。")
db = L['dbl_coupon_binding']; ds = L['dis_coupon_binding']; ex = L['dis_exposure']
w(f"5. **双倍券限购：只建议放 3 个包到 2（未验证）**——治疗 $1.99、加速 $4.99、英雄美酒 $4.99，这 3 个包到顶后又按原价买原包的人占 5.9%~7.1%。其余 13 个包不放。券不是约束：{db['buyers']} 个双倍券买家里 {db['with_left_coupon']} 人（{db['with_left_pct']}%）手里还有券。放开要改服务端：限购是写死的「买过 / 没买过」，不读 Pack.BuyCount。送的道具不计成本，所以不算敞口。")
w(f"6. **折扣券二期 8 个包都不放**：3 天天天买满的买家最多只占 7.0%（280002），其余 ≤4.3%；用券人里 {ds['with_left_at_recycle']}/{ds['users_used']} 期末还有券。卡人的是每人 12 次用券（2 + 返券 10），不是限购：二期每人 3 天能买到的挂券次数是 63 次。如果全部放到每天 2，真金让利敞口上限 {md(ex['if_all_n2_upper_3d'], 3)}（一期实际让利 $1,483），只算天天买满的人是 {md(ex['if_all_n2_touch3_3d'], 3)}。")
w('')
w('### 续·一、双倍券新增 SKU（候选 6 个）')
w(f"{A['trend_rule']}。形式：{A['form']}。容量：{A['capacity']}。")
w('')
w('| 原包（价位） | 近 14 天日均（总额） | 复购率 | 付费玩家购买率 | 付费玩家 ARPU | 趋势（相对大盘） | 是否高频消耗 | 原包内容 → 双倍包内容 | 参考倍数（类比估计） | 说明 |')
w('|---|---|---|---|---|---|---|---|---|---|')
for x in A['picks']:
    xr = f"×{x['x_range'][0]}~{x['x_range'][1]}（{x['analog']}）" if x['x_range'] else '无类比，未核'
    w(f"| {x['pack']} {x['name']}（${x['price']}） | {m(x['per_day_14d'])}/天（{m(x['usd_14d'])}） | {x['repeat_pct']}% | {x['payrate_pct']}%（{x['buyers']} 人） | ${x['arpu_payer']} | ×{x['trend']}（×{x['trend_rel']}） | {x['high_freq']} | {x['content']} → {x['double_content']} | {xr} | {x['x_note']} |")
w('')
w('类比组（`add_sku.analog`）：')
for k, a in A['analog'].items():
    w(f"- **{k}** ×{a['x_range'][0]}~{a['x_range'][1]}：{a['desc']}")
w('')
w('没选的：' + '；'.join(f"{k}（{v}）" for k, v in A['not_picked'].items()) + '。')
w('分母：付费玩家购买率 / ARPU 分母 = 14 天 82 服付费玩家 ' + str(G['cand']['payers_14d']) + '。')
w('')
w('### 续·二、限购放开')
w(L['rule'] + '。')
w('')
w('**双倍券 16 个留存包**（券期 11-21~29；分母 = 该双倍包买家）')
w('')
w('| 双倍包 | 现限购 | 买家 = 触顶（触顶率） | 触顶后又买原价原包 | 截至 11-29 仍有余券 | 两样都有 | 建议 | 理由 |')
w('|---|---|---|---|---|---|---|---|')
for r in L['dbl']:
    w(f"| {r['coupon_pack']} {r['name']}（${r['price']}） | 每期 1 | {r['cpn_buyers']}（{r['touch_rate_pct']}%） | {r['touch_and_orig_fullprice']}（{r['touch_and_orig_pct']}%），原价单 {r['orig_fullprice_orders_by_touch']} | {r['touch_with_left_coupon']}（{r['touch_with_left_coupon_pct']}%） | {r['touch_orig_and_left']} | **{r['recommend']}** | {r['reason']} |")
w('')
w(f"- 券：{db['note']}；用满 6 张的买家 {db['used_all_6']} 人。")
w(f"- 怎么改：{L['dbl'][0]['how']}。")
w('')
w('**折扣券二期 8 个在售包**（用一期 11-26~28 数据；分母 = 该包券期买家）')
w('')
w('| 包 | 现限购（来源） | 买家 | 单人单日最多 | 3 天天天买满（触顶率） | 同包既用券又按原价买 | 天天买满且期末还有券 | 单次让利 | 放到每天 2 的敞口：上限法 / 触顶法（3 天） | 建议 | 理由 |')
w('|---|---|---|---|---|---|---|---|---|---|---|')
for r in L['dis']:
    w(f"| {r['pack']} | {r['limit_now']}（{r['limit_src'][:18]}…） | {r['buyers']} | {r['max_orders_user_day']} | {r['touch_3of3']}（{r['touch_3of3_pct'] if r['touch_3of3_pct'] is not None else '—'}%） | {r['disc_and_fullprice']} | {r['touch3_with_left_coupon']} | ${r['give_per_use']:.0f} | {m(r['exposure_if_n2_upper'])} / {m(r['exposure_if_n2_touch3'])} | **{r['recommend']}** | {r['reason']} |")
w(f"| 合计 | | | | | | | | {md(ex['if_all_n2_upper_3d'], 3)} / {md(ex['if_all_n2_touch3_3d'], 3)} | | |")
w('')
w(f"- 限购来源：罗盘链 = {L['dis'][0]['limit_src']}；珍宝罐 = {L['dis'][5]['limit_src']}。")
w(f"- 券：{ds['note']}。")
w(f"- 敞口：{ex['formula']}。{ex['per_user_cap']}。{ex['reachable_uses_now']}。")
w('- 老虎机币连锁 3791101~105（Pack.BuyCount 1/1/1/1/5 × 103791.PackDailyRefresh=1 ⇒ 每天）：11-30 才开卖，没有券期数据，触顶率**未核**。')
w('')
w('### 续·未核')
w('- 新增双倍包的倍数全部是类比估计（未验证）；2006010 没有类比，倍数未核。')
w('- 每日特惠的内容生成规则（为什么 Pack.Content 为空、内容从哪来）未核。')
w('- 第 4 个起新增双倍包要改的服务端 ID 范围 / 客户端族行，改动量和人天未核。')
w('- 双倍券限购从 1 放到 2 的服务端改法（purchased 布尔改计数，涉及收据/退款/补发）未核。')
w('- 「到顶后又买原价原包」没分先后顺序（可能是先买原包、后用券），未验证。')
w('- 珍宝罐每日一次是 memory 记录的服务端行为（只在发货时写、下单不校验），本次只从数据侧核到单人单日最多 1 单。')
w('- 老虎机币连锁的触顶率和敞口未核。')
s = open(MDP, encoding='utf-8').read()
if H in s:
    s = s[:s.index(H)].rstrip() + '\n'
open(MDP, 'w', encoding='utf-8').write(s + '\n' + '\n'.join(o) + '\n')
print('appended', len(o))
