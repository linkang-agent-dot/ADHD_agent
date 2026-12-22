import json,collections
from pathlib import Path
r=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动_皮肤资源盘点_20261119_证据');j=json.loads((r/'scan_df.json').read_text(encoding='utf-8'));byid={x['id']:x for x in j['skins']};out=[]
for row in j['skins']:
 if row['is_base']:continue
 base=byid.get(row['group']);same=[k for k,v in row['basic'].items() if v['exists'] and base and base['basic'][k]['exists'] and v['blob']==base['basic'][k]['blob']]
 if same:out.append({'id':row['id'],'name':row['name'],'same_as_base':same,'n':len(same)})
print('identical base groups',collections.Counter(x['n'] for x in out));print('examples',out[:10]);(r/'same_bytes_as_base.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
