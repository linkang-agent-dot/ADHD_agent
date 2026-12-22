"""Verify the old Thanksgiving chain and preserve missing activity registration."""
import csv
import json
from datetime import datetime
from pathlib import Path
BASE=Path('D:/gamelab_cache/warday/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'WarDay'
def rows(name):
    with (BASE/'tables'/f'{name}.csv').open(encoding='utf-8-sig',newline='') as h:
        return list(csv.DictReader(h))
def table(name):
    return {r['id']:r for r in rows(name)}
gift=table('activity_thanksgiving')['1']; lottery=table('activity_thanksgiving_lottery')['1']
assert gift['merge_cost_item']=='654102;20' and gift['merge_gain_item']=='654101;1'
assert gift['owner_give_item']=='654103;2' and gift['other_give_item']=='654103;1'
assert lottery['ticket']=='654103' and lottery['big_reward'].split(';')[0]=='279250005'
reward=table('reward')['279250005']; amounts=dict(zip(reward['item'].split('|'),reward['num'].split('|')))
assert amounts['610176']=='1'
item=table('goods')['610176']; lang=json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
assert '永久' in lang[item['name']] and '+50' in lang[item['description']]
activities=table('activity')
assert not any(str(i) in activities for i in range(99108,99113))
sources=[]
for f in sorted(BASE.rglob('*.receipt.json')):
    r=json.loads(f.read_text(encoding='utf-8')); p=Path(r['output'])
    assert r['http']==200 and r['exit']==0 and p.stat().st_size==r['bytes_downloaded']
    sources.append({'file':str(p),'gamelab_url':'https://gamelab.tap4fun.com'+r['project_or_file'],'bytes':p.stat().st_size,'downloaded_at':r['at_end']})
(OUT/'source_manifest.json').write_text(json.dumps({'version':'1.0.9 / 1898 / table40401','sources':sources},ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'probe_evidence.json').write_text(json.dumps({'gift':gift,'lottery':lottery,'reward':reward,'frame':item,'frame_name':lang[item['name']],'frame_desc':lang[item['description']],'activity99108_99112_present':False},ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS','source_files':len(sources),'source_bytes':sum(s['bytes'] for s in sources),'limitations':['activity99108-99112 absent in base table','frame entity20015 unresolved','no live schedule/odds/prices/grants','ordinary weights not jackpot probability']}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
