"""按命名字段读取指定提交，复算固定养成包及每日限购敞口；不修改配置。"""
import argparse
import collections
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import statistics
import subprocess

GPU = 500


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--ref', default='HEAD')
    ap.add_argument('--catalog-ref', default='origin/dev')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    repo = Path(args.repo)
    def git(*argv):
        return subprocess.check_output(['git', '-C', str(repo), *argv])
    hashes = {}
    def table(name, ref=None):
        ref = ref or args.ref
        raw = git('show', f'{ref}:gdconfig/tsv/{name}.tsv')
        hashes[f'{ref}:{name}'] = hashlib.sha256(raw).hexdigest()
        rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
        fields = rows[5]
        return [{k: r[i] if i < len(r) else '' for i, k in enumerate(fields) if k}
                for r in rows[6:] if r and r[0].isdigit()]
    tables = {n: table(n) for n in ['Pack__Pack', 'Pack__PackPrice', 'Reward__Reward',
               'Item__Item', 'UnionGift__UnionGiftCfg', 'ActvOnline__ActvOnline', 'Pack__ChainPack',
               'Shop__ShopItemCfg']}
    packs = {r['ID']: r for r in tables['Pack__Pack']}
    prices = {r['Id']: int(r['Dollar']) / 100 for r in tables['Pack__PackPrice']}
    rewards = collections.defaultdict(list)
    for row in tables['Reward__Reward']:
        rewards[row['RewardID']].append(row)
    items = {r['ID']: r for r in tables['Item__Item']}
    guilds = {r['ID']: r for r in tables['UnionGift__UnionGiftCfg']}
    source = Path(r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py')
    spec = importlib.util.spec_from_file_location('rates', source)
    rates = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rates)
    unit = dict(rates.UNIT)
    # 最新成交口径：硬木板纯现金直购10196/10198/10199主流50000点/$。
    unit['1015'] = .01
    unit['11002'] = 40  # 钻石商店五分钟通用加速；公会随机礼只作附加敏感性分析。
    assert unit['52003'] == 1000 and unit['1142'] == .03 and unit['55100'] == 50
    assert unit['1008'] == .01

    def expand(rid, stack=()):
        if rid in stack or rid not in rewards:
            raise ValueError(f'循环/缺Reward: {rid}')
        qty = collections.Counter()
        for r in rewards[rid]:
            # 这里计算固定礼包，不把概率掉落/选择箱当成固定奖。
            if r['MaxNum'] or r['DropType'] != '1' or r['DropPara'] not in ['', '10000']:
                raise ValueError(f'非固定奖励: {rid}/{r["ID"]}')
            q = int(r['MinNum'] or '0')
            if r['ItemType'] == '3':
                for iid, n in expand(r['ItemID'], stack + (rid,)).items():
                    qty[iid] += n * q
            elif r['ItemType'] == '1':
                qty[r['ItemID']] += q
            else:
                raise ValueError(f'非道具: {rid}/{r["ID"]}')
        return qty

    def evaluate(pid):
        p = packs[pid]
        usd = prices.get(p['Price'])
        qty = expand(p['Content'])
        unknown = {i: n for i, n in qty.items() if i not in unit or unit[i] == 0}
        value = sum(unit.get(i, 0) * n for i, n in qty.items())
        vip_value = qty.get('2022', 0) * unit['2022']
        gg = guilds.get(p['GuildGift'])
        gqty = collections.Counter()
        gmax = collections.Counter()
        if gg:
            members = rewards[gg['Reward']]
            total_weight = sum(float(r['DropPara']) for r in members if r['DropType'] == '2')
            for r in members:
                assert r['ItemType'] == '1'
                probability = (float(r['DropPara']) / total_weight if r['DropType'] == '2'
                               else float(r['DropPara'] or '10000') / 10000)
                low = int(r['MinNum'])
                high = int(r['MaxNum'] or r['MinNum'])
                gqty[r['ItemID']] += probability * (low + high) / 2
                gmax[r['ItemID']] += high
        gunknown = {i: n for i, n in gqty.items() if i not in unit or not unit[i]}
        return {'id': pid, 'note': p['列1'], 'name': p['Name'], 'usd': usd,
                'pack_type': p['PackType'], 'ison': p['IsOn'], 'quantity': dict(qty),
                'value_gem': value, 'roi': value / (usd * GPU) if usd else None,
                'roi_without_vip': (value - vip_value) / (usd * GPU) if usd else None,
                'unknown': unknown, 'guild': dict(gqty), 'guild_itemwise_upper': dict(gmax), 'guild_unknown': gunknown,
                'guild_value_gem': sum(unit.get(i, 0) * n for i, n in gqty.items()),
                'buy_count': p['BuyCount'], 'timecycle': p['TimeCycleID'], 'tag': p['Tag']}

    target_ids = [str(i) for i in range(3735001, 3735010)]
    targets = [evaluate(pid) for pid in target_ids]
    saved_views = packs, prices, rewards, guilds
    live_tables = {n: table(n, args.catalog_ref) for n in
                   ['Pack__Pack', 'Pack__PackPrice', 'Reward__Reward', 'UnionGift__UnionGiftCfg']}
    packs = {r['ID']: r for r in live_tables['Pack__Pack']}
    prices = {r['Id']: int(r['Dollar']) / 100 for r in live_tables['Pack__PackPrice']}
    rewards = collections.defaultdict(list)
    for row in live_tables['Reward__Reward']:
        rewards[row['RewardID']].append(row)
    guilds = {r['ID']: r for r in live_tables['UnionGift__UnionGiftCfg']}
    themes = {'海妖': {'1142'}, '英雄': {'52003'}, '船只': {'1015', '55100'}}
    catalog = []
    excluded = []
    for pid, p in packs.items():
        if pid in target_ids or p['IsOn'] != '1' or prices.get(p['Price']) not in [19.99, 49.99, 99.99]:
            continue
        try:
            row = evaluate(pid)
        except (ValueError, KeyError) as e:
            excluded.append({'id': pid, 'reason': str(e)})
            continue
        for theme, core in themes.items():
            if not core.intersection(row['quantity']):
                continue
            # 同主题现金固定养成包：仅这些养成物+钻/VIP，排活动入场券、外显和未知价值。
            if set(row['quantity']) - (core | {'1002', '2022', '1008'}):
                continue
            if row['unknown']:
                continue
            catalog.append(dict(row, theme=theme))
    medians = []
    for theme in themes:
        for usd in [19.99, 49.99, 99.99]:
            sample = [r for r in catalog if r['theme'] == theme and r['usd'] == usd]
            medians.append({'theme': theme, 'usd': usd, 'n': len(sample),
                            'median_roi': statistics.median(r['roi'] for r in sample) if sample else None,
                            'median_roi_without_vip': statistics.median(r['roi_without_vip'] for r in sample) if sample else None,
                            'pack_ids': [r['id'] for r in sample]})
    past_specials = [evaluate(pid) for pid, p in packs.items()
                    if p['IsOn'] == '1' and prices.get(p['Price']) == 99.99
                    and any(w in p['列1'] + p['Name'] for w in ['黑五', '特惠'])
                    and p['Content'] and pid not in target_ids
                    and all(r['ItemType'] == '1' and not r['MaxNum'] and r['DropType'] == '1'
                            and r['DropPara'] in ['', '10000'] for r in rewards[p['Content']])]
    packs, prices, rewards, guilds = saved_views
    exposure = []
    for days in [2, 3, 5]:
        all_qty = collections.Counter()
        all_guild = collections.Counter()
        total_usd = total_gem = 0
        for index, theme in enumerate(themes):
            group = targets[index * 3:index * 3 + 3]
            q = collections.Counter()
            g = collections.Counter()
            for row in group:
                q.update({i: n * days for i, n in row['quantity'].items()})
                g.update({i: n * days for i, n in row['guild'].items()})
            usd = sum(r['usd'] for r in group) * days
            gem = sum(r['value_gem'] for r in group) * days
            exposure.append({'theme': theme, 'days': days, 'purchases': 3 * days, 'usd': round(usd, 2),
                             'value_gem': gem, 'quantity': dict(q), 'guild_quantity': dict(g)})
            all_qty.update(q)
            all_guild.update(g)
            total_usd += usd
            total_gem += gem
        exposure.append({'theme': '三期合计', 'days_per_period': days, 'total_days': 3 * days,
                         'purchases': 9 * days, 'usd': round(total_usd, 2), 'value_gem': total_gem,
                         'quantity': dict(all_qty), 'guild_quantity': dict(all_guild)})
    white = []
    for r in tables['ActvOnline__ActvOnline']:
        if r['ID'] in [str(i) for i in range(100652, 100657)]:
            values = r['RechargePointPackWhitelist'].split('|')
            white.append({'ao': r['ID'], 'missing_3735': sorted(set(target_ids) - set(values)),
                          'missing_800055_59': sorted({str(i) for i in range(800055, 800060)} - set(values))})
    result = {'ref': args.ref, 'commit': git('rev-parse', args.ref).decode().strip(),
              'catalog_ref': args.catalog_ref, 'catalog_commit': git('rev-parse', args.catalog_ref).decode().strip(),
              'gpu': GPU, 'units': unit, 'unit_source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'table_sha256': hashes, 'targets': targets, 'medians': medians, 'catalog': catalog,
              'excluded': excluded, 'exposure': exposure, 'whitelists': white,
              'source_packages': [evaluate(p) for p in ['2810063','2810039','2810064','2810003',
                                   '2810004','2810005','2810027','2810059','2810060']],
              'past_named_specials': past_specials,
              'item_names': {i: items[i]['Name'] for i in {k for r in targets for k in r['quantity']}},
              'anchor_1015': [evaluate(str(i)) for i in [10196,10198,10199]],
              'activity_settings': [{k: r[k] for k in ['ID','TimeController','DailyPopup','PackDailyRefresh',
                                                        'ContentID','ChainPackID','UIOverride']}
                                    for r in tables['ActvOnline__ActvOnline'] if r['ID'] in ['106150','106151','106152']]}
    (out / 'audit.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'targets': [{k: r[k] for k in ['id','usd','value_gem','roi','roi_without_vip','unknown','guild']} for r in targets],
                      'medians': medians, 'whitelists': white,
                      'past_named_special_count': len(result['past_named_specials'])}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
