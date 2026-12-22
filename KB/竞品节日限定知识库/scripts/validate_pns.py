"""Cross-check calendar product -> purchase tier -> fixed permanent march reward."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from pns_probe import ROOT, OUT, rows


def table(name):
    return {r['id']: r for r in rows(name)}


boxes, acts, items, gifts, grades = (table(n) for n in ['christmasbox', 'christmasboxact', 'item', 'giftnormalbase', 'platformgrade'])
assert boxes['3']['actId'] == acts['1']['id']
assert boxes['3']['giftId'] == '701304' and boxes['3']['name'] == '雪夜奇遇日历礼盒'
rewards = [r for r in rows('christmasboxreward') if r['boxId'] == '3']
assert len(rewards) == 24 and {int(r['day']) for r in rewards} == set(range(1, 25))
last = next(r for r in rewards if r['day'] == '24')
assert {'count': 1, 'id': 31105138, 'type': 9} in json.loads(last['rewardStr'])
assert items['31105138']['name'] == '推雪球（永久）' and '【行军】' in items['31105138']['description']
assert items['31105138']['value'] == '-1'
assert gifts['701304']['gradeId'] == '12' and grades['12']['money'] == '9999' and grades['12']['currency'] == 'USD'
price_code = (ROOT / 'code/buygiftdata.lua').read_text(encoding='utf-8')
assert 'getGiftPrice(data, otherParam)' in price_code and '(kfd.money or 0)/100' in price_code
assert 'PlatFormUtil.curUtil.itemPrice[sku]' in price_code
rule = acts['1']['activityDesTip']
assert '11.30-12.23' in rule and '补领' in rule and '停止' in rule
tree = table('festivaldecoratebase')['1']
assert tree['receiveItemCount'] == '15' and all(t in tree['text'] for t in ['红色、绿色、蓝色', '每天最多可获得15个', '每天可累满一次'])
sources = []
for receipt in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(receipt.read_text(encoding='utf-8'))
    assert r['exit'] == 0 and r['http'] == 200
    p = Path(r['output'])
    assert p.is_relative_to(ROOT) and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '7.0.299 / 369 / VersionTime 7.2.654', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('pns_calendar_compare.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('pns_banquet.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('pns_spring_pass.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('pns_christmas_present.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('pns_union_anniversary.py'))], check=True)
banquet = json.loads((OUT/'banquet_evidence.json').read_text(encoding='utf-8'))
assert banquet['result'] == 'PASS'
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'calendar_box': '3', 'days': 24, 'last_day_item': '31105138 / permanent march', 'gift': '701304', 'static_usd_baseline': 99.99, 'tree_help_daily_limit': 15, 'additional_cases': ['日历跨节日限定对照.md / calendar_compare_validation.json','感恩节宴会四级永久拖尾与领取窗口.md / banquet_evidence.json'], 'limitations': ['SDK region price may override baseline', 'no live schedule/year proof', 'calendar product unlocks separate', 'tree exchange contents unresolved']+banquet['limits']}
result['additional_cases'].append('春节免费轨二十九级永久城装与领奖期.md / spring_pass_evidence.json')
result['additional_cases'].append('圣诞第三轨永久鹿车与同进度盟友礼物.md / christmas_present_evidence.json')
result['additional_cases'].append('二周年共建纪念碑三重门槛与永久框.md / union_anniversary_evidence.json')
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
