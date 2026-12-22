import json,re,sys
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动_皮肤资源盘点_20261119_证据');sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';s=Snapshot('df');j=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'))
for sid in ['104704','104405','104702','104403','101705']:
 r=next(r for r in j['skins'] if r['id']==sid);print(sid,'refs',r['publication_refs']['activity_table_refs'][:4])
 for ref in r['publication_refs']['activity_table_refs'][:2]:
  rr=next((x for x in s.table(ref['table']) if x['_id']==ref['id']),{});print('context',{k:v for k,v in rr.items() if v and not k.startswith('列')})
print('AO100657',[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table('ActvOnline__ActvOnline') if r['_id']=='100657']);s.close()
