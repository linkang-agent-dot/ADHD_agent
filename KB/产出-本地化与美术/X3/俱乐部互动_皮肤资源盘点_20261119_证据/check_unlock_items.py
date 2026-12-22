import sys,json,re
from pathlib import Path
ROOT=Path(__file__).parent;sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS
from audit_resources import Audit
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';I=json.loads((ROOT/'inventory.json').read_text(encoding='utf-8'));D={b:json.loads((ROOT/('scan_'+b+'.json')).read_text(encoding='utf-8')) for b in ['df','audit']};out={}
for b in ['df','audit']:
 a=Audit(b);s=a.s;items={r['_id']:r for r in s.table('Item__Item')};hc=s.table('HeroClubInteract__HeroClubInteract');tokens={r[k] for r in hc for k in ['WhisperUnlockItem','IntimateUnlockItem'] if r.get(k) and r[k]!='0'};rows=[]
 for iid in sorted(tokens,key=int):
  it=items.get(iid);dks={k:v for k,v in (it or {}).items() if k.startswith('DK_') and v};checks={k:a.checkdk(v) for k,v in dks.items()};rows.append({'item':iid,'exists':it is not None,'name':it.get('Name') if it else None,'line':it.get('_line') if it else None,'dks':checks})
 bad=[r['item'] for r in rows if not r['exists'] or any(not x['ok'] or not (x['const'] or x['whitelist']) for x in r['dks'].values())];out[b]={'tokens':rows,'bad_tokens':bad};print(b,'unlock tokens',len(rows),'bad',bad);s.close()
(ROOT/'unlock_items_check.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
