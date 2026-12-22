"""11-30 续：新增双倍券 SKU（add_sku）+ 限购放开（limit）→ 合进 ../券SKU调整_gt.json。必须在 build_gt.py、fetch3.py 之后跑。"""
import json
P = '../券SKU调整_gt.json'
G = json.load(open(P, encoding='utf-8'))
L = json.load(open('raw/limit_calc.json', encoding='utf-8'))
cand = {b['pack']: b for b in G['cand']['pass']}
dbl = {r['coupon_pack']: r for r in G['dbl']['rows']}
raw14 = json.load(open('raw/cand_14d.json', encoding='utf-8'))['rows']
MKT = round(sum(x['usd_l7'] for x in raw14) / sum(x['usd_f7'] for x in raw14), 4)

def xr(ids):
    v = [x for i in ids for x in (dbl[i]['lift_x_c1'], dbl[i]['lift_x_c2']) if x]
    return [min(v), max(v)]
AN = {
 'A_hi': {'desc': '道具获取型（PackType15、不限购、TimeCycle6001 永久）、原包基线 ≥$100/天：治疗药水 3740001/3740002（原包 19220/19221，同类型，基线 $116~142/天）',
          'ids': ['3740001', '3740002']},
 'A_mid': {'desc': '道具获取型、原包基线 $60~100/天：下沿取治疗（高基线），上沿取异国美酒 $19.99 3740014（原包 11600，同类型，基线 $64~75/天）',
           'ids': ['3740001', '3740002', '3740014']},
 'B_daily': {'desc': '每日限购型：现有每日包（酒馆特供每日 2810042/2810016/2810077/2810025）基线都 <$32/天，倍数 ×3.38~14.37；候选基线高 4 倍以上 ⇒ 下沿取高基线组（治疗），上沿取每日组最低',
             'ids': ['3740001', '3740002', '3740003', '3740008', '3740009', '3740010']},
}
for k, a in AN.items():
    a['x_range'] = xr(a['ids'])
AN['B_daily']['x_range'] = [AN['A_hi']['x_range'][0], 3.38]
AN['A_mid']['x_range'] = [AN['A_hi']['x_range'][0], max(dbl['3740014']['lift_x_c1'], dbl['3740014']['lift_x_c2'])]

PICK = [
 ('19026', '格蕾丝专属技能书 ×10', '格蕾丝专属技能书 ×20', '技能升级材料，有满级上限；不限购常驻，复购 76%', 'A_hi',
  '基线 $371/天是治疗的 2.7 倍、买家只有 71 人：每人每期只能买 1 个双倍包，实际倍数可能低于下沿（未验证）'),
 ('12907', '技能冷却药剂 ×168', '技能冷却药剂 ×336', '战斗消耗品，高频', 'A_hi', ''),
 ('2014008', '股权币 ×100,000', '股权币 ×200,000', '联盟 IPO 交易货币，高频', 'A_mid', ''),
 ('2014007', '股权币 ×25,000', '股权币 ×50,000', '同上', 'A_mid', '与 2014008 同族，可放同一张卡左右切档'),
 ('2014006', '股权币 ×1,000 + 认购凭证 ×200 + 冒险阅历 ×2,000', '三样各 ×2', '每日礼包（TimeCycle6005 每天 1 次）', 'B_daily', ''),
 ('2006010', '争霸奖券 ×10 + 传奇技能书 ×10 + 钻石 5,000 + VIP 点 50', '争霸奖券 ×20 + 传奇技能书 ×20（钻石/VIP 不翻）', '争霸转盘抽奖券 + 技能书，消耗型', None,
  '活动窗内档、每 14 天周期限购 3，无同形式双倍包可类比 ⇒ 倍数未核；12-02~04 落在争霸周期第 10~12 天（周期 11-23 起，按 TimeCycle5301 推算）'),
]
NOPICK = {
 '60001': '每日特惠一键购买：Pack.Content 为空，内容由每日特惠按天生成，不是固定 Reward，没法按「原包×2」做（生成规则未核）',
 '60002': '同上，且 $14.99',
 '30006': '材料周卡（PackType4）是按天领取的卡，不是一次性发货；双倍包只能发道具（服务端 CouponPack 只支持活动窗口型、奖励只能是道具）',
 '500031': '储蓄罐（PackType21）先存后取，不是一次性发货，形式不适配',
 '19085': '阿迪娜技能书：形式同 19026，但 14 天买家只有 22 人',
 '2081003': '节日限定（集卡册）且后 7 天 ×0.24，用户已排除',
}
add = {'market_trend_l7_vs_f7': MKT,
       'trend_rule': f'趋势 = 后 7 天 ÷ 前 7 天；同 82 服全部 SKU 合计为 ×{MKT}（黑五 W1 在前 7 天），相对趋势 = SKU 趋势 ÷ {MKT}，≥0.9 视为没在掉',
       'form': '照现有 3740001~019（config_snapshot.json 三个版本一致）：新 Pack PackType30（活动窗内档）、BuyCount1、TimeCycle6001、Price 与原包同一价位 ID、充值积分同原包；Content 新 Reward = 核心道具 ×2，钻石/VIP 点不翻；ActvGiftCouponPack 加一行（ID / OriginalPackID / ActivityID 103741 / CouponItemID 3740000 / Category / Family / RecommendedOrder / CoreItemIDs / Sort）；103741.ActivityBoundPacks 加 ID',
       'capacity': '服务端 GiftMeta.CouponPack.cs:17 IsGiftCouponPack 写死 3740001~3740019；客户端 UIActvGiftCouponShop 固定 10 个族行 Card1~Card10（地牢 = 族 10），卡名取原包 Pack.Name ⇒ 撤地牢后，把 3740017~019 三个 ID 改成新内容、仍用族 10 一行卡（左右切档），只改配置；超过 3 个、或要第 11 个族行，要改服务端 ID 范围（热更）+ 客户端 prefab 加 Card11（DLC），改动量未核',
       'analog': AN, 'picks': [], 'not_picked': NOPICK}
for pid, cont, dcont, freq, an, note in PICK:
    b = cand[pid]
    add['picks'].append(dict(pack=pid, name=b['name'], price=b['price'], per_day_14d=b['per_day_14d'], usd_14d=b['usd_14d'],
        repeat_pct=b['repeat_pct'], payrate_pct=b['payrate_pct'], buyers=b['buyers'], arpu_payer=b.get('arpu_payer'),
        trend=b['trend_l7_vs_f7'], trend_rel=round(b['trend_l7_vs_f7'] / MKT, 2), buy_count=b['buy_count'], timecycle=b['timecycle'],
        content=cont, double_content=dcont, high_freq=freq, analog=an, x_range=(AN[an]['x_range'] if an else None),
        x_note='类比估计，不是预测：倍数 = 窗内（原+新）日均 ÷（原包基线日均 × 抬升）' + (f'；{note}' if note else '')))
G['add_sku'] = add

lim = {'rule': '双倍券触顶 = 买了该双倍包（每期限购 1，买了就到顶）；放开依据看「到顶后又按原价买原包」和「到顶时手里还有券」。折扣券触顶 = 券期 3 天每天都买满当日限购；「又买原价」= 同一包既有折后单又有原价单。折扣券让利是真金，算敞口；双倍券多送道具不计成本',
       'dbl_coupon_binding': {'buyers': L['dbl_buyers_total'], 'with_left_coupon': L['dbl_buyers_with_left_coupon'],
                              'with_left_pct': round(L['dbl_buyers_with_left_coupon'] / L['dbl_buyers_total'] * 100, 1),
                              'used_all_6': L['dbl_buyers_used_all6'], 'note': '截至 11-29 完整日；97% 的买家手里还有券 ⇒ 卡住的是每包限购 1，不是券'},
       'dis_coupon_binding': {'users_used': L['dis_users_used'], 'with_left_at_recycle': L['dis_users_used_with_left'], 'rebate_cap_10': L['dis_users_rebate10'],
                              'note': '期末回收时 216 个用券人里 213 人还有券；返券到 10 次上限的 3 人 ⇒ 券不是约束'},
       'dbl': [], 'dis': []}
DREC = {'3740001': ('2', '买家 650、6.6% 到顶后又买原价原包'), '3740003': ('2', '5.9% 到顶后又买原价原包'), '3740008': ('2', '7.1% 到顶后又买原价原包')}
for r in L['dbl']:
    rec = DREC.get(r['coupon_pack'])
    r['recommend'] = (f"放到 {rec[0]}（未验证）" if rec else '不放（维持 1）')
    r['reason'] = rec[1] if rec else ('到顶后又买原价原包 <5% 或买家 <100' if r['cpn_buyers'] else '无买家')
    r['how'] = '要改服务端：限购是 couponPackInstances.purchased 布尔，不读 Pack.BuyCount（热更）'
    lim['dbl'].append(r)
for r in L['dis']:
    r['recommend'] = '不放'
    r['reason'] = (f"3 天天天买满的只有 {r['touch_3of3']}/{r['buyers']}（{r['touch_3of3_pct']}%）" if r['buyers'] else '两窗 0 单，已是每天 5')
    lim['dis'].append(r)
tot_up = round(sum(r['exposure_if_n2_upper'] for r in L['dis']), 2)
tot_t3 = round(sum(r['exposure_if_n2_touch3'] for r in L['dis']), 2)
lim['dis_exposure'] = {'if_all_n2_upper_3d': tot_up, 'if_all_n2_upper_per_day': round(tot_up / 3, 2),
    'if_all_n2_touch3_3d': tot_t3, 'if_all_n2_touch3_per_day': round(tot_t3 / 3, 2),
    'per_user_cap': '每人每期最多用券 12 次（初始 2 + 返券 10），单人让利上限照折扣券一期 README「设计最坏 $277」；放开限购不抬这个上限，只让人更快用满',
    'reachable_uses_now': '二期挂券档每人 3 天可买次数：罗盘 4 档×1×3 + 207112 5×3 + 珍宝罐 3×1×3 + 老虎机 4 档×1×3 + 3791105 5×3 = 63 次 > 12 ⇒ 现在卡人的已经是 12 次券，不是限购',
    'formula': '上限法 = 一期每个「有购买的人·天」都再用一张券多买一单 × 单次让利；触顶法 = 只算 3 天天天买满的人 × 3 天 × 单次让利；一期实际让利 $1,483/3 天'}
G['limit'] = lim
json.dump(G, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(MKT, AN['A_hi']['x_range'], AN['A_mid']['x_range'], AN['B_daily']['x_range'], tot_up, tot_t3)
for p in add['picks']: print(p['pack'], p['per_day_14d'], p['repeat_pct'], p['payrate_pct'], p['trend'], p['trend_rel'], p['x_range'])
