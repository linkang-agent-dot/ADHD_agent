"""只读核验指定提交的钥匙消耗链和候选换算；不连接运行环境。"""
import csv, datetime, hashlib, io, json, subprocess
from pathlib import Path

ROOT = Path(__file__).parent
WT = Path(r'D:/X3Worktrees/bf-wave2-audit-20261103')
SHA = '8914a697cac980b4e65ebb2b104e90cf43f6e044'
sources = {}
def table(name):
    blob = subprocess.check_output(['git', '-C', str(WT), 'show', SHA + ':gdconfig/tsv/' + name])
    sources[name] = hashlib.sha256(blob).hexdigest()
    rows = list(csv.reader(io.StringIO(blob.decode('utf-8-sig')), delimiter='\t'))
    return [dict(zip(rows[5], row)) for row in rows[6:] if row]

ao = {r['ID']: r for r in table('ActvOnline__ActvOnline.tsv')}
craft = [r for r in table('ActvCrafting__ActvCrafting.tsv') if r.get('Consume') == '1242']
assert len(craft) == 1 and craft[0]['ID'] == '1521' and craft[0]['ItemNum'] == '1'
assert ao['101047']['ContentID'] == '1521' and ao['101047']['ActvType'] == '15'
exchange = [r for r in table('ActvExchange__ActvExchange.tsv') if r['ContentID'] == '1357']
assert exchange and {r['NeedItem'] for r in exchange} == {'1243'}
dig = {r['ID']: r for r in table('ActvDigKeys__ActvDigKeys.tsv')}
assert ao['108502']['ContentID'] == '8501' and dig['8501']['CostItem'] == '8501001'
voyage = {r['ID']: r for r in table('ActvVoyage__ActvVoyage.tsv')}
for aid, cid in [('102816', '2816'), ('102817', '2817'), ('102818', '2818')]:
    assert ao[aid]['ContentID'] == cid and voyage[cid]['LotteryItemID1'] == '1057'
rewards = table('Reward__Reward.tsv')
groups = {}
for row in rewards:
    groups.setdefault(row['RewardID'], []).append(row)
packs = {r['ID']: r for r in table('Pack__Pack.tsv')}
def reward(pid):
    rows = groups[packs[pid]['Content']]
    assert all(r['ItemType'] == '1' and r['DropType'] == '1' and r['DropPara'] == '10000' for r in rows)
    return {int(r['ItemID']): int(r['MinNum']) for r in rows}
anchors = {}
for key, shovel in [('130109', '13701'), ('130113', '13705')]:
    kr, sr = reward(key), reward(shovel)
    assert packs[key]['Price'] == packs[shovel]['Price']
    assert {i: n for i, n in kr.items() if i != 1242} == {i: n for i, n in sr.items() if i != 8501001}
    assert sr[8501001] / kr[1242] == 1.5
    anchors[key + ':' + shovel] = {'price_id': packs[key]['Price'], 'key_rewards': kr, 'shovel_rewards': sr}
kr, cr = reward('211204'), reward('211205')
assert packs['211204']['Price'] == packs['211205']['Price']
assert {i: n for i, n in kr.items() if i != 1242} == {i: n for i, n in cr.items() if i != 1057}
assert kr[1242] == 500 and cr[1057] == 250
anchors['211204:211205'] = {'price_id': '115', 'key_rewards': kr, 'compass_rewards': cr}
assert reward('211201') == {1242: 25, 1002: 2500, 2022: 25}
raw = json.loads((ROOT/'1242全表引用.json').read_text(encoding='utf-8-sig'))
assert raw['source'] == SHA and raw['scanned_tsv'] == 586
for ref in raw['references']:
    name, row = ref['file'], ref['row']
    if name.endswith('ActvCrafting__ActvCrafting.tsv') and row.get('Consume') == '1242':
        kind = '真实消耗'
    elif name.endswith('Reward__Reward.tsv') and row.get('ItemID') == '1242':
        kind = '奖励产出'
    elif 'ActvWishingPoolReward' in name and row.get('ItemID') == '1242':
        kind = '许愿池产出'
    elif name.endswith('ActvOnline__ActvOnline.tsv'):
        kind = 'AO显示或回收/过期奖励替换；不据TopResource认定消耗'
    elif name.endswith('Item__Item.tsv') and row.get('ID') == '1242':
        kind = '道具定义'
    elif '/i18n/' in name or 'Text__' in name or name.endswith('Pack__ChainPack.tsv'):
        kind = '文案或注释'
    else:
        kind = '非道具引用的数字碰撞；见原字段'
    ref['classification'] = kind
counts = {}
for r in raw['references']:
    counts[r['classification']] = counts.get(r['classification'], 0) + 1
assert not any(('Shop' in r['file'] or 'Exchange' in r['file']) for r in raw['references'])
out = {
    'at': datetime.datetime.now().astimezone().isoformat(), 'source': SHA,
    'read_only': True, 'unity_gm_live_writes': 0, 'source_sha256': sources,
    'all_reference_classification_counts': counts, 'classified_references': raw['references'],
    'true_consumer': {'AO': '101047', 'name': ao['101047']['ActvName'], 'craft': craft[0], 'planned_dates': '11-13～11-19', 'actual_igame_dates': '未知'},
    'exchange_1357': exchange, 'anchors': anchors,
    'candidates': [
        {'item': '8501001', 'basis': '同档直售且其余赠品完全一致，20/400钥匙对应30/600铲', 'exact': [37.5, 750], 'low_round_options': [{'count': 37, 'deviation': '-1.3333%'}, {'count': 38, 'deviation': '+1.3333%'}]},
        {'item': '1057', 'basis': '本期同玩法99.99档500钥匙对应250罗盘；低档按本期25:500数量比例缩放', 'exact': [12.5, 250], 'low_round_options': [{'count': 12, 'deviation': '-4%'}, {'count': 13, 'deviation': '+4%'}]},
    ],
    'limits': ['这是礼包内容的相对守恒，不是已核官方绝对单价', '所有实际iGame开关日期未知', '福箱P2未确认，不能当后续可用出口', '未改任何配置或MR', '未实机']
}
(ROOT/'1242可用性与候选换算_核验.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'source': SHA, 'classified': counts, 'anchors': anchors, 'candidate_exact': [[37.5,750],[12.5,250]], 'passed': True}, ensure_ascii=False))
