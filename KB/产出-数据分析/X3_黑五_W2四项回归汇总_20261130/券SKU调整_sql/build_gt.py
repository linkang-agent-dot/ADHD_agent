"""汇总 → ../券SKU调整_gt.json（一个数只算一次，md 只引这里）。
判定规则写在 RULES；逐 SKU 判词 = 人判标签（DJ/SJ）+ 由数字自动拼的依据句（避免手抄数字）。"""
import json
D = json.load(open('raw/dbl_calc.json', encoding='utf-8'))
S = json.load(open('raw/dis_calc.json', encoding='utf-8'))
C = json.load(open('raw/cand_calc.json', encoding='utf-8'))
slot = json.load(open('raw/slot_orders.json', encoding='utf-8'))['rows']
span = json.load(open('raw/actv_span.json', encoding='utf-8'))['rows']

m = lambda v: f"${v:,.0f}" if v >= 0 else f"−${-v:,.0f}"
def rng(a, b):
    lo, hi = sorted([a, b]); return f"{m(lo)}~{m(hi)}"

# 双倍券：标签 + 附注（数字由 row 拼）
DJ = {
 '3740014': ('留', '净增第 1'),
 '3740006': ('留', '原包基线很低，双倍包几乎全是净增'),
 '3740005': ('留', '多送加速=售价 5.04 倍属实，但按口径不计成本'),
 '3740011': ('留', '原包基线 ≈0，几乎全是净增'),
 '3740007': ('留', '两个基线结论一致'),
 '3740003': ('留（加档候选，未验证）', '限购 1 有溢出'),
 '3740001': ('留（加档候选，未验证）', '单量第 1，但原包基线本来就高，倍数最低'),
 '3740008': ('留（加档候选，未验证）', '限购 1 有溢出'),
 '3740002': ('留', '原包基线高，倍数低'),
 '3740004': ('留', ''),
 '3740016': ('留（n<15，波动大）', '净增随基线翻，但两端为正，不支持「下架」'),
 '3740009': ('留', ''),
 '3740010': ('留', ''),
 '3740015': ('留（n<15，波动大）', '两端为正，不支持「下架」'),
 '3740013': ('留（n<15，波动大）', '原包两个基线都是 0 单，全是净增'),
 '3740012': ('留（量小）', '原包基线 ≈0'),
 '3740019': ('撤（或换成候选包）', '净增 ≈0'),
 '3740017': ('撤（或换成候选包）', '净增 ≈0'),
 '3740018': ('撤', 'C2 基线下为负'),
}
for r in D['rows']:
    lab, note = DJ[r['coupon_pack']]
    x = [v for v in (r['lift_x_c1'], r['lift_x_c2']) if v]
    s = (f"双倍包 {r['win_cpn_n']} 单；原包基线 {m(r['base_per_day_c1'])}/{m(r['base_per_day_c2'])}/天（C1/C2）；"
         f"净增 {rng(r['net_c1'], r['net_c2'])}" + (f"，×{min(x)}~{max(x)}" if x else ""))
    if lab.startswith('留（加档'):
        s += f"；{r['cpn_and_orig_buyers']}/{r['win_pair_buyers']} 人窗内同时买了原价原包"
    r['judge'] = lab; r['why'] = s + (f"；{note}" if note else "")

SJ = {
 '207104': ('留', '买家最多'),
 '207106': ('留', ''),
 '207108': ('留', ''),
 '207110': ('留（n<15，波动大）', ''),
 '207112': ('留（空挂）', '连锁末档，两窗 0 单，挂着不产生让利'),
 '208503': ('二期不在售（挖孔 W2 已收）', ''),
 '208504': ('二期不在售', ''),
 '208505': ('二期不在售；挖孔再上时该挂', '挖孔档里倍数最高'),
 '208506': ('二期不在售', ''),
 '208507': ('二期不在售', ''),
 '280002': ('留（13 包里最该留）', ''),
 '280004': ('留（n<15，波动大）', ''),
 '280005': ('留（n<15，观察）', '保守法下 ≈0'),
}
for r in S['rows']:
    lab, note = SJ[r['pack']]
    if r['pack'].startswith('2085'):
        s = f"{r['win_n']} 单（用券 {r['win_disc_n']}）；保守净增 {m(r['net_cons'])}，让利 {m(r['give'])}"
    else:
        s = (f"{r['win_n']} 单（用券 {r['win_disc_n']}），买家 {r['win_buyers']}；净增 {rng(r['net_flat'], r['net_main'])}"
             f"（保守 {m(r['net_cons'])}），让利 {m(r['give'])}")
    r['judge'] = lab; r['why'] = s + (f"；{note}" if note else "")

RULES = {
 'net': '净增 =（原 + 新）合计 − 基线日均 × 天数 × 抬升系数；只额外扣族外挤压（DID）。两券 DID 只在族/包组层面算过：双倍券族外挤压 $0（双倍券口径统一 §10）；折扣券用券人非挂券花费 ×1.36 > 领券未用 ×1.21（未见挤出，自选样本，未验证）⇒ 逐 SKU 不再扣',
 'cost': '送出的游戏币/道具不计成本；只有折扣券真金让利（原价 − 实付）算成本，单列',
 'dbl_base': '双倍券基线 = 原包在 C1（11-17 08:00~11-21 08:00，4 天）/ C2（11-08 08:00~11-13 08:00，5 天）的日均；抬升系数 C1 0.8948 / C2 1.0517（同 82 服「其他」付费）；窗 11-21 08:00~11-30 00:00 = 8.667 天',
 'dis_base': '折扣券基线 = 同 SKU 开场前 3 天（11-23~26）× 付费人数比 1559/1573 × 万圣同周期走势（主 ×0.7517 / 相位对齐 ×0.8515 / 不掉 ×1.00）；保守法 = 开场前 3 天 × 1.2525（挖孔 5 包万圣同期没开，只有这一种）；窗 3 天',
 'judge': '留 = 净增两端都为正；n<15 标「波动大」，只留不扩；撤 = 净增 ≈0 或一端为负；加档候选 = 买家 ≥100 且 ≥5% 买家窗内同时买了原价原包（限购 1 有溢出，先后顺序未核，未验证）',
 'denominator': '付费玩家购买率分母：双倍券 = 窗内 82 服付费玩家 2,377；折扣券 = 窗内 82 服付费玩家 1,559；候选 = 14 天 82 服付费玩家（cand.payers_14d）',
}

dsum = {k: round(sum(r[k] for r in D['rows']), 2) for k in ('win_pair_usd', 'net_c1', 'net_c2', 'win_cpn_usd', 'win_orig_usd')}
dsum['net_per_day_c1'] = round(dsum['net_c1'] / D['days'], 2); dsum['net_per_day_c2'] = round(dsum['net_c2'] / D['days'], 2)
def grp(ids):
    g = {k: round(sum(r[k] for r in D['rows'] if r['coupon_pack'] in ids), 2) for k in ('net_c1', 'net_c2', 'win_pair_usd', 'win_cpn_n')}
    g['net_per_day_c1'] = round(g['net_c1'] / D['days'], 2); g['net_per_day_c2'] = round(g['net_c2'] / D['days'], 2); return g
dsum['dungeon3'] = grp({'3740017', '3740018', '3740019'})
dsum['speed3'] = grp({'3740003', '3740004', '3740005'})
dsum['wine_hi2'] = grp({'3740015', '3740016'})
dsum['siren2'] = grp({'3740012', '3740013'})
dsum['heal2'] = grp({'3740001', '3740002'})
dsum['s1_per_day'] = round(sum(r['s1_per_day'] for r in D['rows']), 2); dsum['s2_per_day'] = round(sum(r['s2_per_day'] for r in D['rows']), 2)

ssum = dict(S['total'])
for k in ('net_main', 'net_flat', 'net_cons', 'give', 'win_usd'): ssum[k + '_per_day'] = round(ssum[k] / 3, 2)
def fam(pre):
    v = {k: round(sum(r.get(k, 0) or 0 for r in S['rows'] if r['pack'].startswith(pre)), 2) for k in ('win_usd', 'pre_usd', 'give', 'net_main', 'net_flat', 'net_cons')}
    v['raw_x'] = round(v['win_usd'] / v['pre_usd'], 2); v['net_main_per_day'] = round(v['net_main'] / 3, 2); return v
ssum['fam'] = {'罗盘2071': fam('2071'), '挖孔2085': fam('2085'), '珍宝罐2800': fam('2800')}
ssum['like8_net_main'] = round(ssum['fam']['罗盘2071']['net_main'] + ssum['fam']['珍宝罐2800']['net_main'], 2)

GT = {
 'meta': {'made': '2026-11-30', 'scope': '双倍券 103740/103741 阶段版（截至 11-29）+ 折扣券一期 103745 逐 SKU；二期 103746 候选新挂 SKU',
  'sources': {
   'dbl': 'X3_黑五_双倍券回归_20261130（ground_truth_stage.json net_inc / cost.rows；config_snapshot.json）+ 券SKU调整_sql/raw/dbl_sku_win.json、dbl_pair_user.json（fetch.py，11-30 跑）',
   'dis': 'X3_黑五_折扣券一期回归_20261130（gt.json halloween/roi；sql/raw/cov_orders.json）',
   'cand': '券SKU调整_sql/raw/cand_14d.json（fetch.py，11-30 跑）+ Pack@origin/dev_festival a0cc91d5515、TimeCycle@origin/master 746b187dd7c'},
  'recon': {'dbl_win_family': '19 对窗内合计 14,057.11 = 双倍券 gt net_inc.family.c1.fam_win',
            'dbl_c1_c2': 'C1 2,068.76 / C2 2,654.99 = 双倍券 gt fam_ctl',
            'dbl_net_sum': '逐对净增加总 = dbl.sum.net_c1 / net_c2，与 gt family.c1.adj 10,046.41 / c2.adj 9,217.09 只差分位舍入',
            'dis_total': '13 包 win 5,521.84 / pre 3,047.67 / 让利 1,483 / 主口径净增 ≈ gt halloween.lift_total_new 2,972.45 / 保守 ≈ gt roi.adj_lift 1,704.76'}},
 'rules': RULES,
 'dbl': {'lift_c1': D['lift_c1'], 'lift_c2': D['lift_c2'], 'payers': D['payers'], 'days': D['days'], 'rows': D['rows'], 'sum': dsum},
 'dis': {'trend': S['trend'], 'uplift_cons': S['uplift_cons'], 'payers_win': S['payers_win'], 'payers_pre': S['payers_pre'], 'days': 3, 'rows': S['rows'], 'sum': ssum},
 'phase2': {
  'hung_sku': 'Pack.Allowance@origin/dev_festival a0cc91d5515：207104~112、280002/4/5、3791101~105（初/高级券）；208503~507 仍挂但挖孔 W2 已收；130196~199 挂的是省省卡 Item_1277，不属两券',
  'dig_108502_last': [x for x in span if x['cfg'] == '108502'][0]['mx'],
  'voyage_p3_102817_last': [x for x in span if x['cfg'] == '102817'][0]['mx'],
  'voyage_p4': '102818 ChainPackID=463（与 207104~112 同链），11-30 08:00 后 207104/280002 已有成交；P4 结束时刻未核（12-04 当天是否在售未核）',
  'slot_1130': slot,
  'slot_note': '老虎机币连锁 3791101~105 11-30 08:00 才开卖，只有半天数据、没有基线 ⇒ 逐 SKU 判定未核'},
 'cand': C,
}
json.dump(GT, open('../券SKU调整_gt.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(dsum, ensure_ascii=False)); print(json.dumps(ssum, ensure_ascii=False))
for r in D['rows']: print(r['coupon_pack'], r['judge'], r['why'])
for r in S['rows']: print(r['pack'], r['judge'], r['why'])
