# -*- coding: utf-8 -*-
"""
x3_currency_channel_map.py —— 某个道具/货币的「全渠道产出地图」，按 付费/免费 分类。

和 x3_item_drop_map.py 的分工：
  - x3_item_drop_map.py  = 出投放点清单，偏「有哪些地方发」；**不扫 Shop__ShopItemCfg**
  - 本工具               = 出渠道 × 性质（主链付费 / 累充 / 旁挂付费 / 白送需解锁 / 免费）× 量 × 门槛，
                           **补上 Shop 型兑换店和 ActvExchange 集市**，用来算「每 $ 到手多少」

用法：
  python x3_currency_channel_map.py --repo <gdconfig或其tsv树> 1226 1214 1057
  python x3_currency_channel_map.py --repo ... 1226 --json out.json

☠ 三个必须知道的口径（2026-09-01 周年庆实证，踩过才写的）：
 1. **累充门槛 `ActvTask.Count` 的单位是 Points = USD × 10**（`Pack__PackPrice.Points`），
    不是美元。按美元读会把门槛低估 10 倍，直接算出「$200 拿 5995 把钥匙」的假超发。
    （别跟数仓那条「TOKEN actual_charge = USD×100」混，那条只管 SQL。）
 2. **同一个 Reward 组被多处引用要按次数相乘**。BP 轨道尤其常见（一个组挂 4 个等级）。
 3. **ChainPack 的「免费档」不是白嫖量**：免费档与付费档交替排列，服务端只放 `PackList[0]`，
    买一档推进一档 ⇒ 纯白嫖每天只拿得到第 1 档。本工具把它单列成 `白送·需解锁`，别并进免费。

只读，不写任何配置。
"""
import os, csv, io, sys, re, json, argparse, collections


def _load(root, fn):
    p = os.path.join(root, fn)
    if not os.path.exists(p):
        return [], []
    rows = list(csv.reader(io.open(p, encoding='utf-8-sig', newline=''), delimiter='\t'))
    di = None
    for i, r in enumerate(rows):
        if r and r[0].strip().isdigit():
            di = i
            break
    if di is None:
        return [], []
    hdr = [h.strip() or f'c{j}' for j, h in enumerate(rows[di - 1])]
    out = [{hdr[j]: (r[j].strip() if j < len(r) else '') for j in range(len(hdr))}
           for r in rows[di:] if r and r[0].strip().isdigit()]
    return hdr, out


# 只在这些「确实会引用 Reward 组」的表/列里找，避免属性列(Attack/Exp/NextID…)误命中
GOOD = {
    ('Pack__Pack', 'Content'), ('Pack__AchievePack', 'Content'),
    ('ActvTask__ActvTask', 'Reward'), ('ActvLogin__ActvLogin', 'Reward'),
    ('ActvBattlePassScore__BattlePassScoreReward', 'FreeReward'),
    ('ActvBattlePassScore__BattlePassScoreReward', 'AdvanceReward'),
    ('ActvBattlePassScore__BattlePassScoreReward', 'SuperReward'),
    ('ActvBattlePass__BattlePassReward', 'FreeReward'),
    ('ActvBattlePass__BattlePassReward', 'AdvanceReward'),
    ('ActvBattlePass__BattlePassReward', 'SuperReward'),
    ('ActvBpFundReward__ActvBpFundReward', 'FreeReward'),
    ('ActvBpFundReward__ActvBpFundReward', 'Purchase1Reward'),
    ('ActvBpFundReward__ActvBpFundReward', 'Purchase2Reward'),
    ('ActvBpFundServerReward__ActvBpFundServerReward', 'Reward'),
    ('ActvBpFundServerReward__ActvBpFundServerReward', 'PremiumReward'),
    ('ActvWeeklyCard__ActvWeeklyCardTier', 'PoolRewards'),
    ('ActvScore__ActvScoreGroup', 'Reward'),
    ('ActvPack__ActvPack', 'FinalReward'),
    ('ActvVisitPack__ActvVisitPackReward', 'Reward'),
    ('ActvVisitPack__ActvVisitPack', 'InvationReward'),
    ('ActvPuzzle__ActvPuzzleReward', 'Reward'),
    ('ActvOnline__ActvOnline', 'DailyReward'),
    ('ActvVoyage__ActvVoyageOtherReward', 'RewardID'),
    ('ActvCrafting__ActvCraftingOtherReward', 'RewardID'),
    ('ActvIdle__ActvIdleLvReward', 'Reward'),
}
CH = {
    'ActvLogin__ActvLogin': ('签到', '免费'),
    'ActvScore__ActvScoreGroup': ('积分榜', '免费'),
    'ActvPuzzle__ActvPuzzleReward': ('拼图', '免费'),
    'ActvOnline__ActvOnline': ('活动每日免费', '免费'),
    'ActvVoyage__ActvVoyageOtherReward': ('大富翁累计返还', '免费'),
    'ActvCrafting__ActvCraftingOtherReward': ('开箱阶段奖', '免费'),
    'ActvIdle__ActvIdleLvReward': ('挂机', '免费'),
    'ActvWeeklyCard__ActvWeeklyCardTier': ('周卡', '旁挂付费'),
    'ActvPack__ActvPack': ('进度礼包', '旁挂付费'),
    'ActvVisitPack__ActvVisitPackReward': ('拜访礼包', '旁挂付费'),
    'ActvVisitPack__ActvVisitPack': ('拜访礼包', '旁挂付费'),
    'Pack__AchievePack': ('成就礼包', '主链付费'),
}
COLKIND = {'FreeReward': '免费', 'Reward': '免费',
           'AdvanceReward': '旁挂付费', 'SuperReward': '旁挂付费',
           'Purchase1Reward': '旁挂付费', 'Purchase2Reward': '旁挂付费',
           'PremiumReward': '旁挂付费'}


def run(root, items, as_json=None):
    _, it = _load(root, 'Item__Item.tsv')
    IT = {x['ID']: x['Name'] for x in it}
    _, pp = _load(root, 'Pack__PackPrice.tsv')
    USD = {x['Id']: int(x['Dollar']) / 100.0 for x in pp if x.get('Dollar')}
    _, pk = _load(root, 'Pack__Pack.tsv')
    PACK = {x['ID']: x for x in pk}
    _, at = _load(root, 'ActvTask__ActvTask.tsv')
    ATASK = {x['ID']: x for x in at}
    # ChainPack：判断某 Pack 是不是链内白送档
    _, cp = _load(root, 'Pack__ChainPack.tsv')
    INCHAIN = {}
    for c in cp:
        for pid in (c.get('PackList') or '').split('|'):
            if pid:
                INCHAIN[pid] = c['ID']

    _, rw = _load(root, 'Reward__Reward.tsv')
    grp = collections.defaultdict(lambda: collections.defaultdict(int))
    for x in rw:
        if x['ItemID'] in items:
            grp[x['RewardID']][x['ItemID']] += int(x['MinNum'] or 0)
    targets = set(grp)

    hits = collections.defaultdict(list)
    for fn in sorted(os.listdir(root)):
        if not fn.endswith('.tsv') or fn.startswith('Reward__'):
            continue
        base = fn[:-4]
        cols = {c for (t, c) in GOOD if t == base}
        if not cols:
            continue
        _, rows = _load(root, fn)
        for r in rows:
            for c in cols:
                v = r.get(c)
                if not v:
                    continue
                for tok in re.split(r'[|,;\s]+', v):
                    if tok in targets:
                        hits[tok].append((base, c, r.get('ID', '?')))

    agg = collections.defaultdict(lambda: collections.defaultdict(
        lambda: {'n': 0, 'usd': 0.0, 'rows': set()}))
    for g, its in grp.items():
        for (base, col, rid) in hits.get(g, []):
            if base == 'Pack__Pack':
                p = PACK.get(rid, {})
                usd = USD.get(p.get('Price', ''), 0.0)
                if usd:
                    ch, kind = ('礼包·真金 $%g' % usd), '主链付费'
                elif rid in INCHAIN:
                    ch, kind = f'链{INCHAIN[rid]} 白送档', '白送·需解锁'
                else:
                    ch, kind = '礼包·免费', '免费'
            elif base.startswith('ActvBattlePass'):
                ch, kind, usd = 'BP 通行证', COLKIND.get(col, '?'), 0.0
            elif base.startswith('ActvBpFund'):
                ch, kind, usd = 'BP集结基金', COLKIND.get(col, '?'), 0.0
            elif base == 'ActvTask__ActvTask':
                t = ATASK.get(rid, {})
                # ☠ Count 是 Points = USD×10
                usd = int(t.get('Count') or 0) / 10.0
                ch, kind = f"累充 {t.get('ContentID','?')}", '累充'
            else:
                ch, kind = CH.get(base, (base, '?'))
                usd = 0.0
            for iid, n in its.items():
                a = agg[iid][(ch, kind)]
                a['n'] += n
                a['usd'] = max(a['usd'], usd)
                a['rows'].add(rid)

    # ---- 商店 / 集市（Reward 表之外，x3_item_drop_map 的盲区）----
    _, si = _load(root, 'Shop__ShopItemCfg.tsv')
    _, sc = _load(root, 'Shop__ShopCfg.tsv')
    SN = {x['ID']: (x.get('ShopName') or '') + (('/' + x['备注']) if x.get('备注') else '')
          for x in sc}
    _, ex = _load(root, 'ActvExchange__ActvExchange.tsv')
    shops = collections.defaultdict(list)
    for x in si:
        if x.get('ItemID') in items and x.get('IsOn') == '1':
            shops[x['ItemID']].append(
                f"商店{x['ShopType']}({SN.get(x['ShopType'],'?')}) ×{x['BuyNum']} "
                f"{x['Price']} {IT.get(x['ConsumeItem'],'?')} 限{x['Limit'] or '∞'}")
    for x in ex:
        if x.get('ChangeItem') in items:
            shops[x['ChangeItem']].append(
                f"集市{x['ContentID']} ×{x['ChangeItemNum']} "
                f"{x['NeedItemNum']} {IT.get(x['NeedItem'],'?')} 限{x['Limit']}")

    out = {}
    for iid in items:
        print(f'\n=== {iid} {IT.get(iid,"?")}')
        d = agg.get(iid)
        rec = {'name': IT.get(iid, '?'), 'channels': [], 'shops': shops.get(iid, [])}
        if d:
            print(f'{"渠道":<22}{"性质":<14}{"量":>8}  {"门槛":<12} 样例行')
            tot = collections.Counter()
            for (ch, kind), a in sorted(d.items(), key=lambda t: -t[1]['n']):
                thr = f'${a["usd"]:,.0f}累充' if kind == '累充' else ''
                ex4 = ','.join(sorted(a['rows'])[:4])
                print(f'{ch:<22}{kind:<14}{a["n"]:>8}  {thr:<12} {ex4}')
                tot[kind] += a['n']
                rec['channels'].append({'channel': ch, 'kind': kind, 'num': a['n'],
                                        'usd_threshold': a['usd'], 'rows': sorted(a['rows'])})
            print('  —— 小计：' + ' / '.join(f'{k} {v:,}' for k, v in tot.most_common())
                  + f'  合计 {sum(tot.values()):,}')
            rec['subtotal'] = dict(tot)
        else:
            print('  （Reward 表里无产出渠道 —— 多半是玩法内直接产出，如机台/开箱/棋盘）')
        if rec['shops']:
            print('  在售（Shop / 集市，Reward 表查不到这一路）：')
            for s in rec['shops']:
                print('   ·', s)
        out[iid] = rec

    if as_json:
        json.dump(out, io.open(as_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'\n[json] {as_json}')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, help='gdconfig 根目录，或直接给 tsv 目录')
    ap.add_argument('--json', default=None)
    ap.add_argument('items', nargs='+', help='道具 ID')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    root = a.repo
    if os.path.isdir(os.path.join(root, 'tsv')):
        root = os.path.join(root, 'tsv')
    run(root, a.items, a.json)


if __name__ == '__main__':
    main()
