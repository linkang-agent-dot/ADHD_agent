"""Fetch observed, selected Palmon config tables and record exact scalar reference hits."""
import json
import subprocess
import sys
from pathlib import Path
from palmon_probe import BASE, rows

KB = Path(__file__).resolve().parent.parent
index = json.loads((KB/'evidence/20261116/palmon_configs.json').read_text(encoding='utf-8'))
available = {r['name']:r for r in index['items'] if not r['dir']}
selected = ['drop', 'activity_battlepass_gift', 'activity_sportmeeting_event',
            'activity_sportmeeting_palmon', 'activity_sportmeeting_track',
            'activity_santa_reward', 'activity_santa_task', 'recharge_gift_activity']
for name in selected:
    filename = 'config__'+name+'.json'
    path = BASE/'tables'/filename
    if not path.exists():
        subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('gamelab_read.py')),
            'file',available[filename]['url'],'--out',str(path)],check=True)
    r = rows(name)
    print(json.dumps({'table':name, 'rows':len(r), 'columns':list(r[0]) if r else [],
                      'sample':r[:1]},ensure_ascii=False)[:1700],flush=True)

targets = {939, 2150, 10056, 9981, 10102101, 10102201}
def hits(value, path=''):
    result=[]
    if isinstance(value,dict):
        for k,v in value.items(): result.extend(hits(v,path+'.'+str(k)))
    elif isinstance(value,list):
        for i,v in enumerate(value): result.extend(hits(v,path+f'[{i}]'))
    elif isinstance(value,int) and not isinstance(value,bool) and value in targets:
        result.append({'path':path,'value':value})
    return result

found=[]; scopes=[]
for path in sorted((BASE/'tables').glob('config__*.json')):
    if path.name.endswith('.receipt.json'):
        continue
    name=path.stem.removeprefix('config__'); data=rows(name)
    scopes.append({'table':name,'rows':len(data)})
    for row in data:
        match=hits(row)
        if match: found.append({'table':name,'row':row,'hits':match})
out={'targets':sorted(targets),'scopes':scopes,'matches':found,
     'limit':'exact integer scalars only; matching IDs are candidates until schema/reader binding checked; negative result is not whole-project absence'}
(KB/'Palmon/source_followup_candidates.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'tables':len(scopes),'rows':sum(r['rows'] for r in scopes),'candidate_rows':len(found)},ensure_ascii=False))
print(json.dumps({'gift_para939':[r for r in rows('gift') if r['para']==939],
                  'drop_para939':[r for r in rows('drop') if r['para']==939],
                  'warning':'ID/count matches alone do not establish a reward payload'},ensure_ascii=False))
