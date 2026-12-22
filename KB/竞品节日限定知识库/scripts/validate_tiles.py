"""Check gift-sharing variants and a separately paid custom title chain."""
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/tiles_survive/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'TilesSurvive'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['InternalId']: r for r in rows(name)}


share, find, group, pack, platform, items = (table(n) for n in ['activity_festival_gift_share_group', 'activity_festival_gift_find', 'iap_package_group', 'iap_package', 'iap_platform', 'itemlist'])
lang = json.loads((ROOT / 'lang/zh-CN.json').read_text(encoding='utf-8'))
assert find['84300002']['GroupId'] == '84500002' and find['84300002']['FindNum'] == '5'
assert share['84500002']['DailyLimitNum'] == '10' and share['84500002']['GiftDeleteTime'] == '172800'
assert '每日有5次' in lang['activity_festival_giftshare_valentine2026_help_des1']
assert '私聊' in lang['activity_festival_giftshare_valentine2026_help_des2'] and '10个' in lang['activity_festival_giftshare_valentine2026_help_des2']
assert share['84500001']['CollectionCount'] == '15' and share['84500001']['ShareGiftLimit'] == '300'
assert '15次' in lang['activity_festival_giftshare_xmas2025_help_des2']
assert json.loads(group['10601662']['PackageId']) == [10507179]
assert {'i_id': 209426, 'num': 1} in json.loads(pack['10507179']['RewardItem'])
assert pack['10507179']['PayId'] == '10400224' and platform['10400224']['DefaultPrice'] == '99.99'
assert items['209426']['Type'] == 'title_outlook' and items['209426']['Value'] == '-1'
assert lang[items['209426']['Name']] == '天选爱神' and '为他人定制' in lang[items['209426']['Description']]
free_drops = [r for r in rows('drop_main') if r['DropGroup'] == share['84500002']['DropGroup']]
assert len(free_drops) == 8 and all(r['ItemId'] != '209426' for r in free_drops)
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['exit'] == 0 and r['http'] == 200 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '2.6.400 / 1546 / config1793617318', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'valentine_share': share['84500002'], 'valentine_find': find['84300002'], 'christmas_share': share['84500001'], 'paid_group': group['10601662'], 'paid_package': pack['10507179'], 'title': {k: items['209426'][k] for k in ['InternalId', 'Id', 'Type', 'Name', 'Description', 'Value', 'GetMore']}, 'title_description_zh': lang[items['209426']['Description']], 'free_drop_item_ids': [r['ItemId'] for r in free_drops]}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('tiles_spring_pass.py'))],check=True)
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('tiles_valentine_custom.py'))],check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'find_daily': 5, 'valentine_receive_daily': 10, 'christmas_claim_daily': 15, 'title_item': '209426', 'paid_package': '10507179', 'default_price_field': 99.99, 'additional_cases':['春节三类外显与战令首级称号.md / spring_pass_evidence.json'], 'limitations': ['currency/SDK price not verified', 'GuaranteeNum algorithm unresolved', 'title not in inspected free share drop group', 'no live schedule proof']}
result['valentine_custom_static'] = json.loads((OUT / 'valentine_custom_evidence.json').read_text(encoding='utf-8'))['result']
result['limitations'].extend(['title native input/bridge and server gift capacity unverified', 'gift deduction and reset quota unverified'])
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
