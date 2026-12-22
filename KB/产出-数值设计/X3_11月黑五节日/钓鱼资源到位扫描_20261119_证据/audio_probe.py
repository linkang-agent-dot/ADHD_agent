from snapshot import Snapshot
import re,json
s=Snapshot('df');ps=[p for p in s.tree if p.endswith('AudioConst.cs')];print('CONST',ps)
for p in ps:
 t=s.text(p);print('fishing',[l.strip() for l in t.splitlines() if 'FISHING' in l])
ns=[p for p in s.tree if p.startswith('gdconfig/tsv/') and 'AudioList' in p];print('AUDIO TABLES',ns)
for p in ns:
 r=s.table(p[len('gdconfig/tsv/'):-4]);print('ROW',json.dumps({k:v for k,v in r[0].items() if not k.startswith('列')},ensure_ascii=False))
s.close()
