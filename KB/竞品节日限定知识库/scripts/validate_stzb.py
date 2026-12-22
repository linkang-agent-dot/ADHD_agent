"""Check themed march-appearance card and distinguish virtual currencies."""
import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/stzb/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'ShuaiTuZhiBin'


def table(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return {r['_key']: r for r in csv.DictReader(h)}


meta = json.loads((ROOT / 'tables/meta.json').read_text(encoding='utf-8'))
assert '9.3.4' in meta['version'] and '3968367' in meta['version']
shop, heroes, res, lottery, task = (table(n) for n in ['tb_cfg_army_facade_shop', 'tb_cfg_hero', 'tb_cfg_res', 'tb_cfg_anniversary_lottery', 'tb_cfg_spring_bp_task'])
assert shop['101138']['tag_name'] == '壬寅新春' and shop['101138']['cost'] == '99,680;'
assert res['99']['name'] == '玉符' and res['96']['name'] == '四通玉符' and res['98']['name'] == '虎符'
assert heroes['101138']['name'] == '玄赤' and '一个5星武将' in heroes['101138']['description']
assert '兵种行军外观' in heroes['101138']['description']
assert [int(lottery[str(i)]['tiger_talisman']) for i in range(1, 5)] == [188, 888, 2888, 8888]
assert '10月22日-10月26日' in lottery['1']['mail_content'] and '10月21日-10月25日' in lottery['1']['mail_content_ahead']
assert task['1']['activity_id'] == '863' and task['1']['score'] == '25' and task['1']['piggy_bank_hufu'] == '40'
lang = json.loads((ROOT / 'lang/client_language.json').read_text(encoding='utf-8'))
assert isinstance(lang['strings'], dict) and lang['count'] == len(lang['strings'])
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': meta['version'], 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'spring_shop': shop['101138'], 'appearance_identity': {k: heroes['101138'][k] for k in ['heroid', 'name', 'description']}, 'currency_names': {k: res[k]['name'] for k in ['96', '98', '99']}, 'lottery': list(lottery.values()), 'spring_task_example': task['1']}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'themed_appearance': '101138 / 玄赤', 'cost': '玉符680', 'use_scope': 'one 5-star hero per card', 'anniversary_tiers': 4, 'limitations': ['appearance lifetime unresolved', 'live event schedule unverified', 'lottery counts not single-player odds', 'piggy-bank redemption conditions unresolved']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
