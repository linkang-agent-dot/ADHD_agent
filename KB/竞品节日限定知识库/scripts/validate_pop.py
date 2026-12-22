"""Verify Christmas layer rewards, keeping APK/table version binding unresolved."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from pop_probe import BASE,rows,table,language
OUT=Path(__file__).resolve().parent.parent/'PopEpoch'
lang=language(); activities=table('ActivitySpec'); items=table('ItemSpec')
assert lang[activities['101101']['name']]=='丢失的圣诞树'
assert activities['101101']['sub_activity']==[101102,101103,101104]
layers=[r for r in rows('ExcavateRelicSpec') if r['activity_id']==101101]
assert len(layers)==51 and [r['numberlayers'] for r in layers]==list(range(1,52))
at={r['numberlayers']:r for r in layers}
assert {'id':11152,'count':1,'__type__':'Item'} in at[20]['rewards']
assert {'id':11153,'count':1,'__type__':'Item'} in at[15]['rewards']
assert all(r['consume']=={'id':11095,'count':1 if r['numberlayers']<=20 else 2 if r['numberlayers']<=40 else 3} and r['bomb']=={'id':11099,'count':1} for r in layers)
assert lang[items['11152']['name']]=='甜蜜雪橇'
vehicle=table('VehicleSpec')['102']
assert vehicle['cost_item']=={'id':11152,'count':1} and lang[vehicle['name']]=='甜蜜雪橇'
assert sum(bool(r['select']) for r in layers)==10
assert len(at[20]['select'])==3 and all(r['count']==50 for r in at[20]['select'])
inspection=json.loads((BASE/'apk_inspection.json').read_text(encoding='utf-8'))
assert inspection['manifest']['versionName']=='1.0.66' and inspection['manifest']['versionCode']==515
assert inspection['bytes']==117063552 and (BASE/'base.apk').stat().st_size==117063552
sources=[]
for f in sorted(BASE.rglob('*.receipt.json')):
    r=json.loads(f.read_text(encoding='utf-8')); p=Path(r['output'])
    assert r['http']==200 and r['exit']==0
    if r['head']:
        continue
    assert p.stat().st_size==r['bytes_downloaded']
    sources.append({'file':str(p),'gamelab_url':'https://gamelab.tap4fun.com'+r['project_or_file'],'bytes':p.stat().st_size,'downloaded_at':r['at_end']})
(OUT/'source_manifest.json').write_text(json.dumps({'apk_version':'1.0.66 / 515','tables_version':'unbound static snapshot; tables_hot not merged','sources':sources},ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'probe_evidence.json').write_text(json.dumps({'apk':inspection,'activity':activities['101101'],'layer15':at[15],'layer20':at[20],'items':{k:items[k] for k in ['11095','11099','11152','11153']},'vehicle':vehicle},ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('pop_christmas_extras.py'))],check=True)
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS','source_files':len(sources),'source_bytes':sum(s['bytes'] for s in sources),'apk_download_seconds':12.04554,'layers':51,'sleigh_layer':20,'emoji_content_items':3,'limitations':['raw tables not independently bound to APK version','no live schedule/prices/grants','no expected clearing cost','no verified permanence or exclusivity','linked gift branch contains stone hammer11201 rather than Christmas clearing tools']}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
