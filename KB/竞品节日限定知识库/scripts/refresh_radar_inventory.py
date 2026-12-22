"""Preserve prior derived priority state, save live radar in D cache, then refresh inventory."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
EV=ROOT/'evidence/20261116'
old=json.loads((EV/'inventory.json').read_text(encoding='utf-8'))
live=Path(old.get('radar_source_live',old['radar_source']))
assert live.is_file() and live.name=='latest.html'
radar_root=live.parent.parent
assert (radar_root/'data/previous.json').is_file()
raw=live.read_bytes(); sha=hashlib.sha256(raw).hexdigest()
at=datetime.now().astimezone().isoformat(timespec='seconds')
if sha==old['radar_sha256']:
    print(json.dumps({'status':'UNCHANGED','radar_header':old['radar_header'],'sha256':sha},ensure_ascii=False))
    raise SystemExit(0)
archive=EV/'priority_v0_20261114'; archive.mkdir(exist_ok=True)
saved=[]
for source,target in [(EV/'inventory.json','inventory.json'),(EV/'priority.json','priority.json'),
                      (EV/'validation.json','validation.json'),(ROOT/'README.md','README.snapshot.txt')]:
    dest=archive/target
    if not dest.exists():dest.write_bytes(source.read_bytes())
    saved.append({'source':str(source),'archive_file':target,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
archive_meta=archive/'archive.json'
if not archive_meta.exists():
    archive_meta.write_text(json.dumps({'at':at,'role':'prior working state using November14 radar; not the original night-start delivery',
        'old_radar_header':old['radar_header'],'files':saved,
        'readme_note':'README.snapshot.txt preserves exact former Markdown bytes; relative links were rooted at KB directory'},ensure_ascii=False,indent=2),encoding='utf-8')
cache=Path('D:/gamelab_cache/_radar'); cache.mkdir(parents=True,exist_ok=True)
snapshot=cache/('radar_'+datetime.now().strftime('%Y%m%d')+'_'+sha[:12]+'.html')
if snapshot.exists():assert snapshot.read_bytes()==raw
else:snapshot.write_bytes(raw)
assert hashlib.sha256(snapshot.read_bytes()).hexdigest()==sha
run=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('inventory.py')),
    '--evidence',str(EV),'--radar',str(radar_root),'--radar-file',str(snapshot)],
    capture_output=True,text=True,encoding='utf-8')
if run.returncode:raise RuntimeError('Inventory refresh failed: '+run.stderr[:600])
new=json.loads((EV/'inventory.json').read_text(encoding='utf-8'))
a={r['key']:r for r in old['games']}; b={r['key']:r for r in new['games']}
delta={'at':at,'old_header':old['radar_header'],'new_header':new['radar_header'],
       'old_sha256':old['radar_sha256'],'new_sha256':new['radar_sha256'],'snapshot':str(snapshot),
       'old_candidates':len(a),'new_candidates':len(b),
       'added':[{'key':k,'name':b[k]['name']} for k in sorted(b.keys()-a.keys())],
       'removed':[{'key':k,'name':a[k]['name']} for k in sorted(a.keys()-b.keys())],
       'old_chart_rows':old['chart_rows'],'new_chart_rows':new['chart_rows'],
       'invalid_heat_lists':new['invalid_heat_lists'],
       'scope':'fresh radar matching and heat signals; gamelab48 root snapshots reused, no package/sync operation or game-mechanics claim'}
(EV/'radar_refresh_check.json').write_text(json.dumps(delta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:delta[k] for k in ['at','new_header','old_candidates','new_candidates','old_chart_rows','new_chart_rows','invalid_heat_lists']},ensure_ascii=False))
