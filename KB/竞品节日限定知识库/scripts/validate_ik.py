"""Check skin duration variants and distinguish get-way hints from reward payloads."""
import json
from datetime import datetime
from pathlib import Path
from ik_probe import BASE, table, language

OUT = Path(__file__).resolve().parent.parent / 'InfinityKingdom'
lang, skins, items, ways = language(), table('skinconfig'), table('itemconfig'), table('getwayconfig')
for key, permanent, variants in [('110','37210',[[37225,7],[37237,3]]),('111','37211',[[37226,7],[37238,3]])]:
    row = skins[key]
    assert row['itemId'] == permanent and json.loads(row['timeLimitItemId']) == variants
    assert row['type'] == '1' and row['MapCitySkinID']
    assert '永久领地外观' in lang[items[permanent]['describe']]
assert json.loads(items['37225']['useResult']) == [['604800']]
assert json.loads(items['37237']['useResult']) == [['259200']]
assert json.loads(items['37210']['dropIds']) == [62,63]
assert lang[ways['62']['desc']] == '购买万圣节礼包获得'
assert lang[ways['63']['desc']] == '通过节日赠礼获得'
assert table('activityconfig')['27']['name'] == '节日礼包'
assert table('activityconfig')['39']['name'] == '节日赠礼'
assert skins['260']['itemId'] == '37380' and skins['260']['type'] == '2'
assert '专题页' in lang[skins['260']['info']]
assert '永久领地铭牌' in lang[items['37380']['describe']]
assert json.loads(items['37380']['dropIds']) == [314] and '官方社媒' in lang[ways['314']['desc']]
sources=[]
for f in sorted(BASE.rglob('*.receipt.json')):
    r=json.loads(f.read_text(encoding='utf-8')); p=Path(r['output'])
    assert r['http']==200 and r['exit']==0 and p.stat().st_size==r['bytes_downloaded']
    sources.append({'file':str(p),'gamelab_url':'https://gamelab.tap4fun.com'+r['project_or_file'],'bytes':p.stat().st_size,'downloaded_at':r['at_end']})
(OUT/'source_manifest.json').write_text(json.dumps({'version':'3.0.0 / 2558401','sources':sources},ensure_ascii=False,indent=2),encoding='utf-8')
evidence={'skins':{k:skins[k] for k in ['110','111','210','211','260']},'items':{k:items[k] for k in ['37210','37225','37237','37380']},'getways':{k:ways[k] for k in ['62','63','314']},'text':{k:lang[k] for k in ['@SkinDes_260','@GWDesc_62','@GWDesc_63','@GWDesc_314']}}
(OUT/'probe_evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS','source_files':len(sources),'source_bytes':sum(s['bytes'] for s in sources),'limitations':['getways are navigation hints, not actual reward payloads','temporary-item source unresolved','anniversary page vs social relationship unknown','no live prices or schedule']}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
